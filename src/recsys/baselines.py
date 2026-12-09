"""R3 deterministic classical candidates fitted only from R2 prediction inputs."""
from collections import OrderedDict
from collections.abc import Iterable
from dataclasses import dataclass
import math
import time

import numpy as np
import pandas as pd
from scipy import sparse

from recsys.folds import PredictionInputs
from recsys.metrics import positive_integer

MODELS = ('recent', 'decayed', 'repeat', 'cosine', 'cooccurrence', 'hybrid')
SOURCES = MODELS[:-1]


def decay_weights(age_days: np.ndarray, half_life: float) -> np.ndarray:
    """exp2(-age/H); age zero has weight 1 and age H has weight 1/2."""
    if isinstance(half_life, bool) or not isinstance(half_life, (int, float)) or not math.isfinite(half_life) or half_life <= 0:
        raise ValueError('half_life must be finite and positive')
    ages = np.asarray(age_days, dtype=np.float64)
    if not np.isfinite(ages).all() or (ages < 0).any():
        raise ValueError('ages must be finite and nonnegative')
    return np.exp2(-ages / half_life)


def top_k(indices: np.ndarray, scores: np.ndarray, k: int) -> tuple[np.ndarray, np.ndarray]:
    """Descending score / ascending sorted-ID index, including boundary ties.

    Caller supplies unique indices. Partition finds only the threshold; ties are
    explicitly resolved before sorting the selected entries, unlike raw argpartition.
    """
    k = positive_integer(k)
    indices, scores = np.asarray(indices), np.asarray(scores, dtype=np.float64)
    if indices.ndim != 1 or scores.shape != indices.shape or not np.isfinite(scores).all() or (scores < 0).any():
        raise ValueError('Invalid score vectors')
    if len(indices) > k:
        threshold = scores[np.argpartition(scores, len(scores) - k)[len(scores) - k]]
        winners = np.flatnonzero(scores > threshold)
        tied = np.flatnonzero(scores == threshold)
        tied = tied[np.argsort(indices[tied], kind='stable')[:k - len(winners)]]
        positions = np.concatenate([winners, tied])
    else:
        positions = np.arange(len(indices))
    order = np.lexsort((indices[positions], -scores[positions]))
    positions = positions[order]
    return indices[positions], scores[positions]


def binary_interactions(rows: np.ndarray, columns: np.ndarray, shape: tuple[int, int]) -> sparse.csr_matrix:
    """Float64 CSR; repeated records collapse only within this binary representation."""
    matrix = sparse.coo_matrix((np.ones(len(rows)), (rows, columns)), shape=shape).tocsr()
    matrix.sum_duplicates()
    matrix.data.fill(1.0)
    matrix.sort_indices()
    return matrix


def neighbour_graph(matrix: sparse.csr_matrix, *, cosine: bool, neighbours: int,
                    block_size: int, max_block_nnz: int) -> tuple[sparse.csr_matrix, dict]:
    """Blockwise X[:,block].T @ X; diagonal excluded and rows top-L pruned.

    Dense I*I is never allocated. Zero-norm columns have no neighbours. A source
    block is at most block_size*I entries, even if sparse multiplication fills it.
    """
    neighbours = positive_integer(neighbours, 'neighbours')
    block_size = positive_integer(block_size, 'block_size')
    positive_integer(max_block_nnz, 'max_block_nnz')
    n = matrix.shape[1]
    if min(block_size, n) * n > max_block_nnz:
        raise ValueError('Configured block worst-case exceeds max_block_nnz; reduce block_size')
    csc = matrix.tocsc()
    norms = np.sqrt(np.asarray(matrix.power(2).sum(axis=0)).ravel())
    columns, weights, pointers = [], [], [0]
    maximum = 0
    for start in range(0, n, block_size):
        product = (csc[:, start:start + block_size].T @ matrix).tocsr()
        maximum = max(maximum, product.nnz)
        if product.nnz > max_block_nnz:
            raise MemoryError('Sparse product block exceeded configured nnz limit')
        for local in range(product.shape[0]):
            lo, hi = product.indptr[local:local + 2]
            idx, value = product.indices[lo:hi], product.data[lo:hi]
            mask = idx != start + local
            idx, value = idx[mask], value[mask]
            if cosine and len(idx):
                denominator = norms[start + local] * norms[idx]
                value = np.divide(value, denominator, out=np.zeros_like(value), where=denominator > 0)
            positive = value > 0
            idx, value = top_k(idx[positive], value[positive], neighbours)
            columns.append(idx.astype(np.int32)); weights.append(value)
            pointers.append(pointers[-1] + len(idx))
    graph = sparse.csr_matrix((np.concatenate(weights) if weights else np.array([], dtype=float),
                               np.concatenate(columns) if columns else np.array([], dtype=np.int32),
                               np.asarray(pointers)), shape=(n, n))
    return graph, {'shape': list(graph.shape), 'nnz': graph.nnz,
                   'payload_bytes': graph.data.nbytes + graph.indices.nbytes + graph.indptr.nbytes,
                   'max_product_block_nnz': maximum, 'worst_case_block_entries': min(block_size, n) * n}


@dataclass(frozen=True, slots=True)
class SourceEvidence:
    source: str
    rank: int
    score: float


@dataclass(frozen=True, slots=True)
class Candidate:
    article_id: str
    score: float
    provenance: tuple[SourceEvidence, ...] = ()


def validate_config(config: dict) -> None:
    for key in ('recent_days', 'cosine_days', 'cooccurrence_days', 'neighbours', 'block_size', 'max_block_nnz'):
        positive_integer(config[key], key)
    for key in ('decay_half_life', 'cooccurrence_half_life'):
        decay_weights(np.array([0]), config[key])
    if config['repeat_strategy'] not in ('recency', 'frequency'):
        raise ValueError('repeat_strategy must be recency or frequency')
    priority = config['priority']
    if not isinstance(priority, list) or len(priority) != len(SOURCES) or set(priority) != set(SOURCES):
        raise ValueError('priority must contain each source exactly once')
    for k in (12, 100, 200):
        quota = config[f'quotas_{k}']
        if len(quota) != len(priority) or any(type(q) is not int or q < 0 for q in quota) or sum(quota) != k:
            raise ValueError('Quota vectors must be nonnegative integers summing to K')


class BaselineSuite:
    """Fit all six sources once for a single immutable cutoff/population/config.

    Matrix axes exclude reserved unknown index 0. Recommendation accepts original
    IDs, handles cold start and fills with historical popularity. An LRU of at
    most 128 users caches source lists within this suite only, never across folds.
    """
    def __init__(self, inputs: PredictionInputs, config: dict) -> None:
        validate_config(config)
        started = time.perf_counter()
        self.inputs, self.config = inputs, {k: list(v) if isinstance(v, list) else v for k, v in config.items()}
        self.articles = inputs.eligible_articles
        self.user_index = {u: i for i, u in enumerate(inputs.historical_customers)}
        self.item_index = {a: i for i, a in enumerate(self.articles)}
        history = inputs.history
        dates = pd.to_datetime(history['t_dat'])
        age = (pd.Timestamp(inputs.cutoff) - dates).dt.days.to_numpy(dtype=np.float64)
        if len(age) and ((age <= 0).any() or not history['article_id'].isin(self.articles).all()):
            raise ValueError('Baseline history must be strictly pre-cutoff and eligible')
        self.rows = history['customer_id'].map(self.user_index).to_numpy(dtype=np.int32)
        self.cols = history['article_id'].map(self.item_index).to_numpy(dtype=np.int32)
        n = len(self.articles)
        total = np.bincount(self.cols, minlength=n).astype(float)
        recent = np.bincount(self.cols[age <= config['recent_days']], minlength=n).astype(float)
        decayed = np.bincount(self.cols, weights=decay_weights(age, config['decay_half_life']), minlength=n)
        self.global_lists = {}
        for name, values in [('fallback', total), ('recent', recent), ('decayed', decayed)]:
            positive = np.flatnonzero(values > 0)
            ids, scores = top_k(positive, values[positive], max(1, n))
            self.global_lists[name] = tuple(zip(ids.tolist(), scores.tolist()))
        pairs = history.assign(_age=age).groupby(['customer_id', 'article_id'], observed=True, sort=True).agg(
            count=('price', 'size'), age=('_age', 'min')).reset_index()
        pairs['_idx'] = pairs['article_id'].map(self.item_index).astype('int32')
        self.repeat_lists, self.seed_lists = {}, {'cosine': {}, 'cooccurrence': {}}
        for user, group in pairs.groupby('customer_id', observed=True, sort=False):
            idx = group['_idx'].to_numpy(dtype=np.int32)
            last_age = group['age'].to_numpy(dtype=float)
            count = group['count'].to_numpy(dtype=float)
            primary, secondary = ((last_age, -count) if config['repeat_strategy'] == 'recency' else (-count, last_age))
            order = np.lexsort((idx, secondary, primary))
            score = decay_weights(last_age, 14.0) if config['repeat_strategy'] == 'recency' else count
            self.repeat_lists[user] = tuple(zip(idx[order].tolist(), score[order].tolist()))
            self.seed_lists['cosine'][user] = (idx[last_age <= config['cosine_days']], np.ones(np.count_nonzero(last_age <= config['cosine_days'])))
            mask = last_age <= config['cooccurrence_days']
            self.seed_lists['cooccurrence'][user] = (idx[mask], decay_weights(last_age[mask], config['cooccurrence_half_life']))
        self.graphs, self.graph_reports = {}, {}
        for name, window in [('cosine', config['cosine_days']), ('cooccurrence', config['cooccurrence_days'])]:
            mask = age <= window
            matrix = binary_interactions(self.rows[mask], self.cols[mask], (len(self.user_index), n))
            self.graphs[name], self.graph_reports[name] = neighbour_graph(matrix, cosine=name == 'cosine',
                neighbours=config['neighbours'], block_size=config['block_size'], max_block_nnz=config['max_block_nnz'])
            self.graph_reports[name]['interaction_nnz'] = matrix.nnz
            self.graph_reports[name]['interaction_shape'] = list(matrix.shape)
        self.cache: OrderedDict[str, dict] = OrderedDict()
        self.fit_seconds = time.perf_counter() - started

    def _collaborative(self, source: str, user: str, limit: int) -> tuple:
        seeds = self.seed_lists[source].get(user)
        if seeds is None or not len(seeds[0]):
            return ()
        idx, weight = seeds
        # Sparse row scaling/sum; only targets reached by retained edges are scored.
        vector = (sparse.csr_matrix(weight.reshape(1, -1)) @ self.graphs[source][idx]).tocsr()
        positive = vector.data > 0
        ids, scores = top_k(vector.indices[positive], vector.data[positive], limit)
        return tuple(zip(ids.tolist(), scores.tolist()))

    def _sources(self, user: str, limit: int) -> dict:
        cached = self.cache.get(user)
        if cached is not None and cached['limit'] >= limit:
            self.cache.move_to_end(user)
            return cached['lists']
        lists = {'recent': self.global_lists['recent'][:limit], 'decayed': self.global_lists['decayed'][:limit],
                 'repeat': self.repeat_lists.get(user, ())[:limit]}
        for source in ('cosine', 'cooccurrence'):
            lists[source] = self._collaborative(source, user, limit)
        self.cache[user] = {'limit': limit, 'lists': lists}
        self.cache.move_to_end(user)
        while len(self.cache) > 128:
            self.cache.popitem(last=False)
        return lists

    def quotas(self, k: int) -> list[int]:
        positive_integer(k)
        if k in (12, 100, 200):
            return list(self.config[f'quotas_{k}'])
        base = np.asarray(self.config['quotas_200'], dtype=float)
        scaled = np.floor(base * k / 200).astype(int)
        for i in range(k - int(scaled.sum())):
            scaled[i % len(scaled)] += 1
        return scaled.tolist()

    def recommend(self, model: str, users: Iterable[str], k: int, *, with_provenance: bool = True) -> dict[str, list[Candidate]]:
        """Unique eligible IDs up to min(K,catalogue); output order is authoritative.

        Hybrid score is reciprocal final rank, never a sum of unlike source units.
        Other outputs carry primary-source or fallback counts with explicit provenance.
        Use batches (e.g. 256 users) to avoid retaining large Candidate objects.
        """
        k = positive_integer(k)
        if model not in MODELS:
            raise ValueError('Unknown baseline')
        if isinstance(users, (str, bytes)):
            raise ValueError('users must be a collection of original IDs')
        users = list(users)
        if any(not isinstance(u, str) or not u for u in users) or len(set(users)) != len(users):
            raise ValueError('users must be unique nonempty original strings')
        limit = min(k, len(self.articles))
        output = {}
        for user in users:
            sources = self._sources(user, max(k, 200)) if model == 'hybrid' or with_provenance else None
            if model == 'hybrid':
                groups = [(name, sources[name], q) for name, q in zip(self.config['priority'], self.quotas(k))]
            else:
                if model in ('recent', 'decayed'):
                    raw = self.global_lists[model][:limit]
                elif model == 'repeat':
                    raw = self.repeat_lists.get(user, ())[:limit]
                else:
                    raw = self._collaborative(model, user, limit)
                groups = [(model, raw, limit)]
            selected, seen, primary = [], set(), {}
            for name, raw, quota in [*groups, ('fallback', self.global_lists['fallback'], limit)]:
                admitted = 0
                for rank, (idx, score) in enumerate(raw, start=1):
                    if admitted >= quota or len(selected) >= limit:
                        break
                    if idx not in seen:
                        selected.append((idx, score)); seen.add(idx); admitted += 1
                        primary[idx] = SourceEvidence(name, rank, float(score))
            evidence = {}
            if with_provenance:
                for name, raw in {**sources, 'fallback': self.global_lists['fallback'][:max(k, 200)]}.items():
                    for rank, (idx, score) in enumerate(raw, start=1):
                        if idx in seen:
                            evidence.setdefault(idx, []).append(SourceEvidence(name, rank, float(score)))
            result = []
            for rank, (idx, score) in enumerate(selected, start=1):
                provenance = tuple(evidence.get(idx, ())) if with_provenance else ()
                if with_provenance and primary[idx] not in provenance:
                    provenance += (primary[idx],)
                result.append(Candidate(self.articles[idx], 1/rank if model == 'hybrid' else float(score), provenance))
            output[user] = result
        return output
