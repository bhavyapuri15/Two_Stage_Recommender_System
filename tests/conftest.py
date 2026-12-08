"""Synthetic development sources: no actual dataset reads."""
from datetime import date

import pandas as pd
import pyarrow as pa
import pytest

from recsys.data import Calendar, STORED_SCHEMA, sampled


def user(n: int) -> str:
    return f'{n:064x}'


def item(n: int) -> str:
    return f'{n:010d}'


class SyntheticSource:
    calendar = Calendar(date(2020, 9, 22))

    def __init__(self, rows):
        self.frame = pa.Table.from_pylist([
            {'t_dat': self.calendar.bounds(w)[0], 'customer_id': user(u), 'article_id': item(a),
             'price': price, 'sales_channel_id': 1, 'week': w} for w, u, a, price in rows
        ], schema=STORED_SCHEMA).to_pandas(types_mapper=pd.ArrowDtype)
        self.calls = []

    def load(self, weeks, *, subset):
        self.calls.append(tuple(weeks))
        frame = self.frame[self.frame['week'].isin(weeks)]
        if subset:
            ids = {u for u in frame['customer_id'].unique() if sampled(u)}
            frame = frame[frame['customer_id'].isin(ids)]
        return frame.copy()


@pytest.fixture
def source_factory():
    return SyntheticSource
