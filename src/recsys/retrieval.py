"""Exact normalized inner-product retrieval; no approximate index or outcome access."""
from collections.abc import Iterable
from pathlib import Path
import hashlib
import importlib.util
import json
import subprocess
import sys
import tempfile

import numpy as np
import torch

from recsys.baselines import Candidate, SourceEvidence, top_k
from recsys.folds import PredictionInputs
from recsys.metrics import positive_integer
from recsys.two_tower import TwoTower, history_identity


def stable_top_k(scores: np.ndarray, k: int) -> np.ndarray:
    """Original-row-index tie break; accepts negative cosine scores too."""
    k = positive_integer(k)
    if scores.ndim != 1 or not np.isfinite(scores).all():
        raise ValueError('Scores must be a finite vector')
    # A constant shift preserves ordering and makes R3's validated top-K reusable.
    shifted = scores.astype(np.float64) - min(0., float(scores.min())) if len(scores) else scores
    return top_k(np.arange(len(scores)), shifted, k)[0]


class ExactIndex:
    """Row positions correspond to sorted eligible original IDs; float32 unit rows."""
    def __init__(self, article_ids: tuple[str, ...], vectors: np.ndarray, *, backend: str = 'auto'):
        if tuple(sorted(set(article_ids))) != article_ids or any(not isinstance(a, str) or not a for a in article_ids):
            raise ValueError('Index IDs must be unique sorted original strings')
        vectors = np.ascontiguousarray(vectors, dtype=np.float32)
        if vectors.ndim != 2 or len(vectors) != len(article_ids) or not np.isfinite(vectors).all():
            raise ValueError('Invalid article vector shape/values')
        if vectors.shape[1] == 0 or (len(vectors) and not np.allclose(np.linalg.norm(vectors, axis=1), 1, atol=1e-5)):
            raise ValueError('Article vectors must be L2 normalized')
        if backend not in ('auto', 'matrix', 'faiss'):
            raise ValueError('Unknown exact backend')
        self.article_ids, self.vectors = article_ids, vectors
        self.backend, self.index = 'matrix', None
        if backend != 'matrix':
            if importlib.util.find_spec('faiss') is None:
                if backend == 'faiss':
                    raise RuntimeError('FAISS is unavailable; use matrix/auto')
            else:
                self.backend = 'faiss'
                # macOS wheels bundle conflicting libomp copies. Never suppress that
                # error with KMP_DUPLICATE_LIB_OK: isolate FAISS from PyTorch instead.
                if sys.platform != 'darwin':
                    import faiss
                    self.index = faiss.IndexFlatIP(vectors.shape[1])
                    self.index.add(vectors)

    def _faiss_search(self, queries, k, batch_size):
        if self.index is not None:
            return self.index.search(queries, k)
        with tempfile.TemporaryDirectory(prefix='hm-faiss-') as folder:
            source, target = Path(folder)/'input.npz', Path(folder)/'output.npz'
            np.savez(source, vectors=self.vectors, queries=queries, k=k, batch_size=batch_size)
            subprocess.run([sys.executable, '-m', 'recsys.faiss_worker', str(source), str(target)], check=True)
            with np.load(target, allow_pickle=False) as payload:
                return payload['values'].copy(), payload['positions'].copy()

    def search(self, queries: np.ndarray, k: int, *, batch_size: int = 64):
        k = positive_integer(k)
        batch_size = positive_integer(batch_size, 'batch_size')
        queries = np.ascontiguousarray(queries, dtype=np.float32)
        if queries.ndim != 2 or queries.shape[1] != self.vectors.shape[1] or not np.isfinite(queries).all():
            raise ValueError('Invalid query shape/values')
        if len(queries) and not np.allclose(np.linalg.norm(queries, axis=1), 1, atol=1e-5):
            raise ValueError('Query vectors must be L2 normalized')
        count = min(k, len(self.article_ids))
        result = []
        if count == 0:
            return [[] for _ in queries]
        if self.backend == 'faiss':
            faiss_values, faiss_positions = self._faiss_search(queries, min(count+1, len(self.article_ids)), batch_size)
        for start in range(0, len(queries), batch_size):
            query = queries[start:start+batch_size]
            if self.backend == 'matrix':
                scores = query @ self.vectors.T
                for row in scores:
                    positions = stable_top_k(row, count)
                    result.append([(self.article_ids[int(i)], float(row[i])) for i in positions])
            else:
                values = faiss_values[start:start+batch_size]
                positions = faiss_positions[start:start+batch_size]
                for q, scores, indices in zip(query, values, positions):
                    if count == len(self.article_ids) or abs(float(scores[count-1] - scores[count])) <= 2e-6:
                        all_scores = q @ self.vectors.T
                        chosen = stable_top_k(all_scores, count)
                        result.append([(self.article_ids[int(i)], float(all_scores[i])) for i in chosen])
                    else:
                        idx = indices[:count]
                        exact = self.vectors[idx] @ q
                        order = np.lexsort((idx, -exact))
                        result.append([(self.article_ids[int(idx[j])], float(exact[j])) for j in order])
        return result


class NeuralRetriever:
    """Current-fold article index; unknown/degenerate users use R3 historical counts."""
    def __init__(self, model: TwoTower, inputs: PredictionInputs, *, backend: str = 'matrix', batch_size: int = 64):
        self.model, self.inputs = model, inputs
        self.identity = history_identity(inputs)
        self.batch_size = positive_integer(batch_size, 'batch_size')
        if model.architecture['customers'] != len(inputs.customer_map.ids)+1 or model.architecture['articles'] != len(inputs.article_map.ids)+1:
            raise ValueError('Model vocabularies do not match fold')
        self.parameter_versions = tuple(p._version for p in model.parameters())
        self.device = next(model.parameters()).device
        model.eval()
        vectors = []
        with torch.inference_mode():
            for start in range(1, len(inputs.eligible_articles)+1, batch_size):
                ids = torch.arange(start, min(start+batch_size, len(inputs.eligible_articles)+1), device=self.device)
                vectors.append(model.item_tower(ids).cpu().numpy())
        array = np.concatenate(vectors) if vectors else np.empty((0, model.architecture['embedding_dim']), dtype=np.float32)
        self.index = ExactIndex(inputs.eligible_articles, array, backend=backend)
        pop = inputs.article_popularity.sort_values(['transactions','article_id'], ascending=[False,True])
        self.fallback = [Candidate(str(a), float(s), (SourceEvidence('fallback', rank, float(s)),))
                         for rank, (a,s) in enumerate(zip(pop['article_id'], pop['transactions']), start=1)]

    def recommend(self, users: Iterable[str], k: int) -> dict[str, list[Candidate]]:
        k = positive_integer(k)
        if tuple(p._version for p in self.model.parameters()) != self.parameter_versions:
            raise ValueError('Model changed after indexing; rebuild article artifacts')
        if isinstance(users, (str, bytes)):
            raise ValueError('Expected original customer ID collection')
        users = list(users)
        if len(users) != len(set(users)):
            raise ValueError('Duplicate requested customer IDs')
        encoded = self.inputs.encode_customers(users)
        output = {}
        self.model.eval()
        with torch.inference_mode():
            for start in range(0, len(users), self.batch_size):
                names, indices = users[start:start+self.batch_size], encoded[start:start+self.batch_size]
                known = np.flatnonzero(indices > 0)
                for j in np.flatnonzero(indices == 0):
                    output[names[int(j)]] = self.fallback[:k]
                if len(known):
                    vectors = self.model.user_tower(torch.as_tensor(indices[known], device=self.device)).cpu().numpy()
                    valid = np.linalg.norm(vectors, axis=1) > 1e-8
                    hits = self.index.search(vectors[valid], k, batch_size=self.batch_size)
                    cursor = 0
                    for j, okay in zip(known, valid):
                        if not okay:
                            output[names[int(j)]] = self.fallback[:k]
                        else:
                            output[names[int(j)]] = [Candidate(a, score, (SourceEvidence('neural', rank, score),))
                                for rank, (a,score) in enumerate(hits[cursor], start=1)]
                            cursor += 1
        return {u: output[u] for u in users}

    def save_vectors(self, path: Path) -> None:
        if tuple(p._version for p in self.model.parameters()) != self.parameter_versions:
            raise ValueError('Model changed after indexing; rebuild article artifacts')
        np.savez_compressed(path, vectors=self.index.vectors,
            article_ids=np.asarray(self.index.article_ids), identity=json.dumps(self.identity, sort_keys=True), model_sha256=model_fingerprint(self.model))


def model_fingerprint(model: TwoTower) -> str:
    digest = hashlib.sha256(json.dumps(model.architecture, sort_keys=True).encode())
    for name, value in model.state_dict().items():
        digest.update(name.encode()); digest.update(value.detach().cpu().contiguous().numpy().tobytes())
    return digest.hexdigest()


def load_vectors(path: Path, inputs: PredictionInputs, model: TwoTower, *, backend='matrix') -> ExactIndex:
    """Validate both history/map identity and checkpoint weights before index reuse."""
    with np.load(path, allow_pickle=False) as payload:
        if json.loads(str(payload['identity'])) != history_identity(inputs):
            raise ValueError('Vector history/fold mismatch')
        if str(payload['model_sha256']) != model_fingerprint(model):
            raise ValueError('Vector checkpoint mismatch')
        ids = tuple(payload['article_ids'].tolist())
        if ids != inputs.eligible_articles:
            raise ValueError('Vector article row mapping mismatch')
        return ExactIndex(ids, payload['vectors'], backend=backend)


def combine_candidates(classical: list[Candidate], neural: list[Candidate], k: int) -> list[Candidate]:
    """Fixed total K; half classical first, half new neural, then fill in source order."""
    k = positive_integer(k)
    out, seen = [], set()
    for source, limit in [(classical, k//2), (neural, k-k//2), (classical, k), (neural, k)]:
        admitted = 0
        for candidate in source:
            if len(out) == k or admitted == limit:
                break
            if candidate.article_id not in seen:
                out.append(Candidate(candidate.article_id, 1/(len(out)+1), candidate.provenance))
                seen.add(candidate.article_id); admitted += 1
    # Preserve overlapping source evidence even when another source admitted the item.
    evidence = {}
    for candidate in [*classical,*neural]:
        if candidate.article_id in seen:
            merged = evidence.setdefault(candidate.article_id,[])
            for entry in candidate.provenance:
                if entry not in merged:
                    merged.append(entry)
    return [Candidate(c.article_id,c.score,tuple(evidence[c.article_id])) for c in out]
