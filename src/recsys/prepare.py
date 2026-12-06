"""Bounded-memory raw ingestion. This module alone writes the isolated W12 data."""

from datetime import date
import csv
import hashlib
import json
from pathlib import Path
import shutil
import tempfile
import time

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.csv as pacsv
import pyarrow.parquet as pq

from recsys.data import Calendar, STORED_SCHEMA, TX_SCHEMA, sampled, validate_transactions

ARTICLE_NUMERIC = {
    'product_code', 'product_type_no', 'graphical_appearance_no', 'colour_group_code',
    'perceived_colour_value_id', 'perceived_colour_master_id', 'department_no',
    'index_group_no', 'section_no', 'garment_group_no',
}


def inspect_header(path: Path, required: list[str]) -> list[str]:
    with path.open(newline='', encoding='utf-8-sig') as handle:
        columns = next(csv.reader(handle), [])
    if not columns or len(columns) != len(set(columns)) or not set(required) <= set(columns):
        raise ValueError(f'Invalid/missing required CSV columns in {path.name}')
    return columns


def transaction_batches(path: Path, block_bytes: int, *, dates_only: bool = False):
    schema = pa.schema([TX_SCHEMA.field('t_dat')]) if dates_only else TX_SCHEMA
    with pacsv.open_csv(path, read_options=pacsv.ReadOptions(block_size=block_bytes),
                       convert_options=pacsv.ConvertOptions(
                           column_types={f.name: f.type for f in schema},
                           include_columns=schema.names, strings_can_be_null=True,
                           null_values=[''])) as reader:
        for batch in reader:
            yield pa.Table.from_batches([batch], schema=schema)


def find_last_date(path: Path, block_bytes: int) -> date:
    """Permitted ingestion-only date scan; never summarizes held-out outcomes."""
    last = None
    for table in transaction_batches(path, block_bytes, dates_only=True):
        if table['t_dat'].null_count:
            raise ValueError('Missing transaction date')
        maximum = pc.max(table['t_dat']).as_py()
        if maximum is not None:
            last = maximum if last is None else max(last, maximum)
    if last is None:
        raise ValueError('Empty transaction input')
    return last


def compact_integer(series: pd.Series, maximum: int = 2**32 - 1, minimum: int = 0) -> pd.Series:
    numeric = pd.to_numeric(series, errors='raise')
    present = numeric.dropna()
    if len(present) and (not np.isfinite(present).all() or (present < minimum).any()
                         or (present > maximum).any() or (present % 1 != 0).any()):
        raise ValueError(f'Invalid integer range in {series.name}')
    observed_max = 0 if present.empty else int(present.max())
    signed = len(present) > 0 and present.min() < 0
    bits = next(bits for bits in (8, 16, 32, 64) if observed_max <= 2**(bits - int(signed)) - 1
                and (not signed or present.min() >= -(2**(bits - 1))))
    return numeric.astype(f'{"int" if signed else "uint"}{bits}[pyarrow]')


def prepare_metadata(path: Path, kind: str) -> tuple[pd.DataFrame, dict]:
    key = 'article_id' if kind == 'articles' else 'customer_id'
    inspect_header(path, [key])
    frame = pd.read_csv(path, dtype='string[pyarrow]', keep_default_na=False, na_values=[''])
    before_bytes = int(frame.memory_usage(index=True, deep=True).sum())
    if frame.empty or frame[key].isna().any() or frame[key].duplicated().any():
        raise ValueError(f'{kind} must contain unique, nonmissing metadata IDs')
    pattern = r'[0-9]{10}' if kind == 'articles' else r'[0-9a-f]{64}'
    if not frame[key].str.fullmatch(pattern).all():
        raise ValueError(f'Invalid {kind} identifier')
    for name in frame.columns:
        if kind == 'articles' and name in ARTICLE_NUMERIC:
            frame[name] = compact_integer(frame[name], minimum=-1)
        elif kind == 'customers' and name in ('FN', 'Active', 'age'):
            frame[name] = compact_integer(frame[name], 120 if name == 'age' else 1)
            if name != 'age' and not frame[name].dropna().eq(1).all():
                raise ValueError('Customer flags must be 1 or missing')
        elif name not in (key, 'postal_code', 'detail_desc'):
            category = frame[name].astype('category')
            if category.memory_usage(deep=True) < frame[name].memory_usage(deep=True):
                frame[name] = category
    report = {'shape': list(frame.shape), 'rows_before': len(frame), 'rows_after': len(frame),
              'bytes_before': before_bytes, 'bytes_after': int(frame.memory_usage(index=True, deep=True).sum()),
              'dtypes': {k: str(v) for k, v in frame.dtypes.items()},
              'missing': {k: int(v) for k, v in frame.isna().sum().items()}}
    return frame, report


def write_part(table: pa.Table, folder: Path, part: int, config: dict) -> None:
    folder.mkdir(parents=True, exist_ok=True)
    pq.write_table(table, folder / f'part-{part:05d}.parquet',
                   compression=config['compression'],
                   row_group_size=config['parquet_row_group_size'],
                   use_dictionary=['article_id', 'sales_channel_id', 'week'])


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open('rb') as handle:
        for block in iter(lambda: handle.read(8 * 1024 * 1024), b''):
            digest.update(block)
    return digest.hexdigest()


def prepare_data(raw: Path, output: Path, config: dict) -> dict:
    """Publish atomically; public report excludes W12 counts and distributions."""
    started = time.perf_counter()
    if output.exists():
        raise FileExistsError('Output exists; choose a new output_dir to preserve prior runs')
    sampled('config-validation', config['sample_fraction'], config['sample_seed'])
    if config['csv_block_bytes'] <= 0 or config['parquet_row_group_size'] <= 0:
        raise ValueError('Block and row group sizes must be positive')
    paths = {name: raw / f'{name}.csv' for name in ('articles', 'customers', 'transactions_train')}
    headers = {name: inspect_header(path, TX_SCHEMA.names if name == 'transactions_train' else
                                    ['article_id' if name == 'articles' else 'customer_id'])
               for name, path in paths.items()}
    signatures = {name: (p.stat().st_size, p.stat().st_mtime_ns) for name, p in paths.items()}
    calendar = Calendar(find_last_date(paths['transactions_train'], config['csv_block_bytes']))
    output.parent.mkdir(parents=True, exist_ok=True)
    staging = Path(tempfile.mkdtemp(prefix=f'.{output.name}-staging-', dir=output.parent))
    try:
        (staging / 'metadata').mkdir()
        (staging / 'heldout').mkdir(mode=0o700)
        (staging / 'heldout/W12').mkdir(mode=0o700)
        reports, keys = {}, {}
        for name in ('articles', 'customers'):
            frame, reports[name] = prepare_metadata(paths[name], name)
            key = 'article_id' if name == 'articles' else 'customer_id'
            keys[key] = pa.array(frame[key], type=pa.string())
            frame.to_parquet(staging / f'metadata/{name}.parquet', index=False, compression=config['compression'])
            del frame
        counts = {week: 0 for week in range(1, 13)}
        subset_counts = {week: 0 for week in range(1, 12)}
        membership: dict[str, bool] = {}
        raw_count = outside_count = 0
        max_batch_bytes = 0
        for part, table in enumerate(transaction_batches(paths['transactions_train'], config['csv_block_bytes'])):
            validate_transactions(table)
            raw_count += len(table)
            max_batch_bytes = max(max_batch_bytes, table.nbytes)
            assigned = calendar.assign(table['t_dat'])
            outside_count += int(np.count_nonzero(assigned == 0))
            table = table.append_column('week', pa.array(assigned, type=pa.uint8()))
            table = table.filter(pa.array(assigned != 0))
            for key, values in keys.items():
                if len(table) and not pc.all(pc.is_in(table[key], value_set=values)).as_py():
                    raise ValueError('Retained transactions have missing metadata')
            for week in np.unique(table['week'].to_numpy()):
                week = int(week)
                rows = table.filter(pc.equal(table['week'], week))
                counts[week] += len(rows)
                if week == 12:
                    write_part(rows, staging / 'heldout/W12', part, config)
                    continue
                write_part(rows, staging / f'development/week={week:02d}', part, config)
                for customer in pc.unique(rows['customer_id']).to_pylist():
                    if customer not in membership:
                        membership[customer] = sampled(customer, config['sample_fraction'], config['sample_seed'])
                mask = pa.array([membership[c] for c in rows['customer_id'].to_pylist()])
                selected = rows.filter(mask)
                subset_counts[week] += len(selected)
                if len(selected):
                    write_part(selected, staging / f'subset/week={week:02d}', part, config)
        empty = pa.Table.from_batches([], schema=STORED_SCHEMA)
        for week in range(1, 12):
            for name, number in [('development', counts[week]), ('subset', subset_counts[week])]:
                if number == 0:
                    write_part(empty, staging / f'{name}/week={week:02d}', 0, config)
        if not counts[12]:
            raise ValueError('Final-date partition unexpectedly empty')
        if raw_count != outside_count + sum(counts.values()):
            raise AssertionError('Ingestion accounting mismatch')
        audit = {'raw_rows': raw_count, 'outside_84_days': outside_count,
                 'retained_84_days': sum(counts.values()), 'weekly_rows': counts,
                 'duplicates_removed': 0}
        (staging / 'heldout/ingestion_audit.json').write_text(json.dumps(audit, indent=2))
        fingerprints = {name: {'bytes': path.stat().st_size, 'sha256': sha256_file(path)}
                        for name, path in paths.items()}
        if any((p.stat().st_size, p.stat().st_mtime_ns) != signatures[name] for name, p in paths.items()):
            raise ValueError('Raw input changed during preparation')
        development_rows = sum(counts[w] for w in range(1, 12))
        selected_rows = sum(subset_counts.values())
        selected_customers = sum(membership.values())
        manifest = {'format_version': 1, 'config': config, 'last_date': str(calendar.last_date),
                    'weeks': calendar.as_dict(), 'source_headers': headers, 'sources': fingerprints,
                    'metadata': reports, 'development': {
                        'shape': [development_rows, len(STORED_SCHEMA)],
                        'weekly_rows': {f'W{w}': counts[w] for w in range(1, 12)},
                        'observed_customers': len(membership),
                        'subset_shape': [selected_rows, len(STORED_SCHEMA)],
                        'subset_weekly_rows': {f'W{w}': subset_counts[w] for w in range(1, 12)},
                        'selected_customers': selected_customers,
                        'selected_customer_fraction': selected_customers / len(membership) if membership else None,
                        'selected_transaction_fraction': selected_rows / development_rows if development_rows else None,
                        'duplicates_removed': 0},
                    'max_transaction_batch_arrow_bytes': max_batch_bytes,
                    'elapsed_seconds': time.perf_counter() - started}
        (staging / 'manifest.json').write_text(json.dumps(manifest, indent=2, allow_nan=False))
        (staging / '_SUCCESS').write_text('R1 preparation complete\n')
        staging.rename(output)
        return manifest
    except BaseException:
        shutil.rmtree(staging)
        raise
