"""Synthetic setup checks only: never open the actual H&M dataset."""

from io import BytesIO
import os
from pathlib import Path
import subprocess
import sys

import numpy as np
import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest
from scipy import sparse

from recsys.setup_check import check_csv_header

ROOT = Path(__file__).resolve().parents[1]


def test_kaggle_cli_starts_without_credentials(tmp_path: Path) -> None:
    # The CLI creates its config directory even for --version. Isolate this test
    # from real credentials and avoid writing outside the test directory.
    env = {key: value for key, value in os.environ.items() if not key.startswith("KAGGLE_")}
    env["KAGGLE_CONFIG_DIR"] = str(tmp_path)
    result = subprocess.run([str(Path(sys.executable).parent / "kaggle"), "--version"],
                            env=env, capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
    assert "Kaggle CLI" in result.stdout


def test_scientific_stack_and_fixed_width_id_roundtrip() -> None:
    # A deterministic (2, 3) matrix times a (3,) vector must produce (2,).
    matrix = np.arange(6, dtype=np.float64).reshape(2, 3)
    vector = np.ones(3)
    np.testing.assert_array_equal(sparse.csr_matrix(matrix) @ vector, [3.0, 12.0])
    frame = pd.DataFrame({"article_id": pd.Series(["0100000001", "0000000002"], dtype="string")})
    buffer = BytesIO()
    pq.write_table(pa.Table.from_pandas(frame, preserve_index=False), buffer)
    buffer.seek(0)
    restored = pq.read_table(buffer).to_pandas()
    assert restored.shape == (2, 1)
    assert restored["article_id"].tolist() == ["0100000001", "0000000002"]


def test_header_check_does_not_decode_body(tmp_path: Path) -> None:
    path = tmp_path / "transactions_train.csv"
    path.write_bytes(b"t_dat,article_id\n\xff\xfeDO NOT READ OUTCOMES\n")
    assert "header OK" in check_csv_header(path, ["t_dat", "article_id"])


@pytest.mark.parametrize("header", [b"", b"other\n", b"article_id,article_id\n"])
def test_reject_invalid_header(tmp_path: Path, header: bytes) -> None:
    path = tmp_path / "articles.csv"
    path.write_bytes(header)
    with pytest.raises(ValueError):
        check_csv_header(path, ["article_id"])


def test_missing_file_is_not_success(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        check_csv_header(tmp_path / "absent.csv", ["article_id"])


def test_data_credentials_and_outputs_are_ignored() -> None:
    paths = ["data/raw/articles.csv", "data/raw/unexpected.bin",
             "data/processed/train.parquet", ".venv/bin/python", ".env",
             ".env.local", "kaggle.json", ".kaggle/access_token", "access_token",
             "checkpoints/model.pt", "artifacts/index.faiss", "outputs/result.json"]
    result = subprocess.run(["git", "check-ignore", "--stdin"], cwd=ROOT,
                            input="\n".join(paths) + "\n", text=True,
                            capture_output=True, check=False)
    assert result.returncode == 0, result.stderr
    assert set(result.stdout.splitlines()) == set(paths)
    markers = subprocess.run(["git", "check-ignore", "--no-index",
                              "data/raw/.gitkeep", "data/processed/.gitkeep"],
                             cwd=ROOT, capture_output=True, text=True, check=False)
    assert markers.returncode == 1, markers.stdout + markers.stderr
