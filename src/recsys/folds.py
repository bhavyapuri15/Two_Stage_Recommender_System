"""Point-in-time development inputs; outcome access is separate and W12 is sealed."""
from dataclasses import dataclass
from datetime import date
from pathlib import Path
from typing import Iterable, Protocol

import numpy as np
import pandas as pd
import pyarrow as pa

from recsys.data import Calendar, STORED_SCHEMA, TX_SCHEMA, load_development, read_manifest, validate_transactions


class FinalTestAccessError(PermissionError):
    """Actual W12 outcome access requires a future frozen final-run workflow."""


def _label_week(week: int) -> int:
    if isinstance(week, bool) or not isinstance(week, int) or not 2 <= week <= 12:
        raise ValueError('label_week must be an integer in W2-W12')
    if week == 12:
        raise FinalTestAccessError('W12 is sealed until the R7 frozen final evaluation')
    return week


@dataclass(frozen=True)
class Fold:
    label_week: int
    history_weeks: tuple[int, ...]
    ranker_label_weeks: tuple[int, int]
    final: bool = False


def get_fold(label_week: int) -> Fold:
    """Describe a development/final fold without reading data, including W12."""
    if isinstance(label_week, bool) or not isinstance(label_week, int) or label_week not in (9, 10, 11, 12):
        raise ValueError('Evaluation folds are W9, W10, W11 and definition-only W12')
    return Fold(label_week, tuple(range(1, label_week)), (label_week - 2, label_week - 1), label_week == 12)


class DevelopmentSource(Protocol):
    """Calendar must come from fixed ingestion metadata, not label observations."""
    calendar: Calendar

    def load(self, weeks: tuple[int, ...], *, subset: bool) -> pd.DataFrame: ...


class ParquetDevelopmentSource:
    def __init__(self, root: Path = Path('data/processed/r1')) -> None:
        self.root = Path(root)
        self.calendar = Calendar(date.fromisoformat(read_manifest(self.root)['last_date']))

    def load(self, weeks: tuple[int, ...], *, subset: bool) -> pd.DataFrame:
        return load_development(self.root, subset=subset, weeks=weeks)


def _read(source: DevelopmentSource, weeks: tuple[int, ...], subset: bool) -> pd.DataFrame:
    """Defence in depth: even a supplied source must respect requested dates/weeks."""
    if not isinstance(subset, bool):
        raise ValueError('subset must be boolean')
    frame = source.load(weeks, subset=subset)
    if frame.columns.tolist() != STORED_SCHEMA.names:
        raise ValueError('Invalid development columns')
    table = pa.Table.from_pandas(frame, schema=STORED_SCHEMA, preserve_index=False, safe=True)
    validate_transactions(table.select(TX_SCHEMA.names))
    assigned = source.calendar.assign(table['t_dat'])
    if table['week'].null_count or not np.array_equal(assigned, table['week'].to_numpy()):
        raise ValueError('Source date/week mismatch')
    if not np.isin(assigned, weeks).all():
        raise ValueError('Source exposed rows outside requested weeks')
    # Stable ordering independent of source chunk/row order; exact duplicates remain.
    return frame.sort_values(TX_SCHEMA.names, kind='stable').reset_index(drop=True)


@dataclass(frozen=True)
class IDMap:
    """Original IDs sorted lexically; index 0 is unknown, never a fitted ID."""
    ids: tuple[str, ...]

    def __post_init__(self) -> None:
        if any(not isinstance(v, str) or not v for v in self.ids) or tuple(sorted(set(self.ids))) != self.ids:
            raise ValueError('IDMap requires unique sorted nonempty original strings')

    @property
    def to_index(self) -> dict[str, int]:
        return {identifier: i for i, identifier in enumerate(self.ids, start=1)}

    def encode(self, ids: Iterable[str]) -> np.ndarray:
        if isinstance(ids, (str, bytes)):
            raise ValueError('Expected an iterable of original IDs, not one string')
        values = list(ids)
        if any(not isinstance(v, str) or not v for v in values):
            raise ValueError('IDs must be nonempty strings')
        mapping = self.to_index
        return np.fromiter((mapping.get(v, 0) for v in values), dtype=np.int64, count=len(values))


@dataclass(frozen=True)
class PredictionInputs:
    label_week: int
    cutoff: date
    subset: bool
    calendar: Calendar
    history: pd.DataFrame
    customer_map: IDMap
    article_map: IDMap
    article_popularity: pd.DataFrame
    customer_statistics: pd.DataFrame
    metadata_policy: str = 'Historical original IDs only; undated static attributes excluded'

    @property
    def eligible_articles(self) -> tuple[str, ...]:
        return self.article_map.ids

    @property
    def historical_customers(self) -> tuple[str, ...]:
        return self.customer_map.ids

    def encode_customers(self, ids: Iterable[str]) -> np.ndarray:
        """Encode explicit scoring requests; 0 signals R3's required fallback."""
        return self.customer_map.encode(ids)


def build_dataset(label_week: int, *, root: Path = Path('data/processed/r1'),
                  subset: bool = True, source: DevelopmentSource | None = None) -> PredictionInputs:
    """Build only prediction inputs from W1..W(label_week-1); never read labels.

    History is (N,6). Maps fit sorted distinct pre-cutoff IDs with unknown index 0.
    Popularity counts records (duplicates retained). Recency is in calendar days.
    Static metadata is excluded because no historical availability is established.
    """
    _label_week(label_week)  # Guard before source creation or file access.
    source = source if source is not None else ParquetDevelopmentSource(root)
    history = _read(source, tuple(range(1, label_week)), subset)
    return _prediction_inputs(label_week, history, source.calendar, subset)


def _prediction_inputs(label_week: int, history: pd.DataFrame, calendar: Calendar,
                       subset: bool) -> PredictionInputs:
    """Derive inputs from validated history; authorized R7 also uses this helper."""
    if not history['week'].lt(label_week).all():
        raise ValueError('Prediction history reaches its target week')
    cutoff = calendar.bounds(label_week)[0]
    customers = IDMap(tuple(sorted(history['customer_id'].unique())))
    articles = IDMap(tuple(sorted(history['article_id'].unique())))
    popularity = (history.groupby('article_id', observed=True).size().rename('transactions')
                  .reindex(list(articles.ids), fill_value=0).rename_axis('article_id').reset_index())
    statistics = (history.groupby('customer_id', observed=True).agg(
        transactions=('article_id', 'size'), last_purchase=('t_dat', 'max'))
        .reindex(list(customers.ids)).rename_axis('customer_id').reset_index())
    statistics['days_since_last_purchase'] = (
        pd.Timestamp(cutoff) - pd.to_datetime(statistics['last_purchase'])).dt.days.astype('int64')
    return PredictionInputs(label_week, cutoff, subset, calendar, history, customers,
                            articles, popularity, statistics)


@dataclass(frozen=True)
class GroundTruth:
    label_week: int
    cutoff: date
    subset: bool
    calendar: Calendar
    purchases: pd.DataFrame
    articles_by_customer: dict[str, frozenset[str]]

    @property
    def customers(self) -> tuple[str, ...]:
        return tuple(self.articles_by_customer)


def load_ground_truth(label_week: int, *, root: Path = Path('data/processed/r1'),
                      subset: bool = True, source: DevelopmentSource | None = None) -> GroundTruth:
    """Evaluation-only outcomes; retain ineligible articles and unknown customers."""
    _label_week(label_week)
    source = source if source is not None else ParquetDevelopmentSource(root)
    labels = _read(source, (label_week,), subset)
    truth = {str(user): frozenset(items) for user, items in
             labels.groupby('customer_id', observed=True, sort=True)['article_id']}
    return GroundTruth(label_week, source.calendar.bounds(label_week)[0], subset, source.calendar, labels, truth)


def evaluation_population(inputs: PredictionInputs, labels: GroundTruth) -> pd.DataFrame:
    """Evaluation-side segments; never feed label purchases back into fitting."""
    if (inputs.label_week, inputs.cutoff, inputs.subset, inputs.calendar) != (
            labels.label_week, labels.cutoff, labels.subset, labels.calendar):
        raise ValueError('Prediction and label fold/population metadata differ')
    customers = list(labels.customers)
    encoded = inputs.encode_customers(customers)
    return pd.DataFrame({'customer_id': customers, 'customer_index': encoded,
                         'cold_start': encoded == 0, 'requires_popularity_fallback': encoded == 0})


def ranker_training_inputs(evaluation_week: int, **kwargs) -> tuple[PredictionInputs, PredictionInputs]:
    """Construct each historical example's own inputs; no candidate/model reuse."""
    _label_week(evaluation_week)
    fold = get_fold(evaluation_week)
    return tuple(build_dataset(week, **kwargs) for week in fold.ranker_label_weeks)
