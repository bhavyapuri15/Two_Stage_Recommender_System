"""Binary-relevance ranking metrics with original-rank duplicate semantics.

All single-user metrics use original string IDs; empty relevance scores zero.
Aggregate evaluation is macro over customers with nonempty label-week truth.
"""
from collections.abc import Iterable, Mapping, Sequence
from dataclasses import dataclass
import math
from numbers import Integral, Real

import numpy as np
import pandas as pd


def positive_integer(value: int, name: str = 'k') -> int:
    if isinstance(value, bool) or not isinstance(value, Integral) or value <= 0:
        raise ValueError(f'{name} must be a positive integer')
    return int(value)


def _ids(values: Iterable[str], *, ordered: bool = False) -> list[str]:
    if isinstance(values, (str, bytes)) or (ordered and not isinstance(values, Sequence)):
        raise ValueError('Expected an ordered sequence of IDs' if ordered else 'Expected an iterable of IDs')
    try:
        result = list(values)
    except TypeError:
        raise ValueError('Expected an iterable of IDs') from None
    if any(not isinstance(v, str) or not v for v in result):
        raise ValueError('IDs must be nonempty original strings')
    return result


def _relevance(actual: Iterable[str], predictions: Sequence[str], k: int) -> tuple[set[str], list[int]]:
    k = positive_integer(k)
    truth = set(_ids(actual))
    ranked = _ids(predictions, ordered=True)
    seen: set[str] = set()
    relevance = []
    for item in ranked[:k]:
        relevance.append(int(item in truth and item not in seen))
        seen.add(item)
    return truth, relevance


def precision_at_k(actual: Iterable[str], predictions: Sequence[str], k: int = 12) -> float:
    """Distinct credited hits / K, including implicit misses for a short list."""
    _, relevance = _relevance(actual, predictions, k)
    return sum(relevance) / k


def recall_at_k(actual: Iterable[str], predictions: Sequence[str], k: int = 12) -> float:
    """Distinct credited hits / number of distinct relevant articles; empty -> 0."""
    truth, relevance = _relevance(actual, predictions, k)
    return sum(relevance) / len(truth) if truth else 0.0


def average_precision_at_k(actual: Iterable[str], predictions: Sequence[str], k: int = 12) -> float:
    """H&M AP: sum(P@i * first-occurrence relevance_i) / min(K, |truth|)."""
    truth, relevance = _relevance(actual, predictions, k)
    hits = 0
    numerator = 0.0
    for rank, relevant in enumerate(relevance, start=1):
        hits += relevant
        numerator += relevant * hits / rank
    return numerator / min(k, len(truth)) if truth else 0.0


def dcg_at_k(actual: Iterable[str], predictions: Sequence[str], k: int = 12) -> float:
    """Binary discounted gain: sum(relevance_i / log2(i+1)); duplicate ranks stay."""
    _, relevance = _relevance(actual, predictions, k)
    return sum(relevant / math.log2(rank + 1) for rank, relevant in enumerate(relevance, start=1))


def idcg_at_k(actual: Iterable[str], k: int = 12) -> float:
    """Ideal gain uses ALL distinct truth, capped at K, not only retrieved hits."""
    k = positive_integer(k)
    return sum(1 / math.log2(rank + 1) for rank in range(1, min(k, len(set(_ids(actual)))) + 1))


def ndcg_at_k(actual: Iterable[str], predictions: Sequence[str], k: int = 12) -> float:
    """DCG/IDCG for binary relevance; empty truth -> 0."""
    truth, relevance = _relevance(actual, predictions, k)
    ideal = idcg_at_k(truth, k)
    gain = sum(r / math.log2(i + 1) for i, r in enumerate(relevance, start=1))
    return gain / ideal if ideal else 0.0


def candidate_recall_at_k(actual: Iterable[str], candidates: Sequence[str], k: int = 100) -> float:
    """Recall in first K candidate slots; duplicates consume slots without credit."""
    return recall_at_k(actual, candidates, k)


def recall_ceiling(actual: Iterable[str], available: Iterable[str], k: int = 12) -> float:
    """Oracle final-list recall: min(K, |truth intersect available|) / |truth|."""
    k = positive_integer(k)
    truth, pool = set(_ids(actual)), set(_ids(available))
    return min(k, len(truth & pool)) / len(truth) if truth else 0.0


def eligibility_recall_ceiling(actual: Iterable[str], eligible: Iterable[str], k: int = 12) -> float:
    return recall_ceiling(actual, eligible, k)


def candidate_recall_ceiling(actual: Iterable[str], candidates: Sequence[str], eligible: Iterable[str],
                             k: int = 12, candidate_k: int = 200) -> float:
    """Oracle final-list recall after an eligibility-constrained candidate pool."""
    candidate_k = positive_integer(candidate_k, 'candidate_k')
    pool = set(_ids(candidates, ordered=True)[:candidate_k]) & set(_ids(eligible))
    return recall_ceiling(actual, pool, k)


def long_tail_articles(popularity: Mapping[str, int], head_fraction: float = 0.10) -> frozenset[str]:
    """Tail of pre-cutoff catalogue; head=ceil(fraction*n), count desc / ID asc."""
    if isinstance(head_fraction, bool) or not isinstance(head_fraction, Real) or not math.isfinite(head_fraction) or not 0 <= head_fraction <= 1:
        raise ValueError('head_fraction must be finite in [0,1]')
    if not isinstance(popularity, Mapping):
        raise ValueError('Expected historical popularity mapping')
    _ids(popularity)
    for count in popularity.values():
        positive_integer(count, 'historical transaction count')
    ranked = sorted(popularity, key=lambda item: (-popularity[item], item))
    return frozenset(ranked[math.ceil(head_fraction * len(ranked)):])


def long_tail_recall_at_k(actual: Iterable[str], predictions: Sequence[str], tail: Iterable[str],
                          k: int = 12) -> float | None:
    """Recall of tail truth; None if no relevant tail articles (excluded in macro)."""
    truth = set(_ids(actual)) & set(_ids(tail))
    score = recall_at_k(truth, predictions, k)  # validate even when truth is empty
    return score if truth else None


def validate_recommendations(predictions: Mapping[str, Sequence[str]], eligible: Iterable[str],
                             k: int = 12) -> dict:
    """Report ineligible first-K positions/IDs/users independently of score/coverage."""
    k = positive_integer(k)
    catalogue = set(_ids(eligible))
    if not isinstance(predictions, Mapping):
        raise ValueError('Expected user-to-ranked-IDs mapping')
    _ids(predictions)
    invalid_ids: set[str] = set()
    invalid_users = 0
    invalid_positions = 0
    for items in predictions.values():
        invalid = [item for item in _ids(items, ordered=True)[:k] if item not in catalogue]
        invalid_positions += len(invalid)
        invalid_users += bool(invalid)
        invalid_ids.update(invalid)
    return {'ineligible_positions': invalid_positions, 'ineligible_users': invalid_users,
            'ineligible_article_ids': sorted(invalid_ids)}


def catalogue_coverage(predictions: Mapping[str, Sequence[str]], eligible: Iterable[str], k: int = 12) -> float:
    """Distinct eligible first-K recommendations / catalogue; empty catalogue -> 0.

    Does not silently certify validity: call validate_recommendations separately.
    """
    catalogue = set(_ids(eligible))
    validate_recommendations(predictions, catalogue, k)
    recommended = {item for items in predictions.values() for item in items[:k] if item in catalogue}
    return len(recommended) / len(catalogue) if catalogue else 0.0


@dataclass(frozen=True)
class EvaluationResult:
    per_user: pd.DataFrame
    aggregate: dict[str, float | int | None]
    diagnostics: dict


def evaluate_rankings(ground_truth: Mapping[str, Iterable[str]], predictions: Mapping[str, Sequence[str]], *,
                      eligible_articles: Iterable[str], k: int = 12,
                      candidates: Mapping[str, Sequence[str]] | None = None,
                      candidate_ks: Sequence[int] = (100, 200),
                      historical_popularity: Mapping[str, int] | None = None,
                      head_fraction: float = 0.10, strict_eligibility: bool = True) -> EvaluationResult:
    """Macro scores aligned by user ID, with missing recommendations as empty.

    Exclude truth users with no purchases and report count. Reject extra prediction
    users. Default rejects ineligible prediction/candidate IDs; opt-out is explicit
    for diagnostics. No truth article is removed because it is ineligible.
    Per-user frame is (evaluated_users, metric_columns), indexed by customer_id.
    """
    k = positive_integer(k)
    if not isinstance(strict_eligibility, bool):
        raise ValueError('strict_eligibility must be boolean')
    if not isinstance(ground_truth, Mapping) or not isinstance(predictions, Mapping):
        raise ValueError('Expected ID-keyed mappings')
    _ids(ground_truth)
    _ids(predictions)
    truth = {u: set(_ids(items)) for u, items in ground_truth.items()}
    if set(predictions) - set(truth):
        raise ValueError('Predictions contain users outside the supplied truth population')
    # Validate all provided lists, including excluded empty-truth users.
    for items in predictions.values():
        _ids(items, ordered=True)
    users = sorted(u for u, items in truth.items() if items)
    if not users:
        raise ValueError('No evaluated customers with label-week purchases')
    catalogue = set(_ids(eligible_articles))
    ranked = {u: predictions.get(u, []) for u in users}
    validity = validate_recommendations(ranked, catalogue, k)
    if strict_eligibility and validity['ineligible_positions']:
        raise ValueError('Ineligible recommendations; inspect validate_recommendations')
    ks = [positive_integer(c, 'candidate_k') for c in _candidate_ks(candidate_ks)]
    if len(ks) != len(set(ks)) or not ks:
        raise ValueError('Candidate Ks must be nonempty and unique')
    pools = None
    candidate_validity = {}
    if candidates is not None:
        if not isinstance(candidates, Mapping) or set(candidates) - set(truth):
            raise ValueError('Candidates have invalid/misaligned customer IDs')
        _ids(candidates)
        for items in candidates.values():
            _ids(items, ordered=True)
        pools = {u: candidates.get(u, []) for u in users}
        candidate_validity = validate_recommendations(pools, catalogue, max(ks))
        if strict_eligibility and candidate_validity['ineligible_positions']:
            raise ValueError('Ineligible candidate articles')
    tail = None
    if historical_popularity is not None:
        if set(historical_popularity) != catalogue:
            raise ValueError('Historical popularity must cover exactly the eligible catalogue')
        tail = long_tail_articles(historical_popularity, head_fraction)
    rows = []
    for user in users:
        actual, predicted = truth[user], ranked[user]
        row = {f'precision@{k}': precision_at_k(actual, predicted, k),
               f'recall@{k}': recall_at_k(actual, predicted, k),
               f'ap@{k}': average_precision_at_k(actual, predicted, k),
               f'dcg@{k}': dcg_at_k(actual, predicted, k),
               f'idcg@{k}': idcg_at_k(actual, k),
               f'ndcg@{k}': ndcg_at_k(actual, predicted, k),
               f'eligibility_recall_ceiling@{k}': min(k, len(actual & catalogue)) / len(actual)}
        if pools is not None:
            for c in ks:
                row[f'candidate_recall@{c}'] = candidate_recall_at_k(actual, pools[user], c)
                available = set(pools[user][:c]) & catalogue
                row[f'candidate_recall_ceiling@{k}|{c}'] = min(k, len(actual & available)) / len(actual)
        if tail is not None:
            tail_truth = actual & tail
            row[f'long_tail_recall@{k}'] = recall_at_k(tail_truth, predicted, k) if tail_truth else None
        rows.append(row)
    per_user = pd.DataFrame(rows, index=pd.Index(users, name='customer_id'), dtype=float)
    aggregate = {name: float(value) if pd.notna(value) else None for name, value in per_user.mean().items()}
    aggregate[f'map@{k}'] = aggregate.pop(f'ap@{k}')
    aggregate[f'coverage@{k}'] = catalogue_coverage(ranked, catalogue, k)
    aggregate['evaluated_users'] = len(users)
    aggregate['excluded_empty_truth_users'] = len(truth) - len(users)
    if tail is not None:
        aggregate['long_tail_users'] = int(per_user[f'long_tail_recall@{k}'].notna().sum())
    return EvaluationResult(per_user, aggregate, {'recommendations': validity, 'candidates': candidate_validity,
                            'eligible_articles': len(catalogue), 'tail_articles': len(tail) if tail is not None else None})


def _candidate_ks(values: Sequence[int]) -> list[int]:
    if isinstance(values, (str, bytes)) or not isinstance(values, Sequence):
        raise ValueError('candidate_ks must be an ordered sequence')
    return list(values)


def mean_average_precision_at_k(ground_truth: Mapping[str, Iterable[str]],
                                predictions: Mapping[str, Sequence[str]], k: int = 12) -> float:
    """Macro AP over nonempty truth users; missing predictions are empty lists."""
    # Union is only for this standalone scoring helper; no eligibility is inferred.
    if not isinstance(ground_truth, Mapping) or not isinstance(predictions, Mapping):
        raise ValueError('Expected ID-keyed mappings')
    truth = {user: _ids(items) for user, items in ground_truth.items()}
    result = evaluate_rankings(truth, predictions, eligible_articles={item for items in truth.values() for item in items},
                               k=k, strict_eligibility=False)
    return float(result.aggregate[f'map@{k}'])


def paired_bootstrap_ci(baseline: Mapping[str, float], new: Mapping[str, float], *,
                        iterations: int = 2000, confidence: float = 0.95, seed: int = 42) -> dict:
    """Within-fold paired user percentile CI for mean(new-baseline).

    Inputs are finite score mappings on the exact same nonempty population.
    Resampling per-user differences preserves pairing; O(users + iterations)
    storage, no full bootstrap matrix. Baseline zero -> relative_improvement=None.
    Does not include training randomness, repeated-user cross-fold dependence or
    future distribution shift. Relative improvement is delta/abs(baseline_mean).
    """
    iterations = positive_integer(iterations, 'iterations')
    if isinstance(seed, bool) or not isinstance(seed, Integral) or seed < 0:
        raise ValueError('seed must be a nonnegative integer')
    if isinstance(confidence, bool) or not isinstance(confidence, Real) or not math.isfinite(confidence) or not 0 < confidence < 1:
        raise ValueError('confidence must be finite in (0,1)')
    if not isinstance(baseline, Mapping) or not isinstance(new, Mapping):
        raise ValueError('Scores must be ID-keyed mappings')
    _ids(baseline)
    _ids(new)
    if not baseline or set(baseline) != set(new):
        raise ValueError('Bootstrap requires identical nonempty customer populations')
    for score in [*baseline.values(), *new.values()]:
        if isinstance(score, bool) or not isinstance(score, Real) or not math.isfinite(score):
            raise ValueError('Scores must be finite numeric values')
    users = sorted(baseline)
    old = np.array([baseline[u] for u in users], dtype=np.float64)
    updated = np.array([new[u] for u in users], dtype=np.float64)
    differences = updated - old
    if not np.isfinite(differences).all():
        raise ValueError('Score difference overflow')
    generator = np.random.default_rng(seed)
    means = np.empty(iterations)
    for iteration in range(iterations):
        means[iteration] = differences[generator.integers(0, len(users), size=len(users))].mean()
    lower, upper = np.quantile(means, [(1 - confidence) / 2, (1 + confidence) / 2])
    baseline_mean, new_mean = float(old.mean()), float(updated.mean())
    delta = float(differences.mean())
    if not all(math.isfinite(v) for v in (baseline_mean, new_mean, delta, lower, upper)):
        raise ValueError('Bootstrap arithmetic overflow')
    return {'users': len(users), 'baseline_mean': baseline_mean, 'new_mean': new_mean,
            'absolute_improvement': delta, 'relative_improvement': delta / abs(baseline_mean) if baseline_mean else None,
            'lower': float(lower), 'upper': float(upper), 'confidence': float(confidence),
            'iterations': iterations, 'seed': int(seed)}
