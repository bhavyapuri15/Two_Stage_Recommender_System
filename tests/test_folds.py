from datetime import date
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

from conftest import item, user
from recsys.folds import (FinalTestAccessError, IDMap, build_dataset, evaluation_population,
                         get_fold, load_ground_truth, ranker_training_inputs)


def test_fold_definitions():
    for w in (9, 10, 11, 12):
        fold = get_fold(w)
        assert fold.history_weeks == tuple(range(1, w))
        assert fold.ranker_label_weeks == (w - 2, w - 1)
        assert fold.final == (w == 12)


def test_history_catalogue_maps_and_segments(source_factory):
    source = source_factory([(1, 1, 1, .1), (8, 1, 2, .2), (9, 1, 3, .3), (9, 2, 4, .4)])
    inputs = build_dataset(9, source=source, subset=False)
    assert source.calls == [tuple(range(1, 9))]
    assert inputs.cutoff == date(2020, 8, 26)
    assert len(inputs.history) == 2
    assert inputs.eligible_articles == (item(1), item(2))
    assert inputs.article_map.to_index == {item(1): 1, item(2): 2}
    np.testing.assert_array_equal(inputs.encode_customers([user(1), user(2)]), [1, 0])
    labels = load_ground_truth(9, source=source, subset=False)
    assert labels.articles_by_customer == {user(1): frozenset([item(3)]), user(2): frozenset([item(4)])}
    population = evaluation_population(inputs, labels)
    assert population['cold_start'].tolist() == [False, True]
    assert population['requires_popularity_fallback'].tolist() == [False, True]
    assert set(labels.articles_by_customer[user(2)]) - set(inputs.eligible_articles) == {item(4)}


def test_empty_history_is_valid_and_labels_deduplicated(source_factory):
    source = source_factory([(9, 3, 2, .1), (9, 3, 2, .1)])
    inputs = build_dataset(9, source=source, subset=False)
    labels = load_ground_truth(9, source=source, subset=False)
    assert inputs.history.empty and inputs.customer_statistics.empty
    assert inputs.eligible_articles == () and inputs.article_popularity.empty
    assert inputs.customer_map.encode([user(3)]).tolist() == [0]
    assert len(labels.purchases) == 2 and len(labels.articles_by_customer[user(3)]) == 1
    assert evaluation_population(inputs, labels)['cold_start'].all()


def test_ranker_examples_use_their_own_cutoffs(source_factory):
    source = source_factory([(6, 1, 1, .1), (7, 1, 2, .1), (8, 1, 3, .1), (9, 1, 4, .1)])
    seven, eight = ranker_training_inputs(9, source=source, subset=False)
    assert seven.label_week == 7 and seven.eligible_articles == (item(1),)
    assert eight.label_week == 8 and eight.eligible_articles == (item(1), item(2))
    assert seven.cutoff == date(2020, 8, 12)
    assert eight.cutoff == date(2020, 8, 19)
    assert source.calls == [tuple(range(1, 7)), tuple(range(1, 8))]


@pytest.mark.parametrize('function', [build_dataset, load_ground_truth, ranker_training_inputs])
def test_final_guard_precedes_any_file_access(function):
    with pytest.raises(FinalTestAccessError):
        function(12, root=Path('/does-not-exist'))


@pytest.mark.parametrize('week', [0, 1, 13, True, 9.0, '9'])
def test_invalid_label_week(week):
    with pytest.raises(ValueError):
        build_dataset(week, root=Path('/does-not-exist'))


def test_source_cannot_smuggle_future_rows(source_factory):
    source = source_factory([(9, 1, 1, .1)])
    source.load = lambda weeks, subset: source.frame.copy()
    with pytest.raises(ValueError, match='outside requested'):
        build_dataset(9, source=source, subset=False)


def test_source_cannot_lie_about_week(source_factory):
    source = source_factory([(8, 1, 1, .1)])
    source.frame['week'] = 7
    with pytest.raises(ValueError, match='date/week'):
        build_dataset(9, source=source, subset=False)


def test_population_cannot_mix_fold_or_subset(source_factory):
    source = source_factory([(1, 1, 1, .1), (9, 1, 1, .1)])
    x = build_dataset(9, source=source, subset=False)
    with pytest.raises(ValueError, match='differ'):
        evaluation_population(x, load_ground_truth(10, source=source, subset=False))
    with pytest.raises(ValueError, match='differ'):
        evaluation_population(x, load_ground_truth(9, source=source, subset=True))


def test_maps_are_sorted_unknown_reserved_and_validate_ids():
    mapping = IDMap(('0001', '0002'))
    assert mapping.encode(['0002', 'future', '0001']).tolist() == [2, 0, 1]
    for bad in [('a', 'a'), ('b', 'a'), ('',), (1,)]:
        with pytest.raises(ValueError):
            IDMap(bad)
    for ids in ['one string', [None], [1]]:
        with pytest.raises(ValueError):
            mapping.encode(ids)


def test_input_order_does_not_change_history_or_stats(source_factory):
    rows = [(8, 2, 2, .2), (1, 1, 1, .1), (1, 1, 1, .1)]
    a = build_dataset(9, source=source_factory(rows), subset=False)
    b = build_dataset(9, source=source_factory(rows[::-1]), subset=False)
    pd.testing.assert_frame_equal(a.history, b.history)
    pd.testing.assert_frame_equal(a.article_popularity, b.article_popularity)
    assert a.customer_map == b.customer_map


def test_final_guard_never_calls_synthetic_source(source_factory):
    source = source_factory([(12, 999, 999, 1e50)])
    for function in (build_dataset, load_ground_truth, ranker_training_inputs):
        with pytest.raises(FinalTestAccessError):
            function(12, source=source, subset=False)
    assert source.calls == []


def test_subset_membership_and_catalogue_only_from_selected_history(source_factory):
    from recsys.data import sampled
    selected = next(i for i in range(100) if sampled(user(i)))
    unselected = next(i for i in range(100) if not sampled(user(i)))
    source = source_factory([(1, selected, 1, .1), (1, unselected, 2, .2), (9, selected, 3, .3)])
    subset = build_dataset(9, source=source, subset=True)
    full = build_dataset(9, source=source, subset=False)
    assert subset.eligible_articles == (item(1),)
    assert full.eligible_articles == (item(1), item(2))
    assert load_ground_truth(9, source=source, subset=True).customers == (user(selected),)
