"""Header-only checks; never load transaction outcomes during R0."""

import csv
from pathlib import Path


def check_csv_header(path: Path, required_columns: list[str]) -> str:
    """Validate one physical header line, returning a human-readable status.

    This intentionally does not certify row counts, completeness or data types.
    Reading bytes before decoding prevents malformed body text from being decoded
    as a side effect of text-buffer prefetching.
    """
    with path.open("rb") as stream:
        first_line = stream.readline()
    columns = next(csv.reader([first_line.decode("utf-8-sig")], strict=True))
    if not columns or len(columns) != len(set(columns)):
        raise ValueError(f"{path.name}: empty or duplicate column names")
    missing = sorted(set(required_columns) - set(columns))
    if missing:
        raise ValueError(f"{path.name}: missing required columns: {', '.join(missing)}")
    return f"{path.name}: header OK (purchase rows not inspected)"
