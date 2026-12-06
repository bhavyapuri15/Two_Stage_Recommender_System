"""Descriptive R1 analysis of already isolated development transactions."""
from pathlib import Path
import math
import statistics
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.csv as pacsv
import pyarrow.parquet as pq

from recsys.data import STORED_SCHEMA


def ratio(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def sparsity(frame: pd.DataFrame) -> dict:
    users = int(frame['customer_id'].nunique())
    items = int(frame['article_id'].nunique())
    pairs = len(frame[['customer_id', 'article_id']].drop_duplicates())
    denominator = users * items
    return {'observed_users': users, 'observed_articles': items, 'distinct_pairs': pairs,
            'possible_pairs': denominator,
            'unobserved_pair_fraction': 1 - pairs / denominator if denominator else None,
            'definition': '1 - distinct development customer-article pairs / (observed development users * observed development articles)'}


def repeat_purchases(frame: pd.DataFrame, label_weeks=(9, 10, 11)) -> list[dict]:
    pair = ['customer_id', 'article_id']
    # First observed week suffices to test whether a pair exists strictly earlier.
    first = frame.groupby(pair, observed=True, sort=False)['week'].min().rename('first_week').reset_index()
    result = []
    for week in label_weeks:
        if week not in range(2, 12):
            raise ValueError('Repeat EDA requires a W2–W11 label week')
        labels = frame.loc[frame['week'].eq(week), pair]
        checked = labels.merge(first, on=pair, how='left', validate='many_to_one', sort=False)
        distinct = checked.drop_duplicates(pair)
        repeated_rows = int(checked['first_week'].lt(week).sum())
        repeated_pairs = int(distinct['first_week'].lt(week).sum())
        result.append({'week': week, 'transactions': len(labels), 'repeat_transactions': repeated_rows,
                       'transaction_repeat_share': ratio(repeated_rows, len(labels)),
                       'distinct_pairs': len(distinct), 'repeat_pairs': repeated_pairs,
                       'distinct_pair_repeat_share': ratio(repeated_pairs, len(distinct))})
    return result


def ranked_counts(series: pd.Series) -> pd.DataFrame:
    counts = series.value_counts().rename_axis('id').rename('purchases').reset_index()
    return counts.sort_values(['purchases', 'id'], ascending=[False, True], kind='stable').reset_index(drop=True)


def popularity(frame: pd.DataFrame) -> tuple[dict, pd.DataFrame, pd.DataFrame]:
    articles, customers = ranked_counts(frame['article_id']), ranked_counts(frame['customer_id'])
    report = {}
    for fraction in (0.01, 0.10):
        k = math.ceil(fraction * len(articles))
        purchases = int(articles['purchases'].iloc[:k].sum())
        report[f'top_{round(fraction * 100)}_percent'] = {
            'article_count': k, 'transactions': purchases, 'transaction_share': ratio(purchases, len(frame))}
    for name, counts in [('article', articles), ('customer', customers)]:
        report[f'{name}_purchase_frequency'] = {
            'minimum': int(counts['purchases'].min()) if len(counts) else None,
            'median': float(counts['purchases'].median()) if len(counts) else None,
            'p90': float(counts['purchases'].quantile(0.9)) if len(counts) else None,
            'p99': float(counts['purchases'].quantile(0.99)) if len(counts) else None,
            'maximum': int(counts['purchases'].max()) if len(counts) else None}
    return report, articles, customers


def weekly_analysis(frame: pd.DataFrame, top_k: int = 100) -> list[dict]:
    if top_k < 1:
        raise ValueError('top_k must be positive')
    seen_users, seen_articles = set(), set()
    previous_top = None
    report = []
    for week in range(1, 12):
        rows = frame.loc[frame['week'].eq(week)]
        users, articles = set(rows['customer_id'].unique()), set(rows['article_id'].unique())
        new_users, new_articles = users - seen_users, articles - seen_articles
        top = ranked_counts(rows['article_id'])['id'].iloc[:top_k].tolist()
        top_set = set(top)
        union = top_set | previous_top if previous_top is not None else set()
        entry = {'week': week, 'transactions': len(rows), 'customers': len(users), 'articles': len(articles),
                 'top_five_articles': top[:5],
                 'previous_week_top_k_jaccard': ratio(len(top_set & previous_top), len(union)) if previous_top is not None else None}
        if week == 1:
            entry['novelty'] = None  # No prior slice history: do not call everybody "new".
        else:
            entry['novelty'] = {
                'new_customers': len(new_users), 'new_customer_share': ratio(len(new_users), len(users)),
                'new_customer_transaction_share': ratio(int(rows['customer_id'].isin(new_users).sum()), len(rows)),
                'new_articles': len(new_articles), 'new_article_share': ratio(len(new_articles), len(articles)),
                'new_article_transaction_share': ratio(int(rows['article_id'].isin(new_articles).sum()), len(rows))}
        report.append(entry)
        seen_users.update(users)
        seen_articles.update(articles)
        previous_top = top_set
    return report


def benchmark_loads(frame: pd.DataFrame, parquet_paths: list[Path], output: Path, repeats: int) -> dict:
    """Same development rows/columns/order/dtypes; measure loading, not validation."""
    if repeats < 1:
        raise ValueError('Benchmark repeats must be positive')
    output.mkdir(parents=True, exist_ok=True)
    fixture = output / 'development_benchmark.csv'
    frame.to_csv(fixture, index=False)

    def read_csv():
        return pacsv.read_csv(fixture, convert_options=pacsv.ConvertOptions(
            column_types={field.name: field.type for field in STORED_SCHEMA},
            include_columns=STORED_SCHEMA.names)).to_pandas(types_mapper=pd.ArrowDtype)

    def read_parquet():
        tables = [pq.ParquetFile(path).read() for path in parquet_paths]
        table = pa.concat_tables(tables) if tables else pa.Table.from_batches([], schema=STORED_SCHEMA)
        return table.to_pandas(types_mapper=pd.ArrowDtype)

    readers = {'csv': read_csv, 'parquet': read_parquet}
    durations = {'csv': [], 'parquet': []}
    for read in readers.values():
        loaded = read()
        pd.testing.assert_frame_equal(frame, loaded)
        del loaded
    for repeat in range(repeats):
        for kind in (['csv', 'parquet'] if repeat % 2 == 0 else ['parquet', 'csv']):
            start = time.perf_counter()
            loaded = readers[kind]()
            durations[kind].append(time.perf_counter() - start)
            pd.testing.assert_frame_equal(frame, loaded)  # Deliberately outside timing.
            del loaded
    medians = {kind: statistics.median(values) for kind, values in durations.items()}
    return {'conditions': 'Same full W1–W11 rows, 6 columns, order and Arrow dtypes; warm-cache, one warmup each, alternating order; parsing included, equality checking and writing excluded',
            'rows': len(frame), 'repeats': repeats, 'seconds': durations, 'median_seconds': medians,
            'csv_over_parquet_median_ratio': medians['csv'] / medians['parquet'],
            'csv_bytes': fixture.stat().st_size,
            'parquet_bytes': sum(path.stat().st_size for path in parquet_paths)}
