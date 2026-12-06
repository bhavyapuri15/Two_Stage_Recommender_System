"""R1 synthetic correctness tests; never inspect real transaction outcomes."""
from datetime import date, timedelta
import json
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from recsys.data import (Calendar, STORED_SCHEMA, TX_SCHEMA, join_metadata,
                         load_development, sampled, validate_transactions)
from recsys.prepare import compact_integer, find_last_date, prepare_data, prepare_metadata


def customer(number: int) -> str:
    return f'{number:064x}'


def config() -> dict:
    return {'csv_block_bytes': 1024, 'parquet_row_group_size': 2, 'compression': 'zstd',
            'sample_fraction': '0.5', 'sample_seed': 'test-seed'}


def raw_fixture(path: Path) -> pd.DataFrame:
    path.mkdir()
    calendar = Calendar(date(2020, 9, 22))
    rows = []
    for week in range(1, 13):
        for user in range(8):
            rows.append([str(calendar.bounds(week)[0]), customer(user), '0100000001', 0.123456789012345, 1])
    rows += [[str(calendar.start - timedelta(days=1)), customer(0), '0100000001', 0.0, 2], rows[0].copy()]
    frame = pd.DataFrame(rows, columns=TX_SCHEMA.names)
    # Include the real final calendar day, independent of ordering.
    frame.loc[frame.index[-3], 't_dat'] = '2020-09-22'
    frame.sample(frac=1, random_state=17).to_csv(path / 'transactions_train.csv', index=False)
    pd.DataFrame({'article_id': ['0100000001'], 'product_code': ['100000'], 'prod_name': ['NA']}).to_csv(path / 'articles.csv', index=False)
    pd.DataFrame({'customer_id': [customer(i) for i in range(8)], 'age': [20] * 7 + [None],
                  'FN': [1] * 6 + [None] * 2}).to_csv(path / 'customers.csv', index=False)
    return frame


@pytest.fixture
def prepared(tmp_path):
    source = raw_fixture(tmp_path / 'raw')
    root = tmp_path / 'prepared'
    manifest = prepare_data(tmp_path / 'raw', root, config())
    return root, source, manifest


def test_all_calendar_days_and_outer_boundaries():
    calendar = Calendar(date(2020, 9, 22))
    days = [calendar.start + timedelta(days=i) for i in range(-1, 85)]
    assigned = calendar.assign(pa.array(days, type=pa.date32()))
    assert assigned[0] == assigned[-1] == 0
    np.testing.assert_array_equal(assigned[1:-1], np.repeat(np.arange(1, 13), 7))
    for week in range(1, 12):
        assert calendar.bounds(week)[1] == calendar.bounds(week + 1)[0]
    assert calendar.bounds(12)[1] == calendar.last_date + timedelta(days=1)
    with pytest.raises(ValueError):
        calendar.bounds(0)


def test_actual_preparation_preserves_values_duplicates_and_counts(prepared):
    root, source, manifest = prepared
    frame = load_development(root)
    assert frame.shape == (89, 6)  # 11 * 8 plus an intentional duplicate.
    assert frame['article_id'].unique().tolist() == ['0100000001']
    assert set(frame['price']) == {0.123456789012345}
    assert manifest['development']['shape'] == [89, 6]
    assert len(frame[frame['customer_id'].eq(customer(0)) & frame['week'].eq(1)]) == 2
    assert frame['t_dat'].min() == date(2020, 7, 1)
    assert frame['t_dat'].max() < date(2020, 9, 16)
    assert 'raw_rows' not in json.dumps(manifest)
    metadata = pd.read_parquet(root / 'metadata/articles.parquet')
    assert metadata.loc[0, 'prod_name'] == 'NA'
    assert metadata.loc[0, 'product_code'] == 100000
    audit = json.loads((root / 'heldout/ingestion_audit.json').read_text())
    assert audit['raw_rows'] == len(source)
    assert audit['outside_84_days'] == 1
    assert audit['retained_84_days'] == len(source) - 1


def test_complete_selected_histories_and_order_independence(prepared):
    root, _, manifest = prepared
    full, subset = load_development(root), load_development(root, subset=True)
    ids = [customer(i) for i in range(8) if sampled(customer(i), '0.5', 'test-seed')]
    expected = full[full['customer_id'].isin(ids)].reset_index(drop=True)
    pd.testing.assert_frame_equal(subset, expected)
    assert manifest['development']['selected_customers'] == len(ids)
    values = [customer(i) for i in range(50)]
    assert {v: sampled(v) for v in values} == {v: sampled(v) for v in values[::-1]}
    script = 'from recsys.data import sampled; print(sampled("stable-customer", "0.5", "seed"))'
    outputs = [subprocess.check_output([sys.executable, '-c', script], text=True) for _ in range(2)]
    assert outputs[0] == outputs[1]


@pytest.mark.parametrize('weeks', [[12], [0], [-1], [13], [1, 12], ['W1'], [True], [1, 1]])
def test_reject_non_development_access(prepared, weeks):
    with pytest.raises(ValueError):
        load_development(prepared[0], weeks=weeks)


def test_never_opens_heldout_and_rejects_corrupt_dev_partition(prepared, monkeypatch):
    root = prepared[0]
    original = pq.ParquetFile
    def guarded(path, *args, **kwargs):
        assert 'heldout' not in Path(path).parts
        return original(path, *args, **kwargs)
    monkeypatch.setattr(pq, 'ParquetFile', guarded)
    load_development(root)
    target = next((root / 'development/week=01').glob('*.parquet'))
    row = {'t_dat': [date(2020, 9, 16)], 'customer_id': [customer(0)],
           'article_id': ['0100000001'], 'price': [0.1], 'sales_channel_id': [1], 'week': [1]}
    pq.write_table(pa.Table.from_pydict(row, schema=STORED_SCHEMA), target)
    with pytest.raises(ValueError, match='boundary'):
        load_development(root, weeks=[1])


def test_reject_symlinked_partition(prepared):
    root = prepared[0]
    folder = root / 'subset/week=01'
    folder.rename(root / 'old-subset')
    folder.symlink_to(root / 'heldout/W12', target_is_directory=True)
    with pytest.raises(ValueError, match='symlinked'):
        load_development(root, subset=True)


def test_empty_week_list_is_typed(prepared):
    empty = load_development(prepared[0], weeks=[])
    assert empty.shape == (0, 6)
    assert str(empty['article_id'].dtype) == 'string[pyarrow]'


def test_empty_subset_and_no_overwrite(tmp_path):
    raw_fixture(tmp_path / 'raw')
    settings = config() | {'sample_fraction': '0'}
    root = tmp_path / 'out'
    prepare_data(tmp_path / 'raw', root, settings)
    assert load_development(root, subset=True).shape == (0, 6)
    with pytest.raises(FileExistsError):
        prepare_data(tmp_path / 'raw', root, settings)


def test_metadata_join_cardinality_missing_keys_and_empty_input():
    tx = pd.DataFrame({'article_id': ['001', '001']})
    meta = pd.DataFrame({'article_id': ['001'], 'name': ['dress']})
    assert len(join_metadata(tx, meta, 'article_id')) == 2
    with pytest.raises(ValueError, match='unique'):
        join_metadata(tx, pd.concat([meta, meta]), 'article_id')
    with pytest.raises(ValueError, match='missing metadata'):
        join_metadata(pd.DataFrame({'article_id': ['002']}), meta, 'article_id')
    assert join_metadata(tx.iloc[:0], meta, 'article_id').empty


@pytest.mark.parametrize('value', [-1, 256, 1.1, float('inf')])
def test_numeric_conversion_checks_before_downcast(value):
    with pytest.raises((ValueError, OverflowError)):
        compact_integer(pd.Series([value], name='age'), maximum=120)


def test_metadata_nulls_and_duplicate_keys(tmp_path):
    path = tmp_path / 'customers.csv'
    path.write_text('customer_id,age,FN\n' + customer(0) + ',,\n')
    frame, report = prepare_metadata(path, 'customers')
    assert frame['age'].isna().all() and frame['FN'].isna().all()
    assert report['missing']['age'] == 1
    path.write_text('customer_id\n' + customer(0) + '\n' + customer(0) + '\n')
    with pytest.raises(ValueError, match='unique'):
        prepare_metadata(path, 'customers')


@pytest.mark.parametrize('column,value', [('price', -0.1), ('price', float('inf')),
    ('article_id', '100000001'), ('customer_id', 'unknown'), ('sales_channel_id', 3), ('price', None)])
def test_transaction_validation(column, value):
    row = {'t_dat': [date(2020, 1, 1)], 'customer_id': [customer(0)],
           'article_id': ['0100000001'], 'price': [0.1], 'sales_channel_id': [1]}
    row[column] = [value]
    with pytest.raises(ValueError):
        validate_transactions(pa.Table.from_pydict(row, schema=TX_SCHEMA))


def test_empty_and_invalid_dates_fail(tmp_path):
    path = tmp_path / 'transactions.csv'
    path.write_text('t_dat\n')
    with pytest.raises(ValueError, match='Empty'):
        find_last_date(path, 1024)
    path.write_text('t_dat\n2020-02-30\n')
    with pytest.raises(pa.ArrowInvalid):
        find_last_date(path, 1024)


def test_missing_metadata_and_failed_output_are_explicit(tmp_path):
    raw_fixture(tmp_path / 'raw')
    (tmp_path / 'raw/articles.csv').write_text('article_id\n0000000002\n')
    with pytest.raises(ValueError, match='missing metadata'):
        prepare_data(tmp_path / 'raw', tmp_path / 'out', config())
    assert not (tmp_path / 'out').exists()
    assert not list(tmp_path.glob('.out-staging-*'))


def test_required_column_missing(tmp_path):
    raw_fixture(tmp_path / 'raw')
    (tmp_path / 'raw/transactions_train.csv').write_text('t_dat,article_id\n')
    with pytest.raises(ValueError, match='required CSV columns'):
        prepare_data(tmp_path / 'raw', tmp_path / 'out', config())


def test_unknown_metadata_sentinel_preserved(tmp_path):
    path = tmp_path / 'articles.csv'
    path.write_text('article_id,product_type_no,product_type_name\n0100000001,-1,Unknown\n0000000002,762,Other\n')
    frame, _ = prepare_metadata(path, 'articles')
    assert frame['product_type_no'].tolist() == [-1, 762]
    assert str(frame['product_type_no'].dtype) == 'int16[pyarrow]'
    with pytest.raises(ValueError):
        compact_integer(pd.Series([-2]), minimum=-1)


def test_loader_detects_missing_rows(prepared):
    root = prepared[0]
    part = next((root / 'development/week=01').glob('*.parquet'))
    table = pq.ParquetFile(part).read()
    pq.write_table(table.slice(0, max(0, len(table) - 1)), part)
    with pytest.raises(ValueError, match='row count'):
        load_development(root)
