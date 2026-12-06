"""R1 storage types, deterministic sampling and W1–W11-only development reads."""

from dataclasses import dataclass
from datetime import date, timedelta
from decimal import Decimal
import hashlib
import json
from pathlib import Path
from typing import Iterable, Iterator

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.compute as pc
import pyarrow.parquet as pq

TX_SCHEMA = pa.schema([
    ('t_dat', pa.date32()), ('customer_id', pa.string()),
    ('article_id', pa.string()), ('price', pa.float64()),
    ('sales_channel_id', pa.uint8()),
])
STORED_SCHEMA = TX_SCHEMA.append(pa.field('week', pa.uint8()))


@dataclass(frozen=True)
class Calendar:
    """The final 84 calendar days, including the last transaction date."""

    last_date: date

    @property
    def start(self) -> date:
        return self.last_date - timedelta(days=83)

    def bounds(self, week: int) -> tuple[date, date]:
        if isinstance(week, bool) or not isinstance(week, int) or not 1 <= week <= 12:
            raise ValueError('Week must be an integer from 1 through 12')
        start = self.start + timedelta(days=7 * (week - 1))
        return start, start + timedelta(days=7)

    def assign(self, dates: pa.Array | pa.ChunkedArray) -> np.ndarray:
        """Return 1..12 inside the window and 0 outside, without sorting rows."""
        if dates.null_count:
            raise ValueError('Missing transaction date')
        days = pc.cast(dates, pa.int32()).to_numpy(zero_copy_only=False)
        offset = days - (self.start - date(1970, 1, 1)).days
        return np.where((offset >= 0) & (offset < 84), offset // 7 + 1, 0).astype('uint8')

    def as_dict(self) -> dict:
        return {f'W{w}': {'start_inclusive': str(self.bounds(w)[0]),
                          'end_exclusive': str(self.bounds(w)[1])} for w in range(1, 13)}


def sampled(customer_id: str, fraction: str = '0.10', seed: str = 'hm-r1-v1') -> bool:
    """Stable Bernoulli membership; never use Python's randomized string hash."""
    fraction_decimal = Decimal(fraction)
    if not fraction_decimal.is_finite() or not 0 <= fraction_decimal <= 1:
        raise ValueError('sample_fraction must be finite and in [0, 1]')
    threshold = int(fraction_decimal * (1 << 64))
    value = int.from_bytes(hashlib.sha256(f'{seed}:{customer_id}'.encode('utf-8')).digest()[:8], 'big')
    return value < threshold


def validate_transactions(table: pa.Table) -> None:
    """Validate ingestion values without reporting any held-out values/statistics."""
    if table.column_names != TX_SCHEMA.names or table.schema != TX_SCHEMA:
        raise ValueError('Unexpected transaction schema')
    if any(column.null_count for column in table.columns):
        raise ValueError('Missing required transaction value')
    for name, pattern in [('article_id', r'^[0-9]{10}$'), ('customer_id', r'^[0-9a-f]{64}$')]:
        if not pc.all(pc.match_substring_regex(table[name], pattern)).as_py() and len(table):
            raise ValueError(f'Invalid {name} format')
    prices = table['price']
    if len(table) and not pc.all(pc.and_(pc.is_finite(prices), pc.greater_equal(prices, 0))).as_py():
        raise ValueError('Price must be finite and nonnegative')
    if len(table) and not pc.all(pc.is_in(table['sales_channel_id'], value_set=pa.array([1, 2], type=pa.uint8()))).as_py():
        raise ValueError('Unknown sales channel')


def read_manifest(root: Path) -> dict:
    root = Path(root)
    if not (root / '_SUCCESS').is_file():
        raise ValueError('Preparation is incomplete: missing _SUCCESS')
    manifest = json.loads((root / 'manifest.json').read_text())
    if manifest.get('format_version') != 1:
        raise ValueError('Unsupported prepared data version')
    calendar = Calendar(date.fromisoformat(manifest['last_date']))
    if manifest['weeks'] != calendar.as_dict():
        raise ValueError('Manifest calendar is inconsistent')
    return manifest


def development_files(root: Path, *, subset: bool = False,
                      weeks: Iterable[int] | None = None) -> list[tuple[int, Path]]:
    """Enumerate explicit permitted partitions; never traverse the heldout tree."""
    root = Path(root)
    read_manifest(root)
    selected = list(range(1, 12)) if weeks is None else list(weeks)
    if any(isinstance(w, bool) or not isinstance(w, int) or not 1 <= w <= 11 for w in selected):
        raise ValueError('Development access is restricted to W1–W11')
    if len(set(selected)) != len(selected):
        raise ValueError('Duplicate requested weeks')
    base = root / ('subset' if subset else 'development')
    if base.is_symlink():
        raise ValueError('Symlinked development directory')
    files = []
    for week in sorted(selected):
        folder = base / f'week={week:02d}'
        if folder.is_symlink() or not folder.is_dir():
            raise ValueError('Missing or symlinked development partition')
        parts = sorted(folder.glob('part-*.parquet'))
        if not parts:
            raise ValueError('Missing development partition files')
        for path in parts:
            if path.is_symlink() or not path.resolve().is_relative_to(base.resolve()):
                raise ValueError('Unsafe development file path')
            files.append((week, path))
    return files


def iter_development(root: Path, *, subset: bool = False,
                     weeks: Iterable[int] | None = None) -> Iterator[pa.Table]:
    """Read one bounded Parquet part at a time and reject mispartitioned data."""
    manifest = read_manifest(Path(root))
    calendar = Calendar(date.fromisoformat(manifest['last_date']))
    files = development_files(root, subset=subset, weeks=weeks)
    observed = {week: 0 for week, _ in files}
    expected = manifest['development']['subset_weekly_rows' if subset else 'weekly_rows']
    for week, path in files:
        table = pq.ParquetFile(path).read()  # No implicit Hive partition inference.
        if table.schema != STORED_SCHEMA:
            raise ValueError('Invalid stored development schema')
        validate_transactions(table.select(TX_SCHEMA.names))
        if len(table):
            assigned = calendar.assign(table['t_dat'])
            if not np.all(assigned == week) or not pc.all(pc.equal(table['week'], week)).as_py():
                raise ValueError('Development partition violates its date/week boundary')
        observed[week] += len(table)
        yield table
    if any(observed[week] != expected[f'W{week}'] for week in observed):
        raise ValueError('Development row count differs from preparation manifest')


def load_development(root: Path = Path('data/processed/r1'), *, subset: bool = False,
                     weeks: Iterable[int] | None = None) -> pd.DataFrame:
    """Materialize permitted data; use iter_development for larger-than-RAM work."""
    tables = list(iter_development(Path(root), subset=subset, weeks=weeks))
    table = pa.concat_tables(tables) if tables else pa.Table.from_batches([], schema=STORED_SCHEMA)
    return table.to_pandas(types_mapper=pd.ArrowDtype)


def join_metadata(transactions: pd.DataFrame, metadata: pd.DataFrame, key: str) -> pd.DataFrame:
    """Explicit storage/analysis join, not a certification of point-in-time safety."""
    if key not in transactions or key not in metadata:
        raise ValueError('Missing metadata join key')
    if metadata[key].isna().any() or metadata[key].duplicated().any():
        raise ValueError('Metadata keys must be nonmissing and unique')
    if transactions[key].isna().any() or not transactions[key].isin(metadata[key]).all():
        raise ValueError('Transaction has missing metadata')
    return transactions.merge(metadata, on=key, how='left', validate='many_to_one', sort=False)
