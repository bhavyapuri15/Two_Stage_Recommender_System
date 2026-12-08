"""Synthetic R2 canaries; future models must extend these invariance checks."""
import numpy as np
import pandas as pd
import pytest

from conftest import item, user
from recsys.folds import build_dataset, load_ground_truth
from recsys.metrics import mean_average_precision_at_k


def assert_prediction_inputs_equal(a, b, query_ids):
    """Extension point: add future candidates/features/retrieval artifacts here."""
    assert (a.label_week, a.cutoff, a.calendar, a.subset, a.metadata_policy) == (
        b.label_week, b.cutoff, b.calendar, b.subset, b.metadata_policy)
    for name in ('history', 'article_popularity', 'customer_statistics'):
        pd.testing.assert_frame_equal(getattr(a, name), getattr(b, name))
    assert a.customer_map == b.customer_map and a.article_map == b.article_map
    assert a.eligible_articles == b.eligible_articles
    assert a.historical_customers == b.historical_customers
    np.testing.assert_array_equal(a.encode_customers(query_ids), b.encode_customers(query_ids))


@pytest.mark.parametrize('week', [7, 8, 9, 10, 11])
def test_future_injection_canary(source_factory, week):
    base = [(w, 1, 1, .1) for w in range(1, 12)] + [(2, 2, 2, .2)]
    injection = [(week, 1, 999, 1e100), (week, 999, 1, .001), (week, 999, 999, .3)]
    injection += [(week + 1, 1, 999, 1e99)] * 100
    original, modified = source_factory(base), source_factory(base + injection)
    before = build_dataset(week, source=original, subset=False)
    after = build_dataset(week, source=modified, subset=False)
    fixed_query_ids = [user(1), user(2), user(999)]
    assert_prediction_inputs_equal(before, after, fixed_query_ids)
    labels_before = load_ground_truth(week, source=original, subset=False)
    labels_after = load_ground_truth(week, source=modified, subset=False)
    assert labels_before.articles_by_customer != labels_after.articles_by_customer
    assert item(999) not in after.article_map.ids
    assert user(999) not in after.customer_map.ids


def test_label_shuffle_destroys_known_personalised_signal():
    # No learned recommender is introduced: one correct unique item per user.
    users = [user(i) for i in range(32)]
    actual = {u: [item(i)] for i, u in enumerate(users)}
    predictions = {u: list(items) for u, items in actual.items()}
    order = np.random.default_rng(42).permutation(len(users))
    shuffled = {u: actual[users[int(order[i])]] for i, u in enumerate(users)}
    expected = sum(int(order[i] == i) for i in range(len(users))) / len(users)
    assert mean_average_precision_at_k(actual, predictions) == 1
    assert mean_average_precision_at_k(shuffled, predictions) == expected
    assert expected < 1
    # This demonstrates broken alignment, not proof that a trained model is safe.


def test_cutoff_shift_allows_exactly_previous_label_week(source_factory):
    source = source_factory([(1, 1, 1, .1), (8, 1, 1, .1), (9, 2, 2, .2),
                             (9, 1, 1, .3), (10, 3, 3, 1e9), (11, 4, 4, .4)])
    nine = build_dataset(9, source=source, subset=False)
    ten = build_dataset(10, source=source, subset=False)
    assert len(ten.history) - len(nine.history) == 2
    assert nine.eligible_articles == (item(1),)
    assert ten.eligible_articles == (item(1), item(2))
    assert ten.history['week'].max() == 9 and item(3) not in ten.eligible_articles
    assert nine.article_popularity['transactions'].tolist() == [2]
    assert ten.article_popularity['transactions'].tolist() == [3, 1]
    assert ten.customer_statistics.set_index('customer_id').loc[user(2), 'days_since_last_purchase'] == 7
    assert ten.customer_statistics.set_index('customer_id').loc[user(1), 'days_since_last_purchase'] == 7
    # User 1's last W8 record is 7 days before W9 cutoff, before shifting.
    assert nine.customer_statistics.iloc[0]['days_since_last_purchase'] == 7
