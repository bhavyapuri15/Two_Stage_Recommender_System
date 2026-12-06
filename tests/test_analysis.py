"""Hand-verifiable definitions: no actual dataset access."""
from datetime import date

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from recsys.analysis import benchmark_loads, popularity, repeat_purchases, sparsity, weekly_analysis
from recsys.data import STORED_SCHEMA


def toy():
    return pd.DataFrame([
        ('u1', '01', 1), ('u1', '01', 1), ('u2', '02', 1),
        ('u1', '01', 9), ('u1', '01', 9), ('u1', '02', 9), ('u3', '03', 9),
        ('u3', '03', 10), ('u3', '04', 10),
    ], columns=['customer_id', 'article_id', 'week'])


def test_sparsity_uses_distinct_pairs_not_transactions():
    report = sparsity(toy())
    assert report['distinct_pairs'] == 5
    assert report['possible_pairs'] == 3 * 4
    assert report['unobserved_pair_fraction'] == pytest.approx(1 - 5 / 12)


def test_repeat_purchases_strictly_before_label_and_two_denominators():
    result = repeat_purchases(toy())
    assert result[0]['repeat_transactions'] == 2
    assert result[0]['transaction_repeat_share'] == 2 / 4
    assert result[0]['distinct_pair_repeat_share'] == 1 / 3
    assert result[1]['transaction_repeat_share'] == 1 / 2
    assert result[2]['transaction_repeat_share'] is None
    # Appending future observations must not affect W9's descriptive result.
    later = pd.concat([toy(), pd.DataFrame([('u1', '02', 11)], columns=toy().columns)])
    assert repeat_purchases(later)[0] == result[0]


def test_concentration_ceiling_and_deterministic_ties():
    frame = toy()
    report, articles, _ = popularity(frame)
    assert report['top_1_percent']['article_count'] == 1
    assert report['top_1_percent']['transaction_share'] == 4 / 9
    assert articles['id'].tolist() == ['01', '02', '03', '04']


def test_novelty_and_top_k_jaccard():
    frame = pd.DataFrame([('a', '01', 1), ('b', '02', 1), ('a', '01', 2),
                          ('c', '03', 2)], columns=toy().columns)
    result = weekly_analysis(frame, top_k=2)
    assert result[0]['novelty'] is None
    assert result[1]['novelty']['new_customers'] == 1
    assert result[1]['novelty']['new_article_share'] == .5
    assert result[1]['previous_week_top_k_jaccard'] == pytest.approx(1 / 3)


def test_empty_analysis_has_explicit_undefined_denominators():
    empty = toy().iloc[:0]
    assert sparsity(empty)['unobserved_pair_fraction'] is None
    assert repeat_purchases(empty)[0]['transaction_repeat_share'] is None
    assert popularity(empty)[0]['top_1_percent']['transaction_share'] is None
    assert weekly_analysis(empty)[1]['previous_week_top_k_jaccard'] is None


def test_comparable_benchmark_preserves_ids_prices_duplicates_and_schema(tmp_path):
    row = {'t_dat': [date(2020, 7, 1)] * 2, 'customer_id': ['0' * 64] * 2,
           'article_id': ['0100000001'] * 2, 'price': [0.123456789012345] * 2,
           'sales_channel_id': [1, 1], 'week': [1, 1]}
    table = pa.Table.from_pydict(row, schema=STORED_SCHEMA)
    path = tmp_path / 'rows.parquet'
    pq.write_table(table, path)
    report = benchmark_loads(table.to_pandas(types_mapper=pd.ArrowDtype), [path], tmp_path, 1)
    assert report['rows'] == 2
    assert report['csv_bytes'] > 0
    assert len(report['seconds']['parquet']) == 1
