# Project log

Only observed runs belong here. R0 contains no recommendation experiments or
performance metrics. `python scripts/check_setup.py --log` automatically records
its command, configuration, actual verification output, exit status and decision.
Future milestones must extend automatic logging to their experiment entry points.

## R0 setup decisions — 2026-12-05 (Asia/Kolkata)

- Inspected the clean existing checkout at initial commit `48cbb2f`.
- Observed macOS 15.5 on arm64, default Python 3.14.0, and an available Homebrew
  Python 3.12.15. Created `.venv` with `/opt/homebrew/bin/python3.12 -m venv .venv`.
- Created `.gitignore` before the environment or data. Preserved all permanent
  project instructions in `AGENTS.md` and wrote `docs/design/R0-setup.md` before
  implementation.
- The first dependency installation failed because sandbox DNS could not resolve
  PyPI. Retried with approved network access; verification entries below record
  the resulting installed environment.
- Credential-presence checks found neither a Kaggle token/key in the environment
  nor `kaggle.json` / `access_token` in standard or configured directories. No
  credential values were read or logged. Dataset download requires user sign-in
  and competition rule acceptance; no purchase outcomes have been inspected.
- `.venv/bin/kaggle --version` initially failed with `ModuleNotFoundError: six`.
  Installed `six==1.17.0` explicitly and added a CLI startup regression check.
  A subsequent sandbox invocation could not create `~/.kaggle`; reran CLI help
  with a temporary `KAGGLE_CONFIG_DIR` so the check did not touch user credentials.
  Verified CLI 2.2.5 supports `auth login` and single-file `download --unzip`.

## R0 verification — 2026-12-05T03:01:43+05:30

Command: `python scripts/check_setup.py --allow-missing-data --log`

Configuration (`configs/setup.toml`):

```toml
# R0 checks headers only. No purchase rows or W12 outcomes are inspected.
raw_dir = "data/raw"

[files]
"articles.csv" = ["article_id", "product_code", "prod_name"]
"customers.csv" = ["customer_id"]
"transactions_train.csv" = ["t_dat", "customer_id", "article_id", "price", "sales_channel_id"]
```

Measured output:

```text
Python 3.12.15 / Darwin arm64
numpy==2.5.5
pandas==3.1.2
pyarrow==26.0.1
scipy==1.18.1
pytest==9.2.0
kaggle==2.2.5
six==1.17.0
$ python -m pip --no-cache-dir check
No broken requirements found.
exit status: 0
$ python -m pytest -q
........                                                                 [100%]
8 passed in 0.73s
exit status: 0
PENDING: articles.csv is absent
PENDING: customers.csv is absent
PENDING: transactions_train.csv is absent
Environment verified; dataset preparation remains BLOCKED/PENDING.
Overall exit status: 0
```

Decision: Environment verified; dataset preparation remains BLOCKED/PENDING.

## R0 verification — 2026-12-05T03:02:01+05:30

Command: `python scripts/check_setup.py --log`

Configuration (`configs/setup.toml`):

```toml
# R0 checks headers only. No purchase rows or W12 outcomes are inspected.
raw_dir = "data/raw"

[files]
"articles.csv" = ["article_id", "product_code", "prod_name"]
"customers.csv" = ["customer_id"]
"transactions_train.csv" = ["t_dat", "customer_id", "article_id", "price", "sales_channel_id"]
```

Measured output:

```text
Python 3.12.15 / Darwin arm64
numpy==2.5.5
pandas==3.1.2
pyarrow==26.0.1
scipy==1.18.1
pytest==9.2.0
kaggle==2.2.5
six==1.17.0
$ python -m pip --no-cache-dir check
No broken requirements found.
exit status: 0
$ python -m pytest -q
........                                                                 [100%]
8 passed in 0.81s
exit status: 0
PENDING: articles.csv is absent
PENDING: customers.csv is absent
PENDING: transactions_train.csv is absent
FAIL: resolve reported issues; R0 is not fully verified.
Overall exit status: 1
```

Decision: FAIL: resolve reported issues; R0 is not fully verified.

## R0 verification — 2026-12-05T14:26:07+05:30

Command: `python scripts/check_setup.py --allow-missing-data --log`

Configuration (`configs/setup.toml`):

```toml
# R0 checks headers only. No purchase rows or W12 outcomes are inspected.
raw_dir = "data/raw"

[files]
"articles.csv" = ["article_id", "product_code", "prod_name"]
"customers.csv" = ["customer_id"]
"transactions_train.csv" = ["t_dat", "customer_id", "article_id", "price", "sales_channel_id"]
```

Measured output:

```text
Python 3.12.15 / Darwin arm64
numpy==2.5.5
pandas==3.1.2
pyarrow==26.0.1
scipy==1.18.1
pytest==9.2.0
kaggle==2.2.5
six==1.17.0
$ python -m pip --no-cache-dir check
No broken requirements found.
exit status: 0
$ python -m pytest -q
........                                                                 [100%]
8 passed in 0.90s
exit status: 0
articles.csv: header OK (purchase rows not inspected)
customers.csv: header OK (purchase rows not inspected)
PENDING: transactions_train.csv is absent
Environment verified; dataset preparation remains BLOCKED/PENDING.
Overall exit status: 0
```

Decision: Environment verified; dataset preparation remains BLOCKED/PENDING.

## R0 verification — 2026-12-05T14:26:13+05:30

Command: `python scripts/check_setup.py --log`

Configuration (`configs/setup.toml`):

```toml
# R0 checks headers only. No purchase rows or W12 outcomes are inspected.
raw_dir = "data/raw"

[files]
"articles.csv" = ["article_id", "product_code", "prod_name"]
"customers.csv" = ["customer_id"]
"transactions_train.csv" = ["t_dat", "customer_id", "article_id", "price", "sales_channel_id"]
```

Measured output:

```text
Python 3.12.15 / Darwin arm64
numpy==2.5.5
pandas==3.1.2
pyarrow==26.0.1
scipy==1.18.1
pytest==9.2.0
kaggle==2.2.5
six==1.17.0
$ python -m pip --no-cache-dir check
No broken requirements found.
exit status: 0
$ python -m pytest -q
........                                                                 [100%]
8 passed in 0.64s
exit status: 0
articles.csv: header OK (purchase rows not inspected)
customers.csv: header OK (purchase rows not inspected)
PENDING: transactions_train.csv is absent
FAIL: resolve reported issues; R0 is not fully verified.
Overall exit status: 1
```

Decision: FAIL: resolve reported issues; R0 is not fully verified.

## R0 acquisition follow-up — 2026-12-05 (Asia/Kolkata)

- User confirmed competition rule acceptance and local Kaggle sign-in.
- Ran `.venv/bin/kaggle competitions download h-and-m-personalized-fashion-recommendations -f FILE -p data/raw --unzip` separately for `articles.csv`, `customers.csv`, and `transactions_train.csv`.
- Initial sandbox request failed DNS resolution. With approved network access,
  articles and customers downloads both exited 0 and extracted successfully.
- Transaction download stalled at approximately 266 MiB of the CLI-reported
  584 MiB archive. Interrupted the stalled process; retained the partial archive
  and Kaggle resume marker. No transaction rows were inspected.
- Resume could not start: automatic permission approval review timed out twice,
  including the permitted retry. This was an approval timeout, not a safety finding.
- Standalone `python -m pip check` passed and `python -m pytest -q` reported
  8 passed in 1.21s. Automatically recorded checker runs above verify both
  downloaded headers; strict verification correctly exits 1 because the
  transaction CSV is absent. R0 dataset preparation remains pending.
- Resume using the same transaction download command without `--force`, then
  rerun `python scripts/check_setup.py --log`. Raw data remains Git-ignored.

## R0 verification — 2026-12-06T06:33:35+05:30

Command: `python scripts/check_setup.py --allow-missing-data --log`

Configuration (`configs/setup.toml`):

```toml
# R0 checks headers only. No purchase rows or W12 outcomes are inspected.
raw_dir = "data/raw"

[files]
"articles.csv" = ["article_id", "product_code", "prod_name"]
"customers.csv" = ["customer_id"]
"transactions_train.csv" = ["t_dat", "customer_id", "article_id", "price", "sales_channel_id"]
```

Measured output:

```text
Python 3.12.15 / Darwin arm64
numpy==2.5.5
pandas==3.1.2
pyarrow==26.0.1
scipy==1.18.1
pytest==9.2.0
kaggle==2.2.5
six==1.17.0
$ python -m pip --no-cache-dir check
No broken requirements found.
exit status: 0
$ python -m pytest -q
........                                                                 [100%]
8 passed in 2.52s
exit status: 0
articles.csv: header OK (purchase rows not inspected)
customers.csv: header OK (purchase rows not inspected)
transactions_train.csv: header OK (purchase rows not inspected)
Environment and CSV headers verified; row integrity is deferred to R1.
Overall exit status: 0
```

Decision: Environment and CSV headers verified; row integrity is deferred to R1.

## R0 verification — 2026-12-06T07:49:13+05:30

Command: `python scripts/check_setup.py --log`

Configuration (`configs/setup.toml`):

```toml
# R0 checks headers only. No purchase rows or W12 outcomes are inspected.
raw_dir = "data/raw"

[files]
"articles.csv" = ["article_id", "product_code", "prod_name"]
"customers.csv" = ["customer_id"]
"transactions_train.csv" = ["t_dat", "customer_id", "article_id", "price", "sales_channel_id"]
```

Measured output:

```text
Python 3.12.15 / Darwin arm64
numpy==2.5.5
pandas==3.1.2
pyarrow==26.0.1
scipy==1.18.1
pytest==9.2.0
kaggle==2.2.5
six==1.17.0
$ python -m pip --no-cache-dir check
No broken requirements found.
exit status: 0
$ python -m pytest -q
........                                                                 [100%]
8 passed in 8.48s
exit status: 0
articles.csv: header OK (purchase rows not inspected)
customers.csv: header OK (purchase rows not inspected)
transactions_train.csv: header OK (purchase rows not inspected)
Environment and CSV headers verified; row integrity is deferred to R1.
Overall exit status: 0
```

Decision: Environment and CSV headers verified; row integrity is deferred to R1.

## R0 acquisition completed — 2026-12-06T07:49:23+05:30

Command: `.venv/bin/kaggle competitions download h-and-m-personalized-fashion-recommendations -f transactions_train.csv -p data/raw --unzip`

- After explicit user approval to retry, the CLI resumed the retained partial
  download, completed the archive transfer and extracted the CSV; process exit
  status was 0. The CLI removed the completed archive and resume marker.
- Standalone `python -m pip check` reported no broken requirements;
  `python -m pytest -q` reported 8 passed in 4.32s. Both setup-checker modes
  exited 0; their exact configurations and outputs are recorded above.
- `git check-ignore` confirmed that all three CSVs remain ignored.
- Decision: R0 environment and CSV availability/header verification are complete.
  No purchase rows, W12 outcomes or dataset distributions were inspected.
  Row integrity and safe temporal preparation remain deferred to R1.

## R1 preparation failed — 2026-12-06T15:39:45+05:30

Command: `python scripts/prepare_data.py --config configs/data.toml`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "raw_dir": "data/raw",
    "output_dir": "data/processed/r1",
    "csv_block_bytes": 8388608,
    "parquet_row_group_size": 65536,
    "compression": "zstd",
    "sample_fraction": "0.10",
    "sample_seed": "hm-r1-v1",
    "eda": {
      "output_dir": "outputs/r1",
      "figure_dir": "docs/figures/r1",
      "top_k": 100,
      "benchmark_repeats": 3
    }
  },
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "error_type": "ValueError"
}
```

Decision: Preparation failed; do not use incomplete output.

## R1 preparation — 2026-12-06T15:43:28+05:30

Command: `python scripts/prepare_data.py --config configs/data.toml`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "raw_dir": "data/raw",
    "output_dir": "data/processed/r1",
    "csv_block_bytes": 8388608,
    "parquet_row_group_size": 65536,
    "compression": "zstd",
    "sample_fraction": "0.10",
    "sample_seed": "hm-r1-v1",
    "eda": {
      "output_dir": "outputs/r1",
      "figure_dir": "docs/figures/r1",
      "top_k": 100,
      "benchmark_repeats": 3
    }
  },
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "last_date": "2020-09-22",
  "weeks": {
    "W1": {
      "start_inclusive": "2020-07-01",
      "end_exclusive": "2020-07-08"
    },
    "W2": {
      "start_inclusive": "2020-07-08",
      "end_exclusive": "2020-07-15"
    },
    "W3": {
      "start_inclusive": "2020-07-15",
      "end_exclusive": "2020-07-22"
    },
    "W4": {
      "start_inclusive": "2020-07-22",
      "end_exclusive": "2020-07-29"
    },
    "W5": {
      "start_inclusive": "2020-07-29",
      "end_exclusive": "2020-08-05"
    },
    "W6": {
      "start_inclusive": "2020-08-05",
      "end_exclusive": "2020-08-12"
    },
    "W7": {
      "start_inclusive": "2020-08-12",
      "end_exclusive": "2020-08-19"
    },
    "W8": {
      "start_inclusive": "2020-08-19",
      "end_exclusive": "2020-08-26"
    },
    "W9": {
      "start_inclusive": "2020-08-26",
      "end_exclusive": "2020-09-02"
    },
    "W10": {
      "start_inclusive": "2020-09-02",
      "end_exclusive": "2020-09-09"
    },
    "W11": {
      "start_inclusive": "2020-09-09",
      "end_exclusive": "2020-09-16"
    },
    "W12": {
      "start_inclusive": "2020-09-16",
      "end_exclusive": "2020-09-23"
    }
  },
  "sources": {
    "articles": {
      "bytes": 36127865,
      "sha256": "25f21882053517f7684ea43f524225a9481a7bb9aab9cf0abfc7fe8c4576a72b"
    },
    "customers": {
      "bytes": 207135859,
      "sha256": "abf3450c37ee1c16124e0d3379371153f5371148742efdcfe44c97c0445df6b2"
    },
    "transactions_train": {
      "bytes": 3488002253,
      "sha256": "fff5e3b35c1b26016aa0bf2231be9525bc766eed32c94f1653420b465aef84fa"
    }
  },
  "metadata": {
    "articles": {
      "shape": [
        105542,
        25
      ],
      "rows_before": 105542,
      "rows_after": 105542,
      "bytes_before": 54422843,
      "bytes_after": 22740878,
      "dtypes": {
        "article_id": "string",
        "product_code": "uint32[pyarrow]",
        "prod_name": "category",
        "product_type_no": "int16[pyarrow]",
        "product_type_name": "category",
        "product_group_name": "category",
        "graphical_appearance_no": "int32[pyarrow]",
        "graphical_appearance_name": "category",
        "colour_group_code": "int8[pyarrow]",
        "colour_group_name": "category",
        "perceived_colour_value_id": "int8[pyarrow]",
        "perceived_colour_value_name": "category",
        "perceived_colour_master_id": "int8[pyarrow]",
        "perceived_colour_master_name": "category",
        "department_no": "uint16[pyarrow]",
        "department_name": "category",
        "index_code": "category",
        "index_name": "category",
        "index_group_no": "uint8[pyarrow]",
        "index_group_name": "category",
        "section_no": "uint8[pyarrow]",
        "section_name": "category",
        "garment_group_no": "uint16[pyarrow]",
        "garment_group_name": "category",
        "detail_desc": "string"
      },
      "missing": {
        "article_id": 0,
        "product_code": 0,
        "prod_name": 0,
        "product_type_no": 0,
        "product_type_name": 0,
        "product_group_name": 0,
        "graphical_appearance_no": 0,
        "graphical_appearance_name": 0,
        "colour_group_code": 0,
        "colour_group_name": 0,
        "perceived_colour_value_id": 0,
        "perceived_colour_value_name": 0,
        "perceived_colour_master_id": 0,
        "perceived_colour_master_name": 0,
        "department_no": 0,
        "department_name": 0,
        "index_code": 0,
        "index_name": 0,
        "index_group_no": 0,
        "index_group_name": 0,
        "section_no": 0,
        "section_name": 0,
        "garment_group_no": 0,
        "garment_group_name": 0,
        "detail_desc": 416
      }
    },
    "customers": {
      "shape": [
        1371980,
        7
      ],
      "rows_before": 1371980,
      "rows_after": 1371980,
      "bytes_before": 275220566,
      "bytes_after": 204939753,
      "dtypes": {
        "customer_id": "string",
        "FN": "uint8[pyarrow]",
        "Active": "uint8[pyarrow]",
        "club_member_status": "category",
        "fashion_news_frequency": "category",
        "age": "uint8[pyarrow]",
        "postal_code": "string"
      },
      "missing": {
        "customer_id": 0,
        "FN": 895050,
        "Active": 907576,
        "club_member_status": 6062,
        "fashion_news_frequency": 16009,
        "age": 15861,
        "postal_code": 0
      }
    }
  },
  "development": {
    "shape": [
      3146652,
      6
    ],
    "weekly_rows": {
      "W1": 337419,
      "W2": 286672,
      "W3": 289528,
      "W4": 299469,
      "W5": 319469,
      "W6": 289161,
      "W7": 265211,
      "W8": 256644,
      "W9": 283181,
      "W10": 264657,
      "W11": 255241
    },
    "observed_customers": 467943,
    "subset_shape": [
      313441,
      6
    ],
    "subset_weekly_rows": {
      "W1": 32769,
      "W2": 29344,
      "W3": 27832,
      "W4": 29865,
      "W5": 32300,
      "W6": 28875,
      "W7": 27406,
      "W8": 25299,
      "W9": 28124,
      "W10": 26682,
      "W11": 24945
    },
    "selected_customers": 46580,
    "selected_customer_fraction": 0.09954203823970013,
    "selected_transaction_fraction": 0.09961095157646921,
    "duplicates_removed": 0
  },
  "max_transaction_batch_arrow_bytes": 7313955,
  "elapsed_seconds": 23.205784125020728
}
```

Decision: Prepared typed development/subset storage; W12 isolated. No R2 work performed.

## R1 development EDA — 2026-12-06T15:45:11+05:30

Command: `python scripts/run_eda.py --config configs/data.toml`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "raw_dir": "data/raw",
    "output_dir": "data/processed/r1",
    "csv_block_bytes": 8388608,
    "parquet_row_group_size": 65536,
    "compression": "zstd",
    "sample_fraction": "0.10",
    "sample_seed": "hm-r1-v1",
    "eda": {
      "output_dir": "outputs/r1",
      "figure_dir": "docs/figures/r1",
      "top_k": 100,
      "benchmark_repeats": 3
    }
  },
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "timestamp": "2026-12-06T15:45:11+05:30",
  "population": "Full W1\u2013W11; no W12 access",
  "top_k": 100,
  "overview": {
    "shape": [
      3146652,
      6
    ],
    "first_date": "2020-07-01",
    "last_date": "2020-09-15",
    "dtypes": {
      "t_dat": "date32[day][pyarrow]",
      "customer_id": "string[pyarrow]",
      "article_id": "string[pyarrow]",
      "price": "double[pyarrow]",
      "sales_channel_id": "uint8[pyarrow]",
      "week": "uint8[pyarrow]"
    },
    "missing": {
      "t_dat": 0,
      "customer_id": 0,
      "article_id": 0,
      "price": 0,
      "sales_channel_id": 0,
      "week": 0
    },
    "dataframe_bytes": 302472081,
    "raw_csv_file_bytes": {
      "articles": 36127865,
      "customers": 207135859,
      "transactions_train": 3488002253
    }
  },
  "metadata": {
    "articles": {
      "shape": [
        105542,
        25
      ],
      "rows_before": 105542,
      "rows_after": 105542,
      "bytes_before": 54422843,
      "bytes_after": 22740878,
      "dtypes": {
        "article_id": "string",
        "product_code": "uint32[pyarrow]",
        "prod_name": "category",
        "product_type_no": "int16[pyarrow]",
        "product_type_name": "category",
        "product_group_name": "category",
        "graphical_appearance_no": "int32[pyarrow]",
        "graphical_appearance_name": "category",
        "colour_group_code": "int8[pyarrow]",
        "colour_group_name": "category",
        "perceived_colour_value_id": "int8[pyarrow]",
        "perceived_colour_value_name": "category",
        "perceived_colour_master_id": "int8[pyarrow]",
        "perceived_colour_master_name": "category",
        "department_no": "uint16[pyarrow]",
        "department_name": "category",
        "index_code": "category",
        "index_name": "category",
        "index_group_no": "uint8[pyarrow]",
        "index_group_name": "category",
        "section_no": "uint8[pyarrow]",
        "section_name": "category",
        "garment_group_no": "uint16[pyarrow]",
        "garment_group_name": "category",
        "detail_desc": "string"
      },
      "missing": {
        "article_id": 0,
        "product_code": 0,
        "prod_name": 0,
        "product_type_no": 0,
        "product_type_name": 0,
        "product_group_name": 0,
        "graphical_appearance_no": 0,
        "graphical_appearance_name": 0,
        "colour_group_code": 0,
        "colour_group_name": 0,
        "perceived_colour_value_id": 0,
        "perceived_colour_value_name": 0,
        "perceived_colour_master_id": 0,
        "perceived_colour_master_name": 0,
        "department_no": 0,
        "department_name": 0,
        "index_code": 0,
        "index_name": 0,
        "index_group_no": 0,
        "index_group_name": 0,
        "section_no": 0,
        "section_name": 0,
        "garment_group_no": 0,
        "garment_group_name": 0,
        "detail_desc": 416
      }
    },
    "customers": {
      "shape": [
        1371980,
        7
      ],
      "rows_before": 1371980,
      "rows_after": 1371980,
      "bytes_before": 275220566,
      "bytes_after": 204939753,
      "dtypes": {
        "customer_id": "string",
        "FN": "uint8[pyarrow]",
        "Active": "uint8[pyarrow]",
        "club_member_status": "category",
        "fashion_news_frequency": "category",
        "age": "uint8[pyarrow]",
        "postal_code": "string"
      },
      "missing": {
        "customer_id": 0,
        "FN": 895050,
        "Active": 907576,
        "club_member_status": 6062,
        "fashion_news_frequency": 16009,
        "age": 15861,
        "postal_code": 0
      }
    }
  },
  "sampling": {
    "shape": [
      3146652,
      6
    ],
    "weekly_rows": {
      "W1": 337419,
      "W2": 286672,
      "W3": 289528,
      "W4": 299469,
      "W5": 319469,
      "W6": 289161,
      "W7": 265211,
      "W8": 256644,
      "W9": 283181,
      "W10": 264657,
      "W11": 255241
    },
    "observed_customers": 467943,
    "subset_shape": [
      313441,
      6
    ],
    "subset_weekly_rows": {
      "W1": 32769,
      "W2": 29344,
      "W3": 27832,
      "W4": 29865,
      "W5": 32300,
      "W6": 28875,
      "W7": 27406,
      "W8": 25299,
      "W9": 28124,
      "W10": 26682,
      "W11": 24945
    },
    "selected_customers": 46580,
    "selected_customer_fraction": 0.09954203823970013,
    "selected_transaction_fraction": 0.09961095157646921,
    "duplicates_removed": 0
  },
  "preparation_max_batch_bytes": 7313955,
  "sparsity": {
    "observed_users": 467943,
    "observed_articles": 39828,
    "distinct_pairs": 2784442,
    "possible_pairs": 18637233804,
    "unobserved_pair_fraction": 0.9998505978929447,
    "definition": "1 - distinct development customer-article pairs / (observed development users * observed development articles)"
  },
  "repeats": [
    {
      "week": 9,
      "transactions": 283181,
      "repeat_transactions": 6253,
      "transaction_repeat_share": 0.02208128370194328,
      "distinct_pairs": 255172,
      "repeat_pairs": 5290,
      "distinct_pair_repeat_share": 0.020731114699104918
    },
    {
      "week": 10,
      "transactions": 264657,
      "repeat_transactions": 6847,
      "transaction_repeat_share": 0.02587122199677318,
      "distinct_pairs": 238074,
      "repeat_pairs": 5757,
      "distinct_pair_repeat_share": 0.024181556994883942
    },
    {
      "week": 11,
      "transactions": 255241,
      "repeat_transactions": 7338,
      "transaction_repeat_share": 0.028749299681477505,
      "distinct_pairs": 227910,
      "repeat_pairs": 6102,
      "distinct_pair_repeat_share": 0.026773726470975385
    }
  ],
  "popularity": {
    "top_1_percent": {
      "article_count": 399,
      "transactions": 570154,
      "transaction_share": 0.1811938530221963
    },
    "top_10_percent": {
      "article_count": 3983,
      "transactions": 2068188,
      "transaction_share": 0.6572661991221146
    },
    "article_purchase_frequency": {
      "minimum": 1,
      "median": 12.0,
      "p90": 217.0,
      "p99": 920.7300000000032,
      "maximum": 5197
    },
    "customer_purchase_frequency": {
      "minimum": 1,
      "median": 4.0,
      "p90": 15.0,
      "p99": 38.0,
      "maximum": 300
    }
  },
  "weekly": [
    {
      "week": 1,
      "transactions": 337419,
      "customers": 85648,
      "articles": 21503,
      "top_five_articles": [
        "0372860069",
        "0850244003",
        "0866383006",
        "0706016001",
        "0806388002"
      ],
      "previous_week_top_k_jaccard": null,
      "novelty": null
    },
    {
      "week": 2,
      "transactions": 286672,
      "customers": 75996,
      "articles": 20598,
      "top_five_articles": [
        "0806388001",
        "0730683021",
        "0610776002",
        "0805308002",
        "0866383006"
      ],
      "previous_week_top_k_jaccard": 0.3793103448275862,
      "novelty": {
        "new_customers": 60103,
        "new_customer_share": 0.7908705721353756,
        "new_customer_transaction_share": 0.7937677903666909,
        "new_articles": 3860,
        "new_article_share": 0.1873968346441402,
        "new_article_transaction_share": 0.038556259418429426
      }
    },
    {
      "week": 3,
      "transactions": 289528,
      "customers": 77277,
      "articles": 20553,
      "top_five_articles": [
        "0760084003",
        "0866731001",
        "0600886001",
        "0706016001",
        "0372860002"
      ],
      "previous_week_top_k_jaccard": 0.3698630136986301,
      "novelty": {
        "new_customers": 53075,
        "new_customer_share": 0.6868149643490301,
        "new_customer_transaction_share": 0.6949690530794949,
        "new_articles": 2587,
        "new_article_share": 0.12586970271979758,
        "new_article_transaction_share": 0.03340954933547014
      }
    },
    {
      "week": 4,
      "transactions": 299469,
      "customers": 80591,
      "articles": 21204,
      "top_five_articles": [
        "0827968001",
        "0706016003",
        "0706016001",
        "0760084003",
        "0717490064"
      ],
      "previous_week_top_k_jaccard": 0.35135135135135137,
      "novelty": {
        "new_customers": 48955,
        "new_customer_share": 0.6074499633954163,
        "new_customer_transaction_share": 0.6157198240886369,
        "new_articles": 2198,
        "new_article_share": 0.10365968685153745,
        "new_article_transaction_share": 0.02781590081110232
      }
    },
    {
      "week": 5,
      "transactions": 319469,
      "customers": 82802,
      "articles": 20646,
      "top_five_articles": [
        "0759871002",
        "0464297007",
        "0933838002",
        "0861558002",
        "0923134003"
      ],
      "previous_week_top_k_jaccard": 0.27388535031847133,
      "novelty": {
        "new_customers": 44521,
        "new_customer_share": 0.5376802492693413,
        "new_customer_transaction_share": 0.5404593246919106,
        "new_articles": 1632,
        "new_article_share": 0.07904678872420808,
        "new_article_transaction_share": 0.03192172010429807
      }
    },
    {
      "week": 6,
      "transactions": 289161,
      "customers": 74833,
      "articles": 19482,
      "top_five_articles": [
        "0806225002",
        "0351484039",
        "0559616013",
        "0823505001",
        "0599580072"
      ],
      "previous_week_top_k_jaccard": 0.30718954248366015,
      "novelty": {
        "new_customers": 35937,
        "new_customer_share": 0.48022931059826546,
        "new_customer_transaction_share": 0.49124536158057275,
        "new_articles": 1288,
        "new_article_share": 0.0661123087978647,
        "new_article_transaction_share": 0.02423563343604428
      }
    },
    {
      "week": 7,
      "transactions": 265211,
      "customers": 71094,
      "articles": 19446,
      "top_five_articles": [
        "0916468003",
        "0812668001",
        "0866731001",
        "0610776002",
        "0896152002"
      ],
      "previous_week_top_k_jaccard": 0.27388535031847133,
      "novelty": {
        "new_customers": 29965,
        "new_customer_share": 0.4214842321433595,
        "new_customer_transaction_share": 0.42436776755111966,
        "new_articles": 1295,
        "new_article_share": 0.0665946724262059,
        "new_article_transaction_share": 0.029244639174091574
      }
    },
    {
      "week": 8,
      "transactions": 256644,
      "customers": 72035,
      "articles": 19976,
      "top_five_articles": [
        "0916468003",
        "0896152003",
        "0896152002",
        "0751471001",
        "0706016001"
      ],
      "previous_week_top_k_jaccard": 0.2578616352201258,
      "novelty": {
        "new_customers": 28637,
        "new_customer_share": 0.397542861109183,
        "new_customer_transaction_share": 0.402951169713689,
        "new_articles": 1519,
        "new_article_share": 0.07604124949939928,
        "new_article_transaction_share": 0.04152834276273749
      }
    },
    {
      "week": 9,
      "transactions": 283181,
      "customers": 80253,
      "articles": 19614,
      "top_five_articles": [
        "0898694001",
        "0933706001",
        "0751471001",
        "0915526001",
        "0915529003"
      ],
      "previous_week_top_k_jaccard": 0.3698630136986301,
      "novelty": {
        "new_customers": 30646,
        "new_customer_share": 0.3818673445229462,
        "new_customer_transaction_share": 0.38382871732213675,
        "new_articles": 1314,
        "new_article_share": 0.0669929642092383,
        "new_article_transaction_share": 0.028331703045048926
      }
    },
    {
      "week": 10,
      "transactions": 264657,
      "customers": 75822,
      "articles": 19362,
      "top_five_articles": [
        "0915526001",
        "0751471043",
        "0751471001",
        "0706016001",
        "0919365008"
      ],
      "previous_week_top_k_jaccard": 0.43884892086330934,
      "novelty": {
        "new_customers": 26944,
        "new_customer_share": 0.35535860304397143,
        "new_customer_transaction_share": 0.35489709321876994,
        "new_articles": 1407,
        "new_article_share": 0.07266811279826464,
        "new_article_transaction_share": 0.05764820125672096
      }
    },
    {
      "week": 11,
      "transactions": 255241,
      "customers": 72019,
      "articles": 18611,
      "top_five_articles": [
        "0909370001",
        "0865799006",
        "0918522001",
        "0924243001",
        "0448509014"
      ],
      "previous_week_top_k_jaccard": 0.35135135135135137,
      "novelty": {
        "new_customers": 23512,
        "new_customer_share": 0.3264694039073022,
        "new_customer_transaction_share": 0.32811343005238186,
        "new_articles": 1225,
        "new_article_share": 0.06582128848530439,
        "new_article_transaction_share": 0.05605290686057491
      }
    }
  ],
  "benchmark": {
    "conditions": "Same full W1\u2013W11 rows, 6 columns, order and Arrow dtypes; warm-cache, one warmup each, alternating order; parsing included, equality checking and writing excluded",
    "rows": 3146652,
    "repeats": 3,
    "seconds": {
      "csv": [
        0.06197325000539422,
        0.29094137507490814,
        0.07056354102678597
      ],
      "parquet": [
        0.12938304198905826,
        0.10972862504422665,
        0.14116649993229657
      ]
    },
    "median_seconds": {
      "csv": 0.07056354102678597,
      "parquet": 0.12938304198905826
    },
    "csv_over_parquet_median_ratio": 0.5453847733210155,
    "csv_bytes": 352246213,
    "parquet_bytes": 45710054
  },
  "figures": [
    "weekly-shift.png",
    "popularity.png",
    "novelty-repeats.png"
  ],
  "elapsed_seconds": 62.45409787504468,
  "process_peak_rss_bytes": 1649065984
}
```

Decision: Descriptive R1 analysis complete; no models trained or R2 evaluation claimed.

## R1 notebook execution failed — 2026-12-06T15:45:44+05:30

Command: `python scripts/execute_notebook.py`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {},
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "error_type": "NoSuchKernel"
}
```

Decision: Notebook execution failed; successful execution not claimed.

## R1 notebook execution failed — 2026-12-06T15:46:20+05:30

Command: `python scripts/execute_notebook.py`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {},
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "error_type": "PermissionError"
}
```

Decision: Notebook execution failed; successful execution not claimed.

## R1 notebook execution — 2026-12-06T15:46:36+05:30

Command: `python scripts/execute_notebook.py`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {},
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "code_cells_executed": 7
}
```

Decision: All notebook cells executed using the project .venv; development EDA only.

## R0 verification — 2026-12-06T23:23:06+05:30

Command: `python scripts/check_setup.py --allow-missing-data --log`

Configuration (`configs/setup.toml`):

```toml
# R0 checks headers only. No purchase rows or W12 outcomes are inspected.
raw_dir = "data/raw"

[files]
"articles.csv" = ["article_id", "product_code", "prod_name"]
"customers.csv" = ["customer_id"]
"transactions_train.csv" = ["t_dat", "customer_id", "article_id", "price", "sales_channel_id"]
```

Measured output:

```text
Python 3.12.15 / Darwin arm64
numpy==2.5.5
pandas==3.1.2
pyarrow==26.0.1
scipy==1.18.1
pytest==9.2.0
kaggle==2.2.5
six==1.17.0
$ python -m pip --no-cache-dir check
No broken requirements found.
exit status: 0
$ python -m pytest -q
..............................................                           [100%]
46 passed in 4.02s
exit status: 0
articles.csv: header OK (purchase rows not inspected)
customers.csv: header OK (purchase rows not inspected)
transactions_train.csv: header OK (purchase rows not inspected)
Environment and CSV headers verified; row integrity is deferred to R1.
Overall exit status: 0
```

Decision: Environment and CSV headers verified; row integrity is deferred to R1.

## R0 verification — 2026-12-06T23:23:09+05:30

Command: `python scripts/check_setup.py --log`

Configuration (`configs/setup.toml`):

```toml
# R0 checks headers only. No purchase rows or W12 outcomes are inspected.
raw_dir = "data/raw"

[files]
"articles.csv" = ["article_id", "product_code", "prod_name"]
"customers.csv" = ["customer_id"]
"transactions_train.csv" = ["t_dat", "customer_id", "article_id", "price", "sales_channel_id"]
```

Measured output:

```text
Python 3.12.15 / Darwin arm64
numpy==2.5.5
pandas==3.1.2
pyarrow==26.0.1
scipy==1.18.1
pytest==9.2.0
kaggle==2.2.5
six==1.17.0
$ python -m pip --no-cache-dir check
No broken requirements found.
exit status: 0
$ python -m pytest -q
..............................................                           [100%]
46 passed in 2.60s
exit status: 0
articles.csv: header OK (purchase rows not inspected)
customers.csv: header OK (purchase rows not inspected)
transactions_train.csv: header OK (purchase rows not inspected)
Environment and CSV headers verified; row integrity is deferred to R1.
Overall exit status: 0
```

Decision: Environment and CSV headers verified; row integrity is deferred to R1.

## R1 implementation and verification notes — 2026-12-06T23:25:46+05:30

- Initial preparation failed before publishing output because real article codes
  include -1. Inspected metadata ranges and observed product_type_no=-1 paired
  with product_type_name=Unknown. Preserved the sentinel in signed storage and
  added a regression test; did not remove or weaken correctness tests.
- Notebook execution initially failed due to kernel-manager wiring (NoSuchKernel),
  then because sandboxed localhost socket binding was denied. Corrected manager
  wiring and ran with approved local execution permissions. The successful run
  above executed all 7 code cells. Validation found no notebook error outputs.
- Standalone final `python -m pip check` passed; `python -m pytest -q` reported
  46 passed in 6.99s. Both logged setup checker modes passed afterward. Their
  R0-specific header-check wording does not replace the separately logged R1 run.
- Visually inspected all three generated PNG figures: axes, titles, legends and
  scales are readable. Plot and notebook outputs contain only development EDA.
- Measured source metadata shapes: articles (105542, 25), customers (1371980, 7).
  Development (3146652, 6), subset (313441, 6). No transaction deduplication.
- CSV/Parquet benchmark compared identical rows, order and dtypes. CSV's measured
  warm-cache median was lower; the chosen Parquet layout used much less storage.
  These measurements do not establish a universal format speed ordering.
- R1 completed; R2 evaluation/leakage suite and models remain unimplemented.

## R1 notebook execution failed — 2026-12-07T14:12:51+05:30

Command: `python scripts/execute_notebook.py`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {},
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "error_type": "PermissionError"
}
```

Decision: Notebook execution failed; successful execution not claimed.

## R1 notebook execution failed — 2026-12-07T14:13:29+05:30

Command: `python scripts/execute_notebook.py`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {},
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "error_type": "CellExecutionError"
}
```

Decision: Notebook execution failed; successful execution not claimed.

## R1 educational notebook diagnostics — 2026-12-07T14:13:58+05:30

Command: `python scripts/execute_notebook.py`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "scatter_seed": 42,
    "scatter_max_articles": 5000,
    "iqr_multiplier": 1.5,
    "transaction_type_example_rows": 100000
  },
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "population": "W1\u2013W11 transactions; metadata restricted to development-observed entities",
  "shape": [
    3146652,
    6
  ],
  "validation_checks": {
    "transaction required fields nonmissing": true,
    "article IDs exactly ten digits": true,
    "customer IDs exactly 64 hex characters": true,
    "strict development date interval": true,
    "stored week matches date": true,
    "finite nonnegative prices": true,
    "known channel codes": true,
    "article foreign keys exist": true,
    "customer foreign keys exist": true
  },
  "duplicates": {
    "rows": 3146652,
    "exact_additional_records": 260871,
    "all_records_in_exact_duplicate_groups": 486267,
    "exact_additional_record_percent": 8.290430590990043,
    "additional_pair_occurrences": 362210,
    "records_removed": 0
  },
  "numeric_diagnostics": {
    "price": {
      "observed": 3146652,
      "min": 0.00013559322033898305,
      "q1": 0.01523728813559322,
      "median": 0.024389830508474576,
      "q3": 0.033881355932203386,
      "p99": 0.08472881355932205,
      "max": 0.5067796610169492,
      "iqr_lower": -0.01272881355932203,
      "iqr_upper": 0.061847457627118636,
      "flagged": 125726,
      "flagged_percent": 3.9955482843352237
    },
    "age_snapshot": {
      "observed": 465366,
      "min": 16.0,
      "q1": 24.0,
      "median": 30.0,
      "q3": 47.0,
      "p99": 69.0,
      "max": 99.0,
      "iqr_lower": -10.5,
      "iqr_upper": 81.5,
      "flagged": 170,
      "flagged_percent": 0.03653038683530812
    }
  },
  "category_distributions": {
    "Purchase channel": {
      "nonmissing_cardinality": 2,
      "largest_category": "2",
      "largest_share": 0.6429382721699126
    },
    "Product group": {
      "nonmissing_cardinality": 18,
      "largest_category": "Garment Upper body",
      "largest_share": 0.3699407452043788
    },
    "Colour group": {
      "nonmissing_cardinality": 50,
      "largest_category": "Black",
      "largest_share": 0.23754644973385558
    },
    "Membership snapshot": {
      "nonmissing_cardinality": 3,
      "largest_category": "ACTIVE",
      "largest_share": 0.9798565209865304
    },
    "News frequency snapshot": {
      "nonmissing_cardinality": 3,
      "largest_category": "NONE",
      "largest_share": 0.5712853915968398
    }
  },
  "missingness": {
    "transactions": {
      "t_dat": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "customer_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "article_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "price": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "sales_channel_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "week": {
        "missing_count": 0,
        "missing_percent": 0.0
      }
    },
    "articles": {
      "detail_desc": {
        "missing_count": 64,
        "missing_percent": 0.16069097117605705
      },
      "perceived_colour_master_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "garment_group_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "garment_group_no": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "section_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "section_no": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "index_group_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "index_group_no": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "index_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "index_code": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "department_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "department_no": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "article_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "product_code": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "perceived_colour_value_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "perceived_colour_value_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "colour_group_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "colour_group_code": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "graphical_appearance_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "graphical_appearance_no": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "product_group_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "product_type_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "product_type_no": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "prod_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "perceived_colour_master_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      }
    },
    "customers": {
      "Active": {
        "missing_count": 272870,
        "missing_percent": 58.3126577382288
      },
      "FN": {
        "missing_count": 269646,
        "missing_percent": 57.6236849359858
      },
      "age": {
        "missing_count": 2577,
        "missing_percent": 0.5507080990633475
      },
      "fashion_news_frequency": {
        "missing_count": 1773,
        "missing_percent": 0.3788923009853764
      },
      "club_member_status": {
        "missing_count": 628,
        "missing_percent": 0.13420437959324105
      },
      "customer_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "postal_code": {
        "missing_count": 0,
        "missing_percent": 0.0
      }
    }
  },
  "storage_comparisons": [
    {
      "population": "articles",
      "before_shape": "(39828, 25)",
      "after_shape": "(39828, 25)",
      "before_MiB": 19.896201133728027,
      "after_MiB": 9.142547607421875,
      "values_changed": 0,
      "rows_removed": 0
    },
    {
      "population": "customers",
      "before_shape": "(467943, 7)",
      "after_shape": "(467943, 7)",
      "before_MiB": 89.95013332366943,
      "after_MiB": 66.77266025543213,
      "values_changed": 0,
      "rows_removed": 0
    },
    {
      "population": "transaction type illustration (first 100k dev rows)",
      "before_shape": "(100000, 6)",
      "after_shape": "(100000, 6)",
      "before_MiB": 14.667149543762207,
      "after_MiB": 9.16732120513916,
      "values_changed": 0,
      "rows_removed": 0
    }
  ],
  "article_spearman": {
    "purchases": {
      "purchases": 1.0,
      "unique_buyers": 0.9983106159243046,
      "active_days": 0.9793504372348927,
      "median_price": 0.19713059205414415
    },
    "unique_buyers": {
      "purchases": 0.9983106159243046,
      "unique_buyers": 1.0,
      "active_days": 0.981139544254538,
      "median_price": 0.18872441375091048
    },
    "active_days": {
      "purchases": 0.9793504372348927,
      "unique_buyers": 0.981139544254538,
      "active_days": 1.0,
      "median_price": 0.16501256489589833
    },
    "median_price": {
      "purchases": 0.19713059205414415,
      "unique_buyers": 0.18872441375091048,
      "active_days": 0.16501256489589833,
      "median_price": 1.0
    }
  },
  "daily_records_min": 22613,
  "daily_records_max": 71072,
  "modifications": {
    "records_removed": 0,
    "values_imputed": 0,
    "outliers_clipped": 0
  }
}
```

Decision: Validated representations and retained all observations; no model-specific cleaning fitted.

## R1 notebook execution — 2026-12-07T14:13:58+05:30

Command: `python scripts/execute_notebook.py`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {},
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "code_cells_executed": 17
}
```

Decision: All notebook cells executed using the project .venv; development EDA only.

## R1 educational notebook verification notes — 2026-12-07T14:15:13+05:30

- Command: `python -m pip check`; result: no broken requirements found.
- Command: `python -m pytest -q`; result: 46 passed in 1.84s.
- Notebook local-kernel startup initially required socket permissions; the first
  permitted execution then exposed a pandas datetime/date comparison error.
  Corrected comparisons to use pandas Timestamp boundaries and reran all cells.
  No correctness checks were weakened.
- Raw transaction inspection reads only its physical header. Transaction outcomes
  are loaded only through the W1–W11 development loader. Raw/processed metadata
  comparisons and distributions are restricted to development-observed IDs.
- Histograms, box plots, categorical bars, missingness bars, scatter, Spearman
  heatmap and daily time series were rendered. No observations were removed,
  imputed, clipped or semantically relabelled. Exact-record duplicates remain.
- Refined scatter and histogram scales after visual inspection. All original R1
  recommender analyses and measured benchmark conditions remain in the notebook.
- Development data/storage implementation and dependencies are unchanged;
  educational diagnostics and notebook execution are logged automatically above.

## R1 educational notebook diagnostics — 2026-12-07T14:15:18+05:30

Command: `python scripts/execute_notebook.py`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "scatter_seed": 42,
    "scatter_max_articles": 5000,
    "iqr_multiplier": 1.5,
    "transaction_type_example_rows": 100000
  },
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "population": "W1\u2013W11 transactions; metadata restricted to development-observed entities",
  "shape": [
    3146652,
    6
  ],
  "validation_checks": {
    "transaction required fields nonmissing": true,
    "article IDs exactly ten digits": true,
    "customer IDs exactly 64 hex characters": true,
    "strict development date interval": true,
    "stored week matches date": true,
    "finite nonnegative prices": true,
    "known channel codes": true,
    "article foreign keys exist": true,
    "customer foreign keys exist": true
  },
  "duplicates": {
    "rows": 3146652,
    "exact_additional_records": 260871,
    "all_records_in_exact_duplicate_groups": 486267,
    "exact_additional_record_percent": 8.290430590990043,
    "additional_pair_occurrences": 362210,
    "records_removed": 0
  },
  "numeric_diagnostics": {
    "price": {
      "observed": 3146652,
      "min": 0.00013559322033898305,
      "q1": 0.01523728813559322,
      "median": 0.024389830508474576,
      "q3": 0.033881355932203386,
      "p99": 0.08472881355932205,
      "max": 0.5067796610169492,
      "iqr_lower": -0.01272881355932203,
      "iqr_upper": 0.061847457627118636,
      "flagged": 125726,
      "flagged_percent": 3.9955482843352237
    },
    "age_snapshot": {
      "observed": 465366,
      "min": 16.0,
      "q1": 24.0,
      "median": 30.0,
      "q3": 47.0,
      "p99": 69.0,
      "max": 99.0,
      "iqr_lower": -10.5,
      "iqr_upper": 81.5,
      "flagged": 170,
      "flagged_percent": 0.03653038683530812
    }
  },
  "category_distributions": {
    "Purchase channel": {
      "nonmissing_cardinality": 2,
      "largest_category": "2",
      "largest_share": 0.6429382721699126
    },
    "Product group": {
      "nonmissing_cardinality": 18,
      "largest_category": "Garment Upper body",
      "largest_share": 0.3699407452043788
    },
    "Colour group": {
      "nonmissing_cardinality": 50,
      "largest_category": "Black",
      "largest_share": 0.23754644973385558
    },
    "Membership snapshot": {
      "nonmissing_cardinality": 3,
      "largest_category": "ACTIVE",
      "largest_share": 0.9798565209865304
    },
    "News frequency snapshot": {
      "nonmissing_cardinality": 3,
      "largest_category": "NONE",
      "largest_share": 0.5712853915968398
    }
  },
  "missingness": {
    "transactions": {
      "t_dat": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "customer_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "article_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "price": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "sales_channel_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "week": {
        "missing_count": 0,
        "missing_percent": 0.0
      }
    },
    "articles": {
      "detail_desc": {
        "missing_count": 64,
        "missing_percent": 0.16069097117605705
      },
      "perceived_colour_master_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "garment_group_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "garment_group_no": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "section_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "section_no": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "index_group_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "index_group_no": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "index_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "index_code": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "department_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "department_no": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "article_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "product_code": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "perceived_colour_value_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "perceived_colour_value_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "colour_group_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "colour_group_code": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "graphical_appearance_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "graphical_appearance_no": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "product_group_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "product_type_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "product_type_no": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "prod_name": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "perceived_colour_master_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      }
    },
    "customers": {
      "Active": {
        "missing_count": 272870,
        "missing_percent": 58.3126577382288
      },
      "FN": {
        "missing_count": 269646,
        "missing_percent": 57.6236849359858
      },
      "age": {
        "missing_count": 2577,
        "missing_percent": 0.5507080990633475
      },
      "fashion_news_frequency": {
        "missing_count": 1773,
        "missing_percent": 0.3788923009853764
      },
      "club_member_status": {
        "missing_count": 628,
        "missing_percent": 0.13420437959324105
      },
      "customer_id": {
        "missing_count": 0,
        "missing_percent": 0.0
      },
      "postal_code": {
        "missing_count": 0,
        "missing_percent": 0.0
      }
    }
  },
  "storage_comparisons": [
    {
      "population": "articles",
      "before_shape": "(39828, 25)",
      "after_shape": "(39828, 25)",
      "before_MiB": 19.896201133728027,
      "after_MiB": 9.142547607421875,
      "values_changed": 0,
      "rows_removed": 0
    },
    {
      "population": "customers",
      "before_shape": "(467943, 7)",
      "after_shape": "(467943, 7)",
      "before_MiB": 89.95013332366943,
      "after_MiB": 66.77266025543213,
      "values_changed": 0,
      "rows_removed": 0
    },
    {
      "population": "transaction type illustration (first 100k dev rows)",
      "before_shape": "(100000, 6)",
      "after_shape": "(100000, 6)",
      "before_MiB": 14.667149543762207,
      "after_MiB": 9.16732120513916,
      "values_changed": 0,
      "rows_removed": 0
    }
  ],
  "article_spearman": {
    "purchases": {
      "purchases": 1.0,
      "unique_buyers": 0.9983106159243046,
      "active_days": 0.9793504372348927,
      "median_price": 0.19713059205414415
    },
    "unique_buyers": {
      "purchases": 0.9983106159243046,
      "unique_buyers": 1.0,
      "active_days": 0.981139544254538,
      "median_price": 0.18872441375091048
    },
    "active_days": {
      "purchases": 0.9793504372348927,
      "unique_buyers": 0.981139544254538,
      "active_days": 1.0,
      "median_price": 0.16501256489589833
    },
    "median_price": {
      "purchases": 0.19713059205414415,
      "unique_buyers": 0.18872441375091048,
      "active_days": 0.16501256489589833,
      "median_price": 1.0
    }
  },
  "daily_records_min": 22613,
  "daily_records_max": 71072,
  "modifications": {
    "records_removed": 0,
    "values_imputed": 0,
    "outliers_clipped": 0
  }
}
```

Decision: Validated representations and retained all observations; no model-specific cleaning fitted.

## R1 notebook execution — 2026-12-07T14:15:19+05:30

Command: `python scripts/execute_notebook.py`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {},
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "code_cells_executed": 17
}
```

Decision: All notebook cells executed using the project .venv; development EDA only.

## R2 development fold verification — 2026-12-08T13:52:03+05:30

Command: `python scripts/check_evaluation.py --config configs/evaluation.toml`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "label_weeks": [
      9,
      10,
      11
    ],
    "subset_modes": [
      true,
      false
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap": {
      "iterations": 2000,
      "confidence": 0.95,
      "seed": 42
    }
  },
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "tests": {
    "dependencies": {
      "command": "python -m pip --no-cache-dir check",
      "exit_status": 0,
      "stdout": "No broken requirements found.",
      "stderr": ""
    },
    "pytest": {
      "command": "python -m pytest -q",
      "exit_status": 0,
      "stdout": "........................................................................ [ 50%]\n.......................................................................  [100%]\n143 passed in 1.79s",
      "stderr": ""
    }
  },
  "folds": [
    {
      "label_week": 9,
      "subset": true,
      "cutoff": "2020-08-26",
      "history_transactions": 233690,
      "historical_customers": 38531,
      "eligible_articles": 21168,
      "label_transactions": 28124,
      "evaluation_customers": 7982,
      "cold_start_customers": 3028,
      "returning_customers": 4954,
      "ranker_inputs": [
        {
          "label_week": 7,
          "cutoff": "2020-08-12",
          "history_transactions": 180985
        },
        {
          "label_week": 8,
          "cutoff": "2020-08-19",
          "history_transactions": 208391
        }
      ]
    },
    {
      "label_week": 10,
      "subset": true,
      "cutoff": "2020-09-02",
      "history_transactions": 261814,
      "historical_customers": 41559,
      "eligible_articles": 22293,
      "label_transactions": 26682,
      "evaluation_customers": 7600,
      "cold_start_customers": 2670,
      "returning_customers": 4930,
      "ranker_inputs": [
        {
          "label_week": 8,
          "cutoff": "2020-08-19",
          "history_transactions": 208391
        },
        {
          "label_week": 9,
          "cutoff": "2020-08-26",
          "history_transactions": 233690
        }
      ]
    },
    {
      "label_week": 11,
      "subset": true,
      "cutoff": "2020-09-09",
      "history_transactions": 288496,
      "historical_customers": 44229,
      "eligible_articles": 23409,
      "label_transactions": 24945,
      "evaluation_customers": 7144,
      "cold_start_customers": 2351,
      "returning_customers": 4793,
      "ranker_inputs": [
        {
          "label_week": 9,
          "cutoff": "2020-08-26",
          "history_transactions": 233690
        },
        {
          "label_week": 10,
          "cutoff": "2020-09-02",
          "history_transactions": 261814
        }
      ]
    },
    {
      "label_week": 9,
      "subset": false,
      "cutoff": "2020-08-26",
      "history_transactions": 2343573,
      "historical_customers": 386841,
      "eligible_articles": 35882,
      "label_transactions": 283181,
      "evaluation_customers": 80253,
      "cold_start_customers": 30646,
      "returning_customers": 49607,
      "ranker_inputs": [
        {
          "label_week": 7,
          "cutoff": "2020-08-12",
          "history_transactions": 1821718
        },
        {
          "label_week": 8,
          "cutoff": "2020-08-19",
          "history_transactions": 2086929
        }
      ]
    },
    {
      "label_week": 10,
      "subset": false,
      "cutoff": "2020-09-02",
      "history_transactions": 2626754,
      "historical_customers": 417487,
      "eligible_articles": 37196,
      "label_transactions": 264657,
      "evaluation_customers": 75822,
      "cold_start_customers": 26944,
      "returning_customers": 48878,
      "ranker_inputs": [
        {
          "label_week": 8,
          "cutoff": "2020-08-19",
          "history_transactions": 2086929
        },
        {
          "label_week": 9,
          "cutoff": "2020-08-26",
          "history_transactions": 2343573
        }
      ]
    },
    {
      "label_week": 11,
      "subset": false,
      "cutoff": "2020-09-09",
      "history_transactions": 2891411,
      "historical_customers": 444431,
      "eligible_articles": 38603,
      "label_transactions": 255241,
      "evaluation_customers": 72019,
      "cold_start_customers": 23512,
      "returning_customers": 48507,
      "ranker_inputs": [
        {
          "label_week": 9,
          "cutoff": "2020-08-26",
          "history_transactions": 2343573
        },
        {
          "label_week": 10,
          "cutoff": "2020-09-02",
          "history_transactions": 2626754
        }
      ]
    }
  ],
  "elapsed_seconds": 39.28214970801491,
  "final_fold_definition": {
    "label_week": 12,
    "executed": false
  }
}
```

Decision: W9-W11 inputs/labels verified; W12 outcomes untouched. No recommender performance measured.

## R2 development fold verification — 2026-12-08T13:54:02+05:30

Command: `python scripts/check_evaluation.py --config configs/evaluation.toml`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "label_weeks": [
      9,
      10,
      11
    ],
    "subset_modes": [
      true,
      false
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap": {
      "iterations": 2000,
      "confidence": 0.95,
      "seed": 42
    }
  },
  "versions": {
    "pandas": "3.1.2",
    "numpy": "2.5.5",
    "pyarrow": "26.0.1",
    "matplotlib": "3.10.8"
  }
}
```

Measured results:

```json
{
  "tests": {
    "dependencies": {
      "command": "python -m pip --no-cache-dir check",
      "exit_status": 0,
      "stdout": "No broken requirements found.",
      "stderr": ""
    },
    "pytest": {
      "command": "python -m pytest -q",
      "exit_status": 0,
      "stdout": "........................................................................ [ 47%]\n........................................................................ [ 94%]\n.........                                                                [100%]\n153 passed in 1.87s",
      "stderr": ""
    }
  },
  "folds": [
    {
      "label_week": 9,
      "subset": true,
      "cutoff": "2020-08-26",
      "history_transactions": 233690,
      "historical_customers": 38531,
      "eligible_articles": 21168,
      "label_transactions": 28124,
      "evaluation_customers": 7982,
      "cold_start_customers": 3028,
      "returning_customers": 4954,
      "ranker_inputs": [
        {
          "label_week": 7,
          "cutoff": "2020-08-12",
          "history_transactions": 180985
        },
        {
          "label_week": 8,
          "cutoff": "2020-08-19",
          "history_transactions": 208391
        }
      ]
    },
    {
      "label_week": 10,
      "subset": true,
      "cutoff": "2020-09-02",
      "history_transactions": 261814,
      "historical_customers": 41559,
      "eligible_articles": 22293,
      "label_transactions": 26682,
      "evaluation_customers": 7600,
      "cold_start_customers": 2670,
      "returning_customers": 4930,
      "ranker_inputs": [
        {
          "label_week": 8,
          "cutoff": "2020-08-19",
          "history_transactions": 208391
        },
        {
          "label_week": 9,
          "cutoff": "2020-08-26",
          "history_transactions": 233690
        }
      ]
    },
    {
      "label_week": 11,
      "subset": true,
      "cutoff": "2020-09-09",
      "history_transactions": 288496,
      "historical_customers": 44229,
      "eligible_articles": 23409,
      "label_transactions": 24945,
      "evaluation_customers": 7144,
      "cold_start_customers": 2351,
      "returning_customers": 4793,
      "ranker_inputs": [
        {
          "label_week": 9,
          "cutoff": "2020-08-26",
          "history_transactions": 233690
        },
        {
          "label_week": 10,
          "cutoff": "2020-09-02",
          "history_transactions": 261814
        }
      ]
    },
    {
      "label_week": 9,
      "subset": false,
      "cutoff": "2020-08-26",
      "history_transactions": 2343573,
      "historical_customers": 386841,
      "eligible_articles": 35882,
      "label_transactions": 283181,
      "evaluation_customers": 80253,
      "cold_start_customers": 30646,
      "returning_customers": 49607,
      "ranker_inputs": [
        {
          "label_week": 7,
          "cutoff": "2020-08-12",
          "history_transactions": 1821718
        },
        {
          "label_week": 8,
          "cutoff": "2020-08-19",
          "history_transactions": 2086929
        }
      ]
    },
    {
      "label_week": 10,
      "subset": false,
      "cutoff": "2020-09-02",
      "history_transactions": 2626754,
      "historical_customers": 417487,
      "eligible_articles": 37196,
      "label_transactions": 264657,
      "evaluation_customers": 75822,
      "cold_start_customers": 26944,
      "returning_customers": 48878,
      "ranker_inputs": [
        {
          "label_week": 8,
          "cutoff": "2020-08-19",
          "history_transactions": 2086929
        },
        {
          "label_week": 9,
          "cutoff": "2020-08-26",
          "history_transactions": 2343573
        }
      ]
    },
    {
      "label_week": 11,
      "subset": false,
      "cutoff": "2020-09-09",
      "history_transactions": 2891411,
      "historical_customers": 444431,
      "eligible_articles": 38603,
      "label_transactions": 255241,
      "evaluation_customers": 72019,
      "cold_start_customers": 23512,
      "returning_customers": 48507,
      "ranker_inputs": [
        {
          "label_week": 9,
          "cutoff": "2020-08-26",
          "history_transactions": 2343573
        },
        {
          "label_week": 10,
          "cutoff": "2020-09-02",
          "history_transactions": 2626754
        }
      ]
    }
  ],
  "elapsed_seconds": 41.6611792499898,
  "final_fold_definition": {
    "label_week": 12,
    "executed": false
  }
}
```

Decision: W9-W11 inputs/labels verified; W12 outcomes untouched. No recommender performance measured.
