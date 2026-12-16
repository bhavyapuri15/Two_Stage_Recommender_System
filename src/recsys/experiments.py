"""R7 evaluation-side diagnostics; never used to construct prediction features."""
from collections.abc import Mapping

import numpy as np
import pandas as pd

from recsys.features import FEATURES, FEATURE_GROUPS
from recsys.metrics import evaluate_rankings, long_tail_articles, paired_bootstrap_ci


def feature_removals() -> dict[str, tuple[str, ...]]:
    """Overlapping semantic removals: correlated surviving features remain possible."""
    popularity = {c for c in FEATURES if c.startswith(('user_count', 'user_unique', 'user_frequency',
        'user_last', 'user_recent', 'item_count', 'item_unique', 'item_last', 'item_recent', 'item_decayed'))}
    popularity.update(c for c in FEATURES if any(c == p+s for p in ('recent', 'decayed', 'fallback') for s in ('_rank', '_score')))
    popularity.update(('from_recent', 'from_decayed', 'from_fallback', 'pool_rank', 'pool_score', 'pair_last_days', 'pair_recent_short', 'pair_recent_long'))
    repeat = {*FEATURE_GROUPS['interaction'], 'from_repeat', 'repeat_rank', 'repeat_score'}
    compatibility = {*FEATURE_GROUPS['price'], 'user_price_mean', 'item_price_mean'}
    groups = {'retrieval': set(FEATURE_GROUPS['retrieval']), 'popularity_recency': popularity,
              'repeat': repeat, 'compatibility': compatibility}
    return {name: tuple(c for c in FEATURES if c in removed) for name, removed in groups.items()}


def mean_ci(values: Mapping[str, float], config: dict) -> dict | None:
    clean = {str(k): float(v) for k, v in values.items() if pd.notna(v)}
    if not clean:
        return None
    return paired_bootstrap_ci(dict.fromkeys(clean, 0.), clean, iterations=config['bootstrap_iterations'],
                               confidence=config['confidence'], seed=config['seed'])


def compare(old: pd.DataFrame, new: pd.DataFrame, config: dict, metrics=('ap@12', 'recall@12', 'ndcg@12', 'candidate_recall@200')) -> dict:
    if not old.index.is_unique or not new.index.is_unique or set(old.index) != set(new.index):
        raise ValueError('Paired customer populations must match exactly')
    new = new.reindex(old.index)
    result = {}
    for metric in metrics:
        if not old[metric].isna().equals(new[metric].isna()):
            raise ValueError('Paired segment populations differ')
        mask = old[metric].notna()
        result[metric] = paired_bootstrap_ci(old.loc[mask, metric].to_dict(), new.loc[mask, metric].to_dict(),
            iterations=config['bootstrap_iterations'], confidence=config['confidence'], seed=config['seed']) if mask.any() else None
    return result


def analyse(inputs, truth: dict, predictions: dict, candidates: dict, config: dict, *, segment_intervals=False):
    """Preserve complete truth; partition distinct targets without dropping cold users."""
    if set(predictions) != set(truth) or set(candidates) != set(truth):
        raise ValueError('Evaluation population differs')
    popularity = dict(zip(inputs.article_popularity.article_id, inputs.article_popularity.transactions))
    eligible = set(inputs.eligible_articles)
    tail = long_tail_articles(popularity, config['head_fraction']); head = eligible - tail
    result = evaluate_rankings(truth, predictions, eligible_articles=eligible, candidates=candidates,
                               historical_popularity=popularity, head_fraction=config['head_fraction'])
    history = {u: set(v) for u, v in inputs.history.groupby('customer_id', observed=True).article_id.agg(list).items()}
    counts = inputs.customer_statistics.set_index('customer_id').transactions.to_dict()
    records = []; cases = []
    for u in result.per_user.index:
        actual = set(truth[u]); pool = set(candidates[u][:200]); top = set(predictions[u][:12])
        n = len(actual); seen = history.get(u, set()); repeated = actual & seen
        hit = actual & pool
        failures = {'ineligible': actual - eligible, 'not_retrieved': (actual & eligible) - pool,
                    'ranked_below12': (actual & pool) - top, 'top12_hit': actual & top}
        # Independent K-specific hybrid recommendations may fall outside their K200 pool.
        outside = (actual & top) - pool
        if outside:
            failures['not_retrieved'] -= outside
        if sum(map(len, failures.values())) != n:
            raise AssertionError('Failure decomposition is not exhaustive/disjoint')
        count = int(counts.get(u, 0))
        row = {'customer_id': u, 'historical_count': count,
               'activity': 'cold' if count == 0 else 'low' if count <= 5 else 'medium' if count <= 20 else 'high',
               'purchase_mix': 'repeat_majority' if len(repeated)/n >= .5 else 'new_majority',
               'oracle_ap@12': min(12, len(hit))/min(12, n), 'oracle_recall@12': min(12, len(hit))/n,
               'head_recall@12': len(actual & head & top)/len(actual & head) if actual & head else np.nan,
               'eligible_target_share': len(actual & eligible)/n, 'repeat_target_share': len(repeated)/n,
               'top12_outside_pool': len(top-pool), 'targets': n,
               **{k: len(v) for k, v in failures.items()}}
        records.append(row)
        # Public cases receive sequential aliases and aggregates only, never original IDs.
        cases.append({'activity': row['activity'], 'target_articles': n, 'repeat_target_share': row['repeat_target_share'],
                      **{k: len(v) for k, v in failures.items()}})
    diagnostics = pd.DataFrame(records).set_index('customer_id')
    per = result.per_user.join(diagnostics)
    for col in ('oracle_ap@12', 'oracle_recall@12', 'head_recall@12', 'eligible_target_share', 'repeat_target_share'):
        value = per[col].mean(); result.aggregate[col] = float(value) if pd.notna(value) else None
    breakdown = {k: int(per[k].sum()) for k in ('ineligible', 'not_retrieved', 'ranked_below12', 'top12_hit')}
    segments = {}
    for name, mask in [('cold', per.activity.eq('cold')), ('existing', per.activity.ne('cold')),
                       *[(s, per.activity.eq(s)) for s in ('low', 'medium', 'high')],
                       *[(s, per.purchase_mix.eq(s)) for s in ('repeat_majority', 'new_majority')]]:
        group = per.loc[mask]
        segments[name] = {'users': len(group), **{c: float(group[c].mean()) if group[c].notna().any() else None
            for c in ('ap@12', 'recall@12', 'ndcg@12', 'candidate_recall@200', 'oracle_ap@12')}}
        if segment_intervals:
            segments[name]['ap_ci95'] = mean_ci(group['ap@12'].to_dict(), config)
    representative = []
    for key in ('ineligible', 'not_retrieved', 'ranked_below12', 'top12_hit'):
        choices = sorted((c for c in cases if c[key] > 0), key=lambda c: -c[key])
        if choices:
            representative.append({'case': f'case{len(representative)+1}', 'selected_for': key, **choices[0]})
    return {'aggregate': result.aggregate, 'validity': result.diagnostics, 'segments': segments,
            'target_partition': breakdown, 'targets': int(per.targets.sum()),
            'top12_pool_violations': int(per.top12_outside_pool.sum()), 'representative_cases': representative}, per
