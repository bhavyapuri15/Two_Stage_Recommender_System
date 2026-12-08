"""Expected values are independently derived from the stated definitions."""
import math

import numpy as np
import pytest

from recsys.metrics import (average_precision_at_k, candidate_recall_at_k, candidate_recall_ceiling,
    catalogue_coverage, dcg_at_k, eligibility_recall_ceiling, evaluate_rankings, idcg_at_k,
    long_tail_articles, long_tail_recall_at_k, mean_average_precision_at_k, ndcg_at_k,
    paired_bootstrap_ci, precision_at_k, recall_at_k, validate_recommendations)


def test_two_reference_customers_and_macro_aggregation():
    truth = {'U1': ['A', 'C', 'F'], 'U2': ['M', 'N', 'P', 'Q']}
    predictions = {'U1': list('BADCEGFHIJKL'), 'U2': list('MABNCDEFQGHI')}
    # U1 relevant ranks 2,4,7: P@hit = 1/2,2/4,3/7.
    # U2 ranks 1,4,9: P@hit = 1,2/4,3/9; P is not retrieved.
    ap1 = (1/2 + 2/4 + 3/7) / 3
    ap2 = (1 + 2/4 + 3/9) / 4
    dcg1 = 1/math.log2(3) + 1/math.log2(5) + 1/math.log2(8)
    dcg2 = 1/math.log2(2) + 1/math.log2(5) + 1/math.log2(10)
    ideal1 = 1 + 1/math.log2(3) + 1/math.log2(4)
    ideal2 = ideal1 + 1/math.log2(5)
    for u, ap, recall, dcg, ideal in [('U1', ap1, 1, dcg1, ideal1), ('U2', ap2, .75, dcg2, ideal2)]:
        assert average_precision_at_k(truth[u], predictions[u]) == pytest.approx(ap)
        assert recall_at_k(truth[u], predictions[u]) == recall
        assert dcg_at_k(truth[u], predictions[u]) == pytest.approx(dcg)
        assert idcg_at_k(truth[u]) == pytest.approx(ideal)
        assert ndcg_at_k(truth[u], predictions[u]) == pytest.approx(dcg / ideal)
    result = evaluate_rankings(truth, predictions, eligible_articles=list('ABCDEFGHIJKLMNOPQ'))
    assert result.aggregate['map@12'] == pytest.approx((ap1 + ap2)/2)
    assert result.aggregate['ndcg@12'] == pytest.approx((dcg1/ideal1 + dcg2/ideal2)/2)
    assert result.aggregate['recall@12'] == .875
    assert mean_average_precision_at_k(truth, predictions) == pytest.approx((ap1+ap2)/2)


@pytest.mark.parametrize('function', [precision_at_k, recall_at_k, average_precision_at_k, ndcg_at_k])
def test_perfect_wrong_empty_and_ground_truth_duplicates(function):
    assert function(['A', 'B'], ['A', 'B'], 2) == 1
    assert function(['A', 'B'], ['C', 'D'], 2) == 0
    assert function(['A', 'A'], ['A'], 1) == 1
    assert function(['A'], [], 2) == 0
    assert function([], ['A'], 2) == 0


def test_duplicate_predictions_consume_original_ranks():
    truth, ranked = ['A', 'B'], ['A', 'A', 'B']
    assert precision_at_k(truth, ranked, 3) == 2/3
    assert recall_at_k(truth, ranked, 3) == 1
    assert average_precision_at_k(truth, ranked, 3) == pytest.approx((1 + 2/3)/2)
    assert dcg_at_k(truth, ranked, 3) == 1.5
    assert ndcg_at_k(truth, ranked, 3) == pytest.approx(1.5 / (1 + 1/math.log2(3)))
    assert recall_at_k(truth, ranked, 2) == .5


def test_early_late_short_and_more_truth_than_k():
    assert average_precision_at_k(['A'], ['A', 'X'], 2) == 1
    assert average_precision_at_k(['A'], ['X', 'A'], 2) == .5
    assert ndcg_at_k(['A'], ['X', 'A'], 2) == pytest.approx(1/math.log2(3))
    assert precision_at_k(['A'], ['A'], 12) == 1/12
    assert average_precision_at_k(['A', 'B', 'C'], ['A', 'B'], 2) == 1
    assert recall_at_k(['A', 'B', 'C'], ['A', 'B'], 2) == 2/3
    assert idcg_at_k(['A', 'B', 'C'], 2) == pytest.approx(1 + 1/math.log2(3))


@pytest.mark.parametrize('k', [0, -1, True, False, 1.2, '12', None])
@pytest.mark.parametrize('function', [precision_at_k, recall_at_k, average_precision_at_k, ndcg_at_k, dcg_at_k, candidate_recall_at_k])
def test_invalid_k(function, k):
    with pytest.raises(ValueError):
        function(['A'], ['A'], k)


@pytest.mark.parametrize('truth,predictions', [('A', ['A']), (['A'], 'A'), ([None], ['A']), (['A'], { 'A'}), (['A'], [1])])
def test_invalid_identifiers_and_unordered_predictions(truth, predictions):
    with pytest.raises(ValueError):
        average_precision_at_k(truth, predictions)


def test_missing_users_are_empty_not_dropped_and_macro_not_micro():
    result = evaluate_rankings({'b': ['A', 'B', 'C'], 'a': ['A'], 'no_labels': []}, {'a': ['A']},
                               eligible_articles=['A', 'B', 'C'])
    assert result.per_user.index.tolist() == ['a', 'b']
    assert result.aggregate['map@12'] == .5
    assert result.aggregate['recall@12'] == .5  # micro recall would be 1/4
    assert result.aggregate['excluded_empty_truth_users'] == 1
    with pytest.raises(ValueError, match='outside'):
        evaluate_rankings({'a': ['A']}, {'other': ['A']}, eligible_articles=['A'])
    with pytest.raises(ValueError, match='No evaluated'):
        evaluate_rankings({'a': []}, {}, eligible_articles=[])


def test_coverage_and_ineligible_check():
    predictions = {'a': ['A', 'A', 'X'], 'b': ['B']}
    assert catalogue_coverage(predictions, ['A', 'B', 'C'], 3) == 2/3
    assert validate_recommendations(predictions, ['A', 'B', 'C'], 3) == {
        'ineligible_positions': 1, 'ineligible_users': 1, 'ineligible_article_ids': ['X']}
    assert catalogue_coverage({}, [], 3) == 0
    with pytest.raises(ValueError, match='Ineligible recommendations'):
        evaluate_rankings({'a': ['A']}, {'a': ['X']}, eligible_articles=['A'])


def test_eligibility_truth_and_oracle_ceilings():
    truth = ['A', 'B', 'NEW']
    assert eligibility_recall_ceiling(truth, ['A', 'B'], 12) == 2/3
    assert eligibility_recall_ceiling(truth, ['A', 'B'], 1) == 1/3
    assert candidate_recall_at_k(truth, ['A', 'A', 'NEW'], 2) == 1/3
    assert candidate_recall_ceiling(truth, ['A', 'NEW'], ['A', 'B'], 12, 200) == 1/3
    result = evaluate_rankings({'u': truth}, {'u': ['A']}, eligible_articles=['A', 'B'],
                               candidates={'u': ['A', 'NEW']}, strict_eligibility=False)
    assert result.aggregate['recall@12'] == 1/3
    assert result.aggregate['candidate_recall@100'] == 2/3
    assert result.aggregate['candidate_recall_ceiling@12|100'] == 1/3
    assert result.diagnostics['candidates']['ineligible_positions'] == 1
    with pytest.raises(ValueError, match='Ineligible candidate'):
        evaluate_rankings({'u': truth}, {'u': ['A']}, eligible_articles=['A', 'B'], candidates={'u': ['NEW']})


def test_candidate_pool_recall_differs_from_final_list_ceiling():
    actual = [str(i) for i in range(20)]
    assert candidate_recall_at_k(actual, actual, 100) == 1
    assert candidate_recall_ceiling(actual, actual, actual, k=12) == 12/20
    assert candidate_recall_ceiling(actual, actual, actual, k=12, candidate_k=5) == 5/20


def test_long_tail_ties_aggregation_and_no_tail_users():
    assert long_tail_articles({'B': 2, 'A': 2, 'C': 1}, .34) == frozenset(['C'])  # ceil(1.02)=2
    assert long_tail_recall_at_k(['A'], ['A'], ['B']) is None
    result = evaluate_rankings({'a': ['A'], 'b': ['B', 'C'], 'c': ['NEW']},
        {'a': ['A'], 'b': ['B']}, eligible_articles=['A', 'B', 'C'],
        historical_popularity={'A': 10, 'B': 2, 'C': 1}, head_fraction=.10)
    assert result.aggregate['long_tail_users'] == 1
    assert result.aggregate['long_tail_recall@12'] == .5
    assert result.aggregate['recall@12'] == .5  # (1 + .5 + 0)/3
    no_tail = evaluate_rankings({'u': ['A']}, {}, eligible_articles=['A'], historical_popularity={'A': 1})
    assert no_tail.aggregate['long_tail_users'] == 0 and no_tail.aggregate['long_tail_recall@12'] is None
    with pytest.raises(ValueError, match='exactly'):
        evaluate_rankings({'u': ['A']}, {}, eligible_articles=['A'], historical_popularity={'B': 2})


@pytest.mark.parametrize('fraction', [-.1, 1.1, float('nan'), True])
def test_tail_fraction_validation(fraction):
    with pytest.raises(ValueError):
        long_tail_articles({'A': 1}, fraction)


def test_bootstrap_pair_alignment_determinism_and_independent_hand_enumeration():
    # With two users differences are [0,1]. The four possible paired draws have
    # means 0, .5, .5, 1; 95% percentile endpoints are 0 and 1.
    old, new = {'u1': .2, 'u2': .2}, {'u2': 1.2, 'u1': .2}
    result = paired_bootstrap_ci(old, new, iterations=1000, seed=7)
    assert result['absolute_improvement'] == .5
    assert result['relative_improvement'] == 2.5
    assert result['lower'] == 0 and result['upper'] == 1
    assert result == paired_bootstrap_ci(dict(reversed(list(old.items()))), new, iterations=1000, seed=7)
    assert paired_bootstrap_ci(old, old)['lower'] == paired_bootstrap_ci(old, old)['upper'] == 0
    zero = paired_bootstrap_ci({'u': 0}, {'u': .3}, iterations=10)
    assert zero['relative_improvement'] is None
    assert zero['absolute_improvement'] == zero['lower'] == zero['upper'] == pytest.approx(.3)


@pytest.mark.parametrize('old,new,kwargs', [({}, {}, {}), ({'a': 0}, {'b': 0}, {}),
    ({'a': float('nan')}, {'a': 0}, {}), ({'a': True}, {'a': 0}, {}),
    ({'a': 0}, {'a': 0}, {'iterations': 0}), ({'a': 0}, {'a': 0}, {'iterations': True}),
    ({'a': 0}, {'a': 0}, {'confidence': 1}), ({'a': 0}, {'a': 0}, {'seed': -1})])
def test_bootstrap_invalid_inputs(old, new, kwargs):
    with pytest.raises(ValueError):
        paired_bootstrap_ci(old, new, **kwargs)


def test_explicit_empty_and_missing_candidate_pools():
    result = evaluate_rankings({'a': ['A'], 'b': ['B']}, {'a': ['A']},
        eligible_articles=['A', 'B'], candidates={'a': ['A']})
    assert result.aggregate['candidate_recall@100'] == .5
    assert result.per_user.loc['b', 'candidate_recall@200'] == 0
    assert result.aggregate['coverage@12'] == .5
    assert long_tail_articles({'A': 1}, 0) == frozenset(['A'])
    assert long_tail_articles({'A': 1}, 1) == frozenset()
    assert eligibility_recall_ceiling([], [], 12) == 0


@pytest.mark.parametrize('kwargs', [{'candidate_ks': []}, {'candidate_ks': [100, 100]},
    {'candidate_ks': [True]}, {'candidate_ks': [0]}, {'strict_eligibility': 'yes'},
    {'candidates': {'extra': ['A']}}])
def test_aggregate_invalid_configuration(kwargs):
    with pytest.raises(ValueError):
        evaluate_rankings({'u': ['A']}, {}, eligible_articles=['A'], **kwargs)


def test_popularity_validation_and_bootstrap_population_order():
    for counts in [{'A': 0}, {'A': -1}, {'A': 1.5}, {'A': True}]:
        with pytest.raises(ValueError):
            long_tail_articles(counts)
    old = {'a': .1, 'b': .3, 'c': .6}
    new = {'c': .4, 'b': .4, 'a': .2}
    result = paired_bootstrap_ci(old, new, iterations=100, seed=1)
    assert result['absolute_improvement'] == pytest.approx(0)
    assert result['lower'] <= result['absolute_improvement'] <= result['upper']
    assert result == paired_bootstrap_ci(old, dict(reversed(list(new.items()))), iterations=100, seed=1)
