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

## R3 subset profile A W9 — 2026-12-10T01:43:25+05:30

Command: `python scripts/run_baselines.py --config configs/baselines.toml --mode subset`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "profile": "A",
  "label_week": 9,
  "subset": true,
  "artifact_key": "e089deafbc33fb49aa6f8bb2e1c1a5ab3aa49074021d2f31f546d2c69bb70bd6",
  "fit_identity": {
    "cutoff": "2020-08-26",
    "subset": true,
    "profile": {
      "recent_days": 7,
      "decay_half_life": 7.0,
      "repeat_strategy": "recency",
      "cosine_days": 56,
      "cooccurrence_days": 28,
      "cooccurrence_half_life": 7.0,
      "neighbours": 30,
      "block_size": 32,
      "max_block_nnz": 3000000,
      "priority": [
        "repeat",
        "cosine",
        "cooccurrence",
        "decayed",
        "recent"
      ],
      "quotas_12": [
        2,
        4,
        2,
        3,
        1
      ],
      "quotas_100": [
        10,
        40,
        25,
        20,
        5
      ],
      "quotas_200": [
        20,
        80,
        50,
        40,
        10
      ]
    },
    "history_sha256": "b0dd37a72ee2f33c64119313c923a5c568c7bfa8247dfc03d5d17bd0dfd14da2",
    "code_sha256": "c3e412817ddefb53cfb2c3c0f76a52b4eed01c8ab5de17662041efd4b23eca1b"
  },
  "history_records": 233690,
  "evaluation_users": 7982,
  "eligible_articles": 21168,
  "cold_start_users": 3028,
  "fit_seconds": 2.5768199580488726,
  "graphs": {
    "cosine": {
      "shape": [
        21168,
        21168
      ],
      "nnz": 472408,
      "payload_bytes": 5753572,
      "max_product_block_nnz": 12310,
      "worst_case_block_entries": 677376,
      "interaction_nnz": 207409,
      "interaction_shape": [
        38531,
        21168
      ]
    },
    "cooccurrence": {
      "shape": [
        21168,
        21168
      ],
      "nnz": 295653,
      "payload_bytes": 3632512,
      "max_product_block_nnz": 4612,
      "worst_case_block_entries": 677376,
      "interaction_nnz": 100852,
      "interaction_shape": [
        38531,
        21168
      ]
    }
  },
  "models": {
    "recent": {
      "aggregate": {
        "precision@12": 0.005178317881900943,
        "recall@12": 0.023381902219465598,
        "dcg@12": 0.027320027653865996,
        "idcg@12": 2.0092733095181896,
        "ndcg@12": 0.013509258622786896,
        "eligibility_recall_ceiling@12": 0.9120136144872587,
        "candidate_recall@100": 0.11050258277803218,
        "candidate_recall_ceiling@12|100": 0.11050258277803218,
        "candidate_recall@200": 0.17238770868064637,
        "candidate_recall_ceiling@12|200": 0.17238770868064637,
        "long_tail_recall@12": 0.0,
        "map@12": 0.006904003222243207,
        "coverage@12": 0.0005668934240362812,
        "evaluated_users": 7982,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 6045
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.00514641127256715,
          "recall@12": 0.022830094003310646,
          "dcg@12": 0.026974527565723442,
          "idcg@12": 2.0143620592328824,
          "ndcg@12": 0.01328405616706796,
          "eligibility_recall_ceiling@12": 0.9150131909551092,
          "candidate_recall@100": 0.10930477733593186,
          "candidate_recall_ceiling@12|100": 0.10930477733593186,
          "candidate_recall@200": 0.17205943045593408,
          "candidate_recall_ceiling@12|200": 0.17205943045593408,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006874147647666772,
          "users": 3028,
          "long_tail_users": 2278
        },
        "returning": {
          "precision@12": 0.0051978199434800166,
          "recall@12": 0.02371918023289256,
          "dcg@12": 0.027531205341975746,
          "idcg@12": 2.006162947359108,
          "ndcg@12": 0.01364690760056585,
          "eligibility_recall_ceiling@12": 0.9101802035981486,
          "candidate_recall@100": 0.11123470931793526,
          "candidate_recall_ceiling@12|100": 0.11123470931793526,
          "candidate_recall@200": 0.17258835996535146,
          "candidate_recall_ceiling@12|200": 0.17258835996535146,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006922251643683951,
          "users": 4954,
          "long_tail_users": 3767
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 21168,
        "tail_articles": 19051,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.279631583020091,
      "evaluate_seconds": 1.1049637909745798,
      "shuffle_map@12": 0.006904003222243207,
      "shuffle_delta": 0.0,
      "process_peak_rss_bytes": 361775104
    },
    "decayed": {
      "aggregate": {
        "precision@12": 0.004447506890503633,
        "recall@12": 0.020943295018224943,
        "dcg@12": 0.024414000054789144,
        "idcg@12": 2.0092733095181896,
        "ndcg@12": 0.01214081039393673,
        "eligibility_recall_ceiling@12": 0.9120136144872587,
        "candidate_recall@100": 0.102658743100184,
        "candidate_recall_ceiling@12|100": 0.102658743100184,
        "candidate_recall@200": 0.15281670289006413,
        "candidate_recall_ceiling@12|200": 0.15281670289006413,
        "long_tail_recall@12": 0.0,
        "map@12": 0.006251465189197855,
        "coverage@12": 0.0005668934240362812,
        "evaluated_users": 7982,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 6045
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0045684720387494495,
          "recall@12": 0.021540584213965985,
          "dcg@12": 0.024731941515313344,
          "idcg@12": 2.0143620592328824,
          "ndcg@12": 0.012323440401560552,
          "eligibility_recall_ceiling@12": 0.9150131909551092,
          "candidate_recall@100": 0.10499391733932306,
          "candidate_recall_ceiling@12|100": 0.10499391733932306,
          "candidate_recall@200": 0.15236430047466157,
          "candidate_recall_ceiling@12|200": 0.15236430047466157,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006358005000467021,
          "users": 3028,
          "long_tail_users": 2278
        },
        "returning": {
          "precision@12": 0.004373570178979948,
          "recall@12": 0.020578217972463158,
          "dcg@12": 0.02421966684072631,
          "idcg@12": 2.006162947359108,
          "ndcg@12": 0.012029182686410504,
          "eligibility_recall_ceiling@12": 0.9101802035981486,
          "candidate_recall@100": 0.10123143030322938,
          "candidate_recall_ceiling@12|100": 0.10123143030322938,
          "candidate_recall@200": 0.15309322176649506,
          "candidate_recall_ceiling@12|200": 0.15309322176649506,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006186345579080165,
          "users": 4954,
          "long_tail_users": 3767
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 21168,
        "tail_articles": 19051,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.338064208975993,
      "evaluate_seconds": 1.1725757089443505,
      "shuffle_map@12": 0.006251465189197856,
      "shuffle_delta": 8.673617379884035e-19,
      "process_peak_rss_bytes": 361775104
    },
    "repeat": {
      "aggregate": {
        "precision@12": 0.007527353211392299,
        "recall@12": 0.03631969115759851,
        "dcg@12": 0.051563793343893535,
        "idcg@12": 2.0092733095181896,
        "ndcg@12": 0.027607883520081578,
        "eligibility_recall_ceiling@12": 0.9120136144872587,
        "candidate_recall@100": 0.07619984013722844,
        "candidate_recall_ceiling@12|100": 0.07619984013722844,
        "candidate_recall@200": 0.10319018836650205,
        "candidate_recall_ceiling@12|200": 0.10319018836650205,
        "long_tail_recall@12": 0.019445584284293962,
        "map@12": 0.01911124563511333,
        "coverage@12": 0.4967403628117914,
        "evaluated_users": 7982,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 6045
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.003550198150594452,
          "recall@12": 0.015846125472941855,
          "dcg@12": 0.02171162493701653,
          "idcg@12": 2.0143620592328824,
          "ndcg@12": 0.01020668140129542,
          "eligibility_recall_ceiling@12": 0.9150131909551092,
          "candidate_recall@100": 0.058508249950033245,
          "candidate_recall_ceiling@12|100": 0.058508249950033245,
          "candidate_recall@200": 0.08493034156707006,
          "candidate_recall_ceiling@12|200": 0.08493034156707006,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005359420551909701,
          "users": 3028,
          "long_tail_users": 2278
        },
        "returning": {
          "precision@12": 0.009958282869062036,
          "recall@12": 0.04883361059505114,
          "dcg@12": 0.06981013285459672,
          "idcg@12": 2.006162947359108,
          "ndcg@12": 0.038243902901527786,
          "eligibility_recall_ceiling@12": 0.9101802035981486,
          "candidate_recall@100": 0.0870133514587519,
          "candidate_recall_ceiling@12|100": 0.0870133514587519,
          "candidate_recall@200": 0.11435103134362759,
          "candidate_recall_ceiling@12|200": 0.11435103134362759,
          "long_tail_recall@12": 0.031204820015544726,
          "map@12": 0.027516680910030678,
          "users": 4954,
          "long_tail_users": 3767
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 21168,
        "tail_articles": 19051,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.3288182080723345,
      "evaluate_seconds": 1.1993708329973742,
      "shuffle_map@12": 0.002920579365503537,
      "shuffle_delta": -0.016190666269609792,
      "process_peak_rss_bytes": 361775104
    },
    "cosine": {
      "aggregate": {
        "precision@12": 0.003873298254405746,
        "recall@12": 0.018035014258778754,
        "dcg@12": 0.02298578293805035,
        "idcg@12": 2.0092733095181896,
        "ndcg@12": 0.011520912282157538,
        "eligibility_recall_ceiling@12": 0.9120136144872587,
        "candidate_recall@100": 0.0542404201479371,
        "candidate_recall_ceiling@12|100": 0.0542404201479371,
        "candidate_recall@200": 0.08352453813294683,
        "candidate_recall_ceiling@12|200": 0.08352453813294683,
        "long_tail_recall@12": 0.013117843924295537,
        "map@12": 0.006651405401616917,
        "coverage@12": 0.7619047619047619,
        "evaluated_users": 7982,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 6045
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.003550198150594452,
          "recall@12": 0.015846125472941855,
          "dcg@12": 0.02171162493701653,
          "idcg@12": 2.0143620592328824,
          "ndcg@12": 0.01020668140129542,
          "eligibility_recall_ceiling@12": 0.9150131909551092,
          "candidate_recall@100": 0.058508249950033245,
          "candidate_recall_ceiling@12|100": 0.058508249950033245,
          "candidate_recall@200": 0.08493034156707006,
          "candidate_recall_ceiling@12|200": 0.08493034156707006,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005359420551909701,
          "users": 3028,
          "long_tail_users": 2278
        },
        "returning": {
          "precision@12": 0.004070784551204414,
          "recall@12": 0.019372913984962478,
          "dcg@12": 0.0237645779374711,
          "idcg@12": 2.006162947359108,
          "ndcg@12": 0.012324200757581538,
          "eligibility_recall_ceiling@12": 0.9101802035981486,
          "candidate_recall@100": 0.05163182332905395,
          "candidate_recall_ceiling@12|100": 0.05163182332905395,
          "candidate_recall@200": 0.08266527838354731,
          "candidate_recall_ceiling@12|200": 0.08266527838354731,
          "long_tail_recall@12": 0.02105053531254752,
          "map@12": 0.00744109658549125,
          "users": 4954,
          "long_tail_users": 3767
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 21168,
        "tail_articles": 19051,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.8666913750348613,
      "evaluate_seconds": 1.2455751668894663,
      "shuffle_map@12": 0.0019435915789046913,
      "shuffle_delta": -0.0047078138227122255,
      "process_peak_rss_bytes": 372113408
    },
    "cooccurrence": {
      "aggregate": {
        "precision@12": 0.006326735154096718,
        "recall@12": 0.027011216907009916,
        "dcg@12": 0.039385070665466516,
        "idcg@12": 2.0092733095181896,
        "ndcg@12": 0.018712214933030134,
        "eligibility_recall_ceiling@12": 0.9120136144872587,
        "candidate_recall@100": 0.0758468878484181,
        "candidate_recall_ceiling@12|100": 0.0758468878484181,
        "candidate_recall@200": 0.10744583285950639,
        "candidate_recall_ceiling@12|200": 0.10744583285950639,
        "long_tail_recall@12": 0.009143097046322853,
        "map@12": 0.01108219976776705,
        "coverage@12": 0.3070672713529856,
        "evaluated_users": 7982,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 6045
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.003550198150594452,
          "recall@12": 0.015846125472941855,
          "dcg@12": 0.02171162493701653,
          "idcg@12": 2.0143620592328824,
          "ndcg@12": 0.01020668140129542,
          "eligibility_recall_ceiling@12": 0.9150131909551092,
          "candidate_recall@100": 0.058508249950033245,
          "candidate_recall_ceiling@12|100": 0.058508249950033245,
          "candidate_recall@200": 0.08493034156707006,
          "candidate_recall_ceiling@12|200": 0.08493034156707006,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005359420551909701,
          "users": 3028,
          "long_tail_users": 2278
        },
        "returning": {
          "precision@12": 0.008023819136051675,
          "recall@12": 0.03383558042383634,
          "dcg@12": 0.05018749167187478,
          "idcg@12": 2.006162947359108,
          "ndcg@12": 0.0239109948147606,
          "eligibility_recall_ceiling@12": 0.9101802035981486,
          "candidate_recall@100": 0.08644466652349063,
          "candidate_recall_ceiling@12|100": 0.08644466652349063,
          "candidate_recall@200": 0.12120782471124178,
          "candidate_recall_ceiling@12|200": 0.12120782471124178,
          "long_tail_recall@12": 0.014672158652779837,
          "map@12": 0.014580095501641908,
          "users": 4954,
          "long_tail_users": 3767
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 21168,
        "tail_articles": 19051,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.6865810001036152,
      "evaluate_seconds": 1.1477185840485618,
      "shuffle_map@12": 0.003604541493790545,
      "shuffle_delta": -0.007477658273976505,
      "process_peak_rss_bytes": 390447104
    },
    "hybrid": {
      "aggregate": {
        "precision@12": 0.007151507558673682,
        "recall@12": 0.03564219523382178,
        "dcg@12": 0.0481934879765962,
        "idcg@12": 2.0092733095181896,
        "ndcg@12": 0.026494600951086807,
        "eligibility_recall_ceiling@12": 0.9120136144872587,
        "candidate_recall@100": 0.09832848358000133,
        "candidate_recall_ceiling@12|100": 0.09832848358000133,
        "candidate_recall@200": 0.1354135070929192,
        "candidate_recall_ceiling@12|200": 0.1354135070929192,
        "long_tail_recall@12": 0.015885046852788787,
        "map@12": 0.01828076609029607,
        "coverage@12": 0.6272203325774754,
        "evaluated_users": 7982,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 6045
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.003632760898282695,
          "recall@12": 0.01656324191000545,
          "dcg@12": 0.021704816832474026,
          "idcg@12": 2.0143620592328824,
          "ndcg@12": 0.010674157780634515,
          "eligibility_recall_ceiling@12": 0.9150131909551092,
          "candidate_recall@100": 0.07425310628540749,
          "candidate_recall_ceiling@12|100": 0.07425310628540749,
          "candidate_recall@200": 0.11072519808206802,
          "candidate_recall_ceiling@12|200": 0.11072519808206802,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005864281357800182,
          "users": 3028,
          "long_tail_users": 2278
        },
        "returning": {
          "precision@12": 0.009302247342215044,
          "recall@12": 0.04730369516610193,
          "dcg@12": 0.06438397974575283,
          "idcg@12": 2.006162947359108,
          "ndcg@12": 0.036164423704443595,
          "eligibility_recall_ceiling@12": 0.9101802035981486,
          "candidate_recall@100": 0.11304391402974501,
          "candidate_recall_ceiling@12|100": 0.11304391402974501,
          "candidate_recall@200": 0.15050357566071437,
          "candidate_recall_ceiling@12|200": 0.15050357566071437,
          "long_tail_recall@12": 0.025491135711470197,
          "map@12": 0.025870010290941516,
          "users": 4954,
          "long_tail_users": 3767
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 21168,
        "tail_articles": 19051,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 3.1168284590821713,
      "evaluate_seconds": 1.24291658308357,
      "shuffle_map@12": 0.002836547907753507,
      "shuffle_delta": -0.015444218182542564,
      "process_peak_rss_bytes": 399441920
    }
  },
  "paired_hybrid_minus_source": {
    "recent": {
      "ap@12": {
        "users": 7982,
        "baseline_mean": 0.006904003222243207,
        "new_mean": 0.01828076609029607,
        "absolute_improvement": 0.011376762868052863,
        "relative_improvement": 1.647850167769243,
        "lower": 0.009124803531020484,
        "upper": 0.013602395529975922,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7982,
        "baseline_mean": 0.11050258277803218,
        "new_mean": 0.09832848358000133,
        "absolute_improvement": -0.012174099198030863,
        "relative_improvement": -0.11017026835006306,
        "lower": -0.017474936227254847,
        "upper": -0.006956438252563402,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7982,
        "baseline_mean": 0.17238770868064637,
        "new_mean": 0.1354135070929192,
        "absolute_improvement": -0.03697420158772721,
        "relative_improvement": -0.21448281823980314,
        "lower": -0.04310159613838052,
        "upper": -0.031037974568958585,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "decayed": {
      "ap@12": {
        "users": 7982,
        "baseline_mean": 0.006251465189197855,
        "new_mean": 0.01828076609029607,
        "absolute_improvement": 0.012029300901098215,
        "relative_improvement": 1.9242370447625787,
        "lower": 0.009834745190575004,
        "upper": 0.014277755911013584,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7982,
        "baseline_mean": 0.102658743100184,
        "new_mean": 0.09832848358000133,
        "absolute_improvement": -0.004330259520182659,
        "relative_improvement": -0.042181107905799965,
        "lower": -0.009436013034254056,
        "upper": 0.0005000070888217499,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7982,
        "baseline_mean": 0.15281670289006413,
        "new_mean": 0.1354135070929192,
        "absolute_improvement": -0.017403195797144944,
        "relative_improvement": -0.11388281168233783,
        "lower": -0.02312723560780815,
        "upper": -0.012046014587090264,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "repeat": {
      "ap@12": {
        "users": 7982,
        "baseline_mean": 0.01911124563511333,
        "new_mean": 0.01828076609029607,
        "absolute_improvement": -0.0008304795448172565,
        "relative_improvement": -0.04345501913760169,
        "lower": -0.0015800906634953831,
        "upper": -8.496986180206532e-05,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7982,
        "baseline_mean": 0.07619984013722844,
        "new_mean": 0.09832848358000133,
        "absolute_improvement": 0.022128643442772877,
        "relative_improvement": 0.290402754164856,
        "lower": 0.018611760022828057,
        "upper": 0.025752542605854932,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7982,
        "baseline_mean": 0.10319018836650205,
        "new_mean": 0.1354135070929192,
        "absolute_improvement": 0.03222331872641714,
        "relative_improvement": 0.31227114938456285,
        "lower": 0.02799724218777978,
        "upper": 0.03622932547565629,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cosine": {
      "ap@12": {
        "users": 7982,
        "baseline_mean": 0.006651405401616917,
        "new_mean": 0.01828076609029607,
        "absolute_improvement": 0.011629360688679154,
        "relative_improvement": 1.7484065376397184,
        "lower": 0.009635220058387394,
        "upper": 0.013825749089759084,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7982,
        "baseline_mean": 0.0542404201479371,
        "new_mean": 0.09832848358000133,
        "absolute_improvement": 0.04408806343206423,
        "relative_improvement": 0.8128267316480403,
        "lower": 0.04039806361240466,
        "upper": 0.04811288865902305,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7982,
        "baseline_mean": 0.08352453813294683,
        "new_mean": 0.1354135070929192,
        "absolute_improvement": 0.05188896895997236,
        "relative_improvement": 0.6212422136041049,
        "lower": 0.0475130228296527,
        "upper": 0.05628813789100147,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cooccurrence": {
      "ap@12": {
        "users": 7982,
        "baseline_mean": 0.01108219976776705,
        "new_mean": 0.01828076609029607,
        "absolute_improvement": 0.007198566322529018,
        "relative_improvement": 0.6495611406921475,
        "lower": 0.005118813013165743,
        "upper": 0.009299691760627275,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7982,
        "baseline_mean": 0.0758468878484181,
        "new_mean": 0.09832848358000133,
        "absolute_improvement": 0.02248159573158324,
        "relative_improvement": 0.2964076229009326,
        "lower": 0.018942966634908687,
        "upper": 0.026236727237383583,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7982,
        "baseline_mean": 0.10744583285950639,
        "new_mean": 0.1354135070929192,
        "absolute_improvement": 0.0279676742334128,
        "relative_improvement": 0.26029556930311726,
        "lower": 0.023866763612045743,
        "upper": 0.031772372822597435,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    }
  },
  "elapsed_seconds": 21.64515608397778,
  "process_peak_rss_bytes": 399441920
}
```

Decision: Development result only; no W12 outcomes accessed.

## R3 subset profile A W10 — 2026-12-10T01:43:46+05:30

Command: `python scripts/run_baselines.py --config configs/baselines.toml --mode subset`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "profile": "A",
  "label_week": 10,
  "subset": true,
  "artifact_key": "3b9a590c9bfb5f727fb14e2c7caf8e05892cd2d0e061c3671c23a9fd777bab90",
  "fit_identity": {
    "cutoff": "2020-09-02",
    "subset": true,
    "profile": {
      "recent_days": 7,
      "decay_half_life": 7.0,
      "repeat_strategy": "recency",
      "cosine_days": 56,
      "cooccurrence_days": 28,
      "cooccurrence_half_life": 7.0,
      "neighbours": 30,
      "block_size": 32,
      "max_block_nnz": 3000000,
      "priority": [
        "repeat",
        "cosine",
        "cooccurrence",
        "decayed",
        "recent"
      ],
      "quotas_12": [
        2,
        4,
        2,
        3,
        1
      ],
      "quotas_100": [
        10,
        40,
        25,
        20,
        5
      ],
      "quotas_200": [
        20,
        80,
        50,
        40,
        10
      ]
    },
    "history_sha256": "d82800ce66120ef70d96a95bbddae93c30baa3c2f33e5efe9cdf21ad599227b9",
    "code_sha256": "c3e412817ddefb53cfb2c3c0f76a52b4eed01c8ab5de17662041efd4b23eca1b"
  },
  "history_records": 261814,
  "evaluation_users": 7600,
  "eligible_articles": 22293,
  "cold_start_users": 2670,
  "fit_seconds": 2.510800665942952,
  "graphs": {
    "cosine": {
      "shape": [
        22293,
        22293
      ],
      "nnz": 469129,
      "payload_bytes": 5718724,
      "max_product_block_nnz": 9892,
      "worst_case_block_entries": 713376,
      "interaction_nnz": 203094,
      "interaction_shape": [
        41559,
        22293
      ]
    },
    "cooccurrence": {
      "shape": [
        22293,
        22293
      ],
      "nnz": 285147,
      "payload_bytes": 3510940,
      "max_product_block_nnz": 4386,
      "worst_case_block_entries": 713376,
      "interaction_nnz": 97068,
      "interaction_shape": [
        41559,
        22293
      ]
    }
  },
  "models": {
    "recent": {
      "aggregate": {
        "precision@12": 0.005186403508771928,
        "recall@12": 0.020944866267814166,
        "dcg@12": 0.028154752544913158,
        "idcg@12": 2.007408413617429,
        "ndcg@12": 0.01308757784311336,
        "eligibility_recall_ceiling@12": 0.9064366543481748,
        "candidate_recall@100": 0.10674206189922361,
        "candidate_recall_ceiling@12|100": 0.10674206189922361,
        "candidate_recall@200": 0.1710436757507273,
        "candidate_recall_ceiling@12|200": 0.1710436757507273,
        "long_tail_recall@12": 0.0,
        "map@12": 0.006824266728554792,
        "coverage@12": 0.0005382855604898399,
        "evaluated_users": 7600,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5660
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.004837702871410735,
          "recall@12": 0.01919074371321562,
          "dcg@12": 0.02568092643545699,
          "idcg@12": 2.0237466410605998,
          "ndcg@12": 0.011705339661559412,
          "eligibility_recall_ceiling@12": 0.9123512683162925,
          "candidate_recall@100": 0.10114347752529487,
          "candidate_recall_ceiling@12|100": 0.10114347752529487,
          "candidate_recall@200": 0.1682945439539201,
          "candidate_recall_ceiling@12|200": 0.1682945439539201,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005772804061661739,
          "users": 2670,
          "long_tail_users": 1995
        },
        "returning": {
          "precision@12": 0.00537525354969574,
          "recall@12": 0.021894867732475037,
          "dcg@12": 0.029494532608249465,
          "idcg@12": 1.9985599212699101,
          "ndcg@12": 0.013836173369431623,
          "eligibility_recall_ceiling@12": 0.9032334049983015,
          "candidate_recall@100": 0.10977415526198017,
          "candidate_recall_ceiling@12|100": 0.10977415526198017,
          "candidate_recall@200": 0.1725325564601543,
          "candidate_recall_ceiling@12|200": 0.1725325564601543,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0073937201404421045,
          "users": 4930,
          "long_tail_users": 3665
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 22293,
        "tail_articles": 20063,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.2677423750283197,
      "evaluate_seconds": 1.093138666008599,
      "shuffle_map@12": 0.006824266728554792,
      "shuffle_delta": 0.0,
      "process_peak_rss_bytes": 465354752
    },
    "decayed": {
      "aggregate": {
        "precision@12": 0.005219298245614035,
        "recall@12": 0.02137592114130325,
        "dcg@12": 0.028916771245804437,
        "idcg@12": 2.007408413617429,
        "ndcg@12": 0.013570253556541647,
        "eligibility_recall_ceiling@12": 0.9064366543481748,
        "candidate_recall@100": 0.10749207712737353,
        "candidate_recall_ceiling@12|100": 0.10749207712737353,
        "candidate_recall@200": 0.16970008090958452,
        "candidate_recall_ceiling@12|200": 0.16970008090958452,
        "long_tail_recall@12": 0.0,
        "map@12": 0.007209616190158098,
        "coverage@12": 0.0005382855604898399,
        "evaluated_users": 7600,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5660
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.004993757802746566,
          "recall@12": 0.019820151758354006,
          "dcg@12": 0.027706623435542574,
          "idcg@12": 2.0237466410605998,
          "ndcg@12": 0.012872656717865744,
          "eligibility_recall_ceiling@12": 0.9123512683162925,
          "candidate_recall@100": 0.10673188724291809,
          "candidate_recall_ceiling@12|100": 0.10673188724291809,
          "candidate_recall@200": 0.17011271360375554,
          "candidate_recall_ceiling@12|200": 0.17011271360375554,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006860096132598444,
          "users": 2670,
          "long_tail_users": 1995
        },
        "returning": {
          "precision@12": 0.005341446923597025,
          "recall@12": 0.02221849806878286,
          "dcg@12": 0.029572165698826577,
          "idcg@12": 1.9985599212699101,
          "ndcg@12": 0.013948059552335697,
          "eligibility_recall_ceiling@12": 0.9032334049983015,
          "candidate_recall@100": 0.10790378239948226,
          "candidate_recall_ceiling@12|100": 0.10790378239948226,
          "candidate_recall@200": 0.16947660640787324,
          "candidate_recall_ceiling@12|200": 0.16947660640787324,
          "long_tail_recall@12": 0.0,
          "map@12": 0.007398910014434828,
          "users": 4930,
          "long_tail_users": 3665
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 22293,
        "tail_articles": 20063,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.2825847500935197,
      "evaluate_seconds": 1.148840666981414,
      "shuffle_map@12": 0.007209616190158099,
      "shuffle_delta": 8.673617379884035e-19,
      "process_peak_rss_bytes": 465354752
    },
    "repeat": {
      "aggregate": {
        "precision@12": 0.00800438596491228,
        "recall@12": 0.040993161525437076,
        "dcg@12": 0.05519990302520729,
        "idcg@12": 2.007408413617429,
        "ndcg@12": 0.031023726814078147,
        "eligibility_recall_ceiling@12": 0.9064366543481748,
        "candidate_recall@100": 0.09090947840967457,
        "candidate_recall_ceiling@12|100": 0.09090947840967457,
        "candidate_recall@200": 0.12066400445057118,
        "candidate_recall_ceiling@12|200": 0.12066400445057118,
        "long_tail_recall@12": 0.025771993024643197,
        "map@12": 0.02210055241440131,
        "coverage@12": 0.48925671735522364,
        "evaluated_users": 7600,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5660
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0038077403245942577,
          "recall@12": 0.014541756620408302,
          "dcg@12": 0.023052025431519577,
          "idcg@12": 2.0237466410605998,
          "ndcg@12": 0.010212115762330665,
          "eligibility_recall_ceiling@12": 0.9123512683162925,
          "candidate_recall@100": 0.06799203741922402,
          "candidate_recall_ceiling@12|100": 0.06799203741922402,
          "candidate_recall@200": 0.10211220280137899,
          "candidate_recall_ceiling@12|200": 0.10211220280137899,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0055834475360483846,
          "users": 2670,
          "long_tail_users": 1995
        },
        "returning": {
          "precision@12": 0.010277214334009466,
          "recall@12": 0.05531877026710579,
          "dcg@12": 0.07261061969359395,
          "idcg@12": 1.9985599212699101,
          "ndcg@12": 0.04229492387455801,
          "eligibility_recall_ceiling@12": 0.9032334049983015,
          "candidate_recall@100": 0.1033211553761052,
          "candidate_recall_ceiling@12|100": 0.1033211553761052,
          "candidate_recall@200": 0.13071132907599575,
          "candidate_recall_ceiling@12|200": 0.13071132907599575,
          "long_tail_recall@12": 0.03980067681295513,
          "map@12": 0.03104592158787034,
          "users": 4930,
          "long_tail_users": 3665
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 22293,
        "tail_articles": 20063,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.2649105000309646,
      "evaluate_seconds": 1.0892497909953818,
      "shuffle_map@12": 0.002993791688557723,
      "shuffle_delta": -0.019106760725843587,
      "process_peak_rss_bytes": 465354752
    },
    "cosine": {
      "aggregate": {
        "precision@12": 0.004046052631578948,
        "recall@12": 0.019390246019889982,
        "dcg@12": 0.024644994208201713,
        "idcg@12": 2.007408413617429,
        "ndcg@12": 0.012786319888780213,
        "eligibility_recall_ceiling@12": 0.9064366543481748,
        "candidate_recall@100": 0.06535089736438687,
        "candidate_recall_ceiling@12|100": 0.06535089736438687,
        "candidate_recall@200": 0.10059801731875688,
        "candidate_recall_ceiling@12|200": 0.10059801731875688,
        "long_tail_recall@12": 0.01425234806418552,
        "map@12": 0.007860319573907164,
        "coverage@12": 0.7085632261247925,
        "evaluated_users": 7600,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5660
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0038077403245942577,
          "recall@12": 0.014541756620408302,
          "dcg@12": 0.023052025431519577,
          "idcg@12": 2.0237466410605998,
          "ndcg@12": 0.010212115762330665,
          "eligibility_recall_ceiling@12": 0.9123512683162925,
          "candidate_recall@100": 0.06799203741922402,
          "candidate_recall_ceiling@12|100": 0.06799203741922402,
          "candidate_recall@200": 0.10211220280137899,
          "candidate_recall_ceiling@12|200": 0.10211220280137899,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0055834475360483846,
          "users": 2670,
          "long_tail_users": 1995
        },
        "returning": {
          "precision@12": 0.0041751183231913454,
          "recall@12": 0.02201610133360521,
          "dcg@12": 0.025507717663321657,
          "idcg@12": 1.9985599212699101,
          "ndcg@12": 0.014180462894382703,
          "eligibility_recall_ceiling@12": 0.9032334049983015,
          "candidate_recall@100": 0.06392050305476918,
          "candidate_recall_ceiling@12|100": 0.06392050305476918,
          "candidate_recall@200": 0.09977796148942605,
          "candidate_recall_ceiling@12|200": 0.09977796148942605,
          "long_tail_recall@12": 0.022010447487937256,
          "map@12": 0.009093432827676525,
          "users": 4930,
          "long_tail_users": 3665
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 22293,
        "tail_articles": 20063,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.774417542037554,
      "evaluate_seconds": 1.1308869160711765,
      "shuffle_map@12": 0.0021114208702426407,
      "shuffle_delta": -0.005748898703664523,
      "process_peak_rss_bytes": 465354752
    },
    "cooccurrence": {
      "aggregate": {
        "precision@12": 0.006524122807017543,
        "recall@12": 0.029790840819826886,
        "dcg@12": 0.04011185074485005,
        "idcg@12": 2.007408413617429,
        "ndcg@12": 0.01982793490673069,
        "eligibility_recall_ceiling@12": 0.9064366543481748,
        "candidate_recall@100": 0.09150100805306181,
        "candidate_recall_ceiling@12|100": 0.09150100805306181,
        "candidate_recall@200": 0.1240354722257531,
        "candidate_recall_ceiling@12|200": 0.1240354722257531,
        "long_tail_recall@12": 0.011472530708396433,
        "map@12": 0.011947916893043203,
        "coverage@12": 0.2874444893015745,
        "evaluated_users": 7600,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5660
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0038077403245942577,
          "recall@12": 0.014541756620408302,
          "dcg@12": 0.023052025431519577,
          "idcg@12": 2.0237466410605998,
          "ndcg@12": 0.010212115762330665,
          "eligibility_recall_ceiling@12": 0.9123512683162925,
          "candidate_recall@100": 0.06799203741922402,
          "candidate_recall_ceiling@12|100": 0.06799203741922402,
          "candidate_recall@200": 0.10211220280137899,
          "candidate_recall_ceiling@12|200": 0.10211220280137899,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0055834475360483846,
          "users": 2670,
          "long_tail_users": 1995
        },
        "returning": {
          "precision@12": 0.007995267072346178,
          "recall@12": 0.038049472627625584,
          "dcg@12": 0.04935114761839819,
          "idcg@12": 1.9985599212699101,
          "ndcg@12": 0.02503569091394125,
          "eligibility_recall_ceiling@12": 0.9032334049983015,
          "candidate_recall@100": 0.1042330469156068,
          "candidate_recall_ceiling@12|100": 0.1042330469156068,
          "candidate_recall@200": 0.13590872361785833,
          "candidate_recall_ceiling@12|200": 0.13590872361785833,
          "long_tail_recall@12": 0.017717468979406223,
          "map@12": 0.015394799891659056,
          "users": 4930,
          "long_tail_users": 3665
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 22293,
        "tail_articles": 20063,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.6494313749717548,
      "evaluate_seconds": 1.1056086670141667,
      "shuffle_map@12": 0.0030811559191443565,
      "shuffle_delta": -0.008866760973898847,
      "process_peak_rss_bytes": 465354752
    },
    "hybrid": {
      "aggregate": {
        "precision@12": 0.007423245614035088,
        "recall@12": 0.03992222941532152,
        "dcg@12": 0.050985188872657024,
        "idcg@12": 2.007408413617429,
        "ndcg@12": 0.0295476308512228,
        "eligibility_recall_ceiling@12": 0.9064366543481748,
        "candidate_recall@100": 0.10462304457494252,
        "candidate_recall_ceiling@12|100": 0.10462304457494252,
        "candidate_recall@200": 0.14629944934487626,
        "candidate_recall_ceiling@12|200": 0.14629944934487626,
        "long_tail_recall@12": 0.021771277897602984,
        "map@12": 0.020945202845226343,
        "coverage@12": 0.5809895482887005,
        "evaluated_users": 7600,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5660
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.003651685393258427,
          "recall@12": 0.014692321827153285,
          "dcg@12": 0.022611147692803212,
          "idcg@12": 2.0237466410605998,
          "ndcg@12": 0.010618718958362807,
          "eligibility_recall_ceiling@12": 0.9123512683162925,
          "candidate_recall@100": 0.07279671879693911,
          "candidate_recall_ceiling@12|100": 0.07279671879693911,
          "candidate_recall@200": 0.11416994842654035,
          "candidate_recall_ceiling@12|200": 0.11416994842654035,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0061106557498344545,
          "users": 2670,
          "long_tail_users": 1995
        },
        "returning": {
          "precision@12": 0.009465855307640297,
          "recall@12": 0.0535862970137818,
          "dcg@12": 0.06635206310190847,
          "idcg@12": 1.9985599212699101,
          "ndcg@12": 0.03979919165323825,
          "eligibility_recall_ceiling@12": 0.9032334049983015,
          "candidate_recall@100": 0.12185961451962185,
          "candidate_recall_ceiling@12|100": 0.12185961451962185,
          "candidate_recall@200": 0.16370021353391415,
          "candidate_recall_ceiling@12|200": 0.16370021353391415,
          "long_tail_recall@12": 0.03362221907242371,
          "map@12": 0.028979328756929452,
          "users": 4930,
          "long_tail_users": 3665
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 22293,
        "tail_articles": 20063,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 3.1040357910096645,
      "evaluate_seconds": 1.1369202089263126,
      "shuffle_map@12": 0.0034414301898324454,
      "shuffle_delta": -0.0175037726553939,
      "process_peak_rss_bytes": 465354752
    }
  },
  "paired_hybrid_minus_source": {
    "recent": {
      "ap@12": {
        "users": 7600,
        "baseline_mean": 0.006824266728554792,
        "new_mean": 0.020945202845226343,
        "absolute_improvement": 0.014120936116671548,
        "relative_improvement": 2.0692239442496128,
        "lower": 0.01160575814875392,
        "upper": 0.016771805281347984,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7600,
        "baseline_mean": 0.10674206189922361,
        "new_mean": 0.10462304457494252,
        "absolute_improvement": -0.0021190173242811136,
        "relative_improvement": -0.019851755592670692,
        "lower": -0.007860565199776296,
        "upper": 0.0040245158246050095,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7600,
        "baseline_mean": 0.1710436757507273,
        "new_mean": 0.14629944934487626,
        "absolute_improvement": -0.024744226405851014,
        "relative_improvement": -0.14466612867880793,
        "lower": -0.03131032978571704,
        "upper": -0.017918080708448587,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "decayed": {
      "ap@12": {
        "users": 7600,
        "baseline_mean": 0.007209616190158098,
        "new_mean": 0.020945202845226343,
        "absolute_improvement": 0.013735586655068242,
        "relative_improvement": 1.9051758502510572,
        "lower": 0.01133708358155983,
        "upper": 0.016229917005828206,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7600,
        "baseline_mean": 0.10749207712737353,
        "new_mean": 0.10462304457494252,
        "absolute_improvement": -0.002869032552431017,
        "relative_improvement": -0.02669064203709949,
        "lower": -0.00872050342053291,
        "upper": 0.0032261301035775235,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7600,
        "baseline_mean": 0.16970008090958452,
        "new_mean": 0.14629944934487626,
        "absolute_improvement": -0.023400631564708268,
        "relative_improvement": -0.13789405072338196,
        "lower": -0.029723547666849405,
        "upper": -0.016811414226454626,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "repeat": {
      "ap@12": {
        "users": 7600,
        "baseline_mean": 0.02210055241440131,
        "new_mean": 0.020945202845226343,
        "absolute_improvement": -0.0011553495691749708,
        "relative_improvement": -0.052276954327264424,
        "lower": -0.001999958426556972,
        "upper": -0.0003128881238603436,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7600,
        "baseline_mean": 0.09090947840967457,
        "new_mean": 0.10462304457494252,
        "absolute_improvement": 0.013713566165267933,
        "relative_improvement": 0.15084858482488595,
        "lower": 0.010054114957935536,
        "upper": 0.017423894447918167,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7600,
        "baseline_mean": 0.12066400445057118,
        "new_mean": 0.14629944934487626,
        "absolute_improvement": 0.025635444894305085,
        "relative_improvement": 0.21245312561134494,
        "lower": 0.021725152183848847,
        "upper": 0.029652888679450103,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cosine": {
      "ap@12": {
        "users": 7600,
        "baseline_mean": 0.007860319573907164,
        "new_mean": 0.020945202845226343,
        "absolute_improvement": 0.013084883271319176,
        "relative_improvement": 1.6646757359274915,
        "lower": 0.010695436810749373,
        "upper": 0.015507304590857597,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7600,
        "baseline_mean": 0.06535089736438687,
        "new_mean": 0.10462304457494252,
        "absolute_improvement": 0.039272147210555636,
        "relative_improvement": 0.6009427382699887,
        "lower": 0.035345642033961934,
        "upper": 0.043207579304224975,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7600,
        "baseline_mean": 0.10059801731875688,
        "new_mean": 0.14629944934487626,
        "absolute_improvement": 0.04570143202611937,
        "relative_improvement": 0.4542975422796744,
        "lower": 0.041476001131512806,
        "upper": 0.05023100461989917,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cooccurrence": {
      "ap@12": {
        "users": 7600,
        "baseline_mean": 0.011947916893043203,
        "new_mean": 0.020945202845226343,
        "absolute_improvement": 0.008997285952183137,
        "relative_improvement": 0.7530422275888025,
        "lower": 0.006686814555367099,
        "upper": 0.011571985482828888,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7600,
        "baseline_mean": 0.09150100805306181,
        "new_mean": 0.10462304457494252,
        "absolute_improvement": 0.013122036521880705,
        "relative_improvement": 0.14340865528247712,
        "lower": 0.009458520658031565,
        "upper": 0.01690867992522251,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7600,
        "baseline_mean": 0.1240354722257531,
        "new_mean": 0.14629944934487626,
        "absolute_improvement": 0.02226397711912316,
        "relative_improvement": 0.1794968545659357,
        "lower": 0.018513379861113486,
        "upper": 0.02599616341223773,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    }
  },
  "elapsed_seconds": 20.895392750040628,
  "process_peak_rss_bytes": 465354752
}
```

Decision: Development result only; no W12 outcomes accessed.

## R3 subset profile A W11 — 2026-12-10T01:44:06+05:30

Command: `python scripts/run_baselines.py --config configs/baselines.toml --mode subset`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "profile": "A",
  "label_week": 11,
  "subset": true,
  "artifact_key": "2ffcf4f7ba2492548e24e2160eaf6b1ddc11de7a037d94a69289a8f3129d6e61",
  "fit_identity": {
    "cutoff": "2020-09-09",
    "subset": true,
    "profile": {
      "recent_days": 7,
      "decay_half_life": 7.0,
      "repeat_strategy": "recency",
      "cosine_days": 56,
      "cooccurrence_days": 28,
      "cooccurrence_half_life": 7.0,
      "neighbours": 30,
      "block_size": 32,
      "max_block_nnz": 3000000,
      "priority": [
        "repeat",
        "cosine",
        "cooccurrence",
        "decayed",
        "recent"
      ],
      "quotas_12": [
        2,
        4,
        2,
        3,
        1
      ],
      "quotas_100": [
        10,
        40,
        25,
        20,
        5
      ],
      "quotas_200": [
        20,
        80,
        50,
        40,
        10
      ]
    },
    "history_sha256": "d307cc02dd6bf73e1eb021c2ba5e3748c3973dd3d4ba9092de5c4b3266d35ece",
    "code_sha256": "c3e412817ddefb53cfb2c3c0f76a52b4eed01c8ab5de17662041efd4b23eca1b"
  },
  "history_records": 288496,
  "evaluation_users": 7144,
  "eligible_articles": 23409,
  "cold_start_users": 2351,
  "fit_seconds": 2.652484582969919,
  "graphs": {
    "cosine": {
      "shape": [
        23409,
        23409
      ],
      "nnz": 470214,
      "payload_bytes": 5736208,
      "max_product_block_nnz": 10822,
      "worst_case_block_entries": 749088,
      "interaction_nnz": 200598,
      "interaction_shape": [
        44229,
        23409
      ]
    },
    "cooccurrence": {
      "shape": [
        23409,
        23409
      ],
      "nnz": 276230,
      "payload_bytes": 3408400,
      "max_product_block_nnz": 4822,
      "worst_case_block_entries": 749088,
      "interaction_nnz": 95273,
      "interaction_shape": [
        44229,
        23409
      ]
    }
  },
  "models": {
    "recent": {
      "aggregate": {
        "precision@12": 0.004339305711086225,
        "recall@12": 0.018895056393563984,
        "dcg@12": 0.023867997582871458,
        "idcg@12": 1.989534111742608,
        "ndcg@12": 0.011435254801850165,
        "eligibility_recall_ceiling@12": 0.9054688812278615,
        "candidate_recall@100": 0.09374913244682818,
        "candidate_recall_ceiling@12|100": 0.09374913244682818,
        "candidate_recall@200": 0.1573316582954083,
        "candidate_recall_ceiling@12|200": 0.1573316582954083,
        "long_tail_recall@12": 0.0,
        "map@12": 0.005940267286292452,
        "coverage@12": 0.0005126233499935922,
        "evaluated_users": 7144,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5133
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.004040833687792429,
          "recall@12": 0.018562620918001604,
          "dcg@12": 0.022066759506658165,
          "idcg@12": 1.9918090157166701,
          "ndcg@12": 0.011258635308950665,
          "eligibility_recall_ceiling@12": 0.9092973086726946,
          "candidate_recall@100": 0.09348041638181002,
          "candidate_recall_ceiling@12|100": 0.09348041638181002,
          "candidate_recall@200": 0.16101803395476927,
          "candidate_recall_ceiling@12|200": 0.16101803395476927,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006046784713309596,
          "users": 2351,
          "long_tail_users": 1636
        },
        "returning": {
          "precision@12": 0.0044857083246401,
          "recall@12": 0.019058118317838373,
          "dcg@12": 0.024751517448754496,
          "idcg@12": 1.9884182554432086,
          "ndcg@12": 0.011521887897574499,
          "eligibility_recall_ceiling@12": 0.9035910108079153,
          "candidate_recall@100": 0.09388093955487276,
          "candidate_recall_ceiling@12|100": 0.09388093955487276,
          "candidate_recall@200": 0.15552346526908706,
          "candidate_recall_ceiling@12|200": 0.15552346526908706,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005888019743851955,
          "users": 4793,
          "long_tail_users": 3497
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 23409,
        "tail_articles": 21068,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.158308875048533,
      "evaluate_seconds": 1.0017157921101898,
      "shuffle_map@12": 0.005940267286292453,
      "shuffle_delta": 8.673617379884035e-19,
      "process_peak_rss_bytes": 548782080
    },
    "decayed": {
      "aggregate": {
        "precision@12": 0.004875886524822694,
        "recall@12": 0.02113027695510311,
        "dcg@12": 0.0260155151262561,
        "idcg@12": 1.989534111742608,
        "ndcg@12": 0.012540647243779806,
        "eligibility_recall_ceiling@12": 0.9054688812278615,
        "candidate_recall@100": 0.10053283867379899,
        "candidate_recall_ceiling@12|100": 0.10053283867379899,
        "candidate_recall@200": 0.15878499403993954,
        "candidate_recall_ceiling@12|200": 0.15878499403993954,
        "long_tail_recall@12": 0.0,
        "map@12": 0.006445547490259503,
        "coverage@12": 0.0005126233499935922,
        "evaluated_users": 7144,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5133
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.004997873245427478,
          "recall@12": 0.023156242004604404,
          "dcg@12": 0.026386933483785836,
          "idcg@12": 1.9918090157166701,
          "ndcg@12": 0.013107905875305288,
          "eligibility_recall_ceiling@12": 0.9092973086726946,
          "candidate_recall@100": 0.09786906067024666,
          "candidate_recall_ceiling@12|100": 0.09786906067024666,
          "candidate_recall@200": 0.16189829157339855,
          "candidate_recall_ceiling@12|200": 0.16189829157339855,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006483538119987149,
          "users": 2351,
          "long_tail_users": 1636
        },
        "returning": {
          "precision@12": 0.004816051185757006,
          "recall@12": 0.020136526938124694,
          "dcg@12": 0.025833331825911344,
          "idcg@12": 1.9884182554432086,
          "ndcg@12": 0.01226240292024206,
          "eligibility_recall_ceiling@12": 0.9035910108079153,
          "candidate_recall@100": 0.10183944040264348,
          "candidate_recall_ceiling@12|100": 0.10183944040264348,
          "candidate_recall@200": 0.15725789983982227,
          "candidate_recall_ceiling@12|200": 0.15725789983982227,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006426912820847925,
          "users": 4793,
          "long_tail_users": 3497
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 23409,
        "tail_articles": 21068,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.166080042021349,
      "evaluate_seconds": 1.0131537499837577,
      "shuffle_map@12": 0.006445547490259503,
      "shuffle_delta": 0.0,
      "process_peak_rss_bytes": 555270144
    },
    "repeat": {
      "aggregate": {
        "precision@12": 0.008573628219484883,
        "recall@12": 0.041251195637310424,
        "dcg@12": 0.05928993570576863,
        "idcg@12": 1.989534111742608,
        "ndcg@12": 0.03199651492073699,
        "eligibility_recall_ceiling@12": 0.9054688812278615,
        "candidate_recall@100": 0.09520575862542882,
        "candidate_recall_ceiling@12|100": 0.09520575862542882,
        "candidate_recall@200": 0.12626200922788328,
        "candidate_recall_ceiling@12|200": 0.12626200922788328,
        "long_tail_recall@12": 0.028324195448684055,
        "map@12": 0.02267663868342116,
        "coverage@12": 0.4750736896065616,
        "evaluated_users": 7144,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5133
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0033319154969516517,
          "recall@12": 0.011894453491896382,
          "dcg@12": 0.019356031942591872,
          "idcg@12": 1.9918090157166701,
          "ndcg@12": 0.00811049969893157,
          "eligibility_recall_ceiling@12": 0.9092973086726946,
          "candidate_recall@100": 0.07322770528665391,
          "candidate_recall_ceiling@12|100": 0.07322770528665391,
          "candidate_recall@200": 0.10618740828038499,
          "candidate_recall_ceiling@12|200": 0.10618740828038499,
          "long_tail_recall@12": 0.0,
          "map@12": 0.004043102336824866,
          "users": 2351,
          "long_tail_users": 1636
        },
        "returning": {
          "precision@12": 0.011144724946101952,
          "recall@12": 0.055650882844460105,
          "dcg@12": 0.07887779461401577,
          "idcg@12": 1.9884182554432086,
          "ndcg@12": 0.04371277233497954,
          "eligibility_recall_ceiling@12": 0.9035910108079153,
          "candidate_recall@100": 0.1059861474006134,
          "candidate_recall_ceiling@12|100": 0.1059861474006134,
          "candidate_recall@200": 0.1361087413012337,
          "candidate_recall_ceiling@12|200": 0.1361087413012337,
          "long_tail_recall@12": 0.041575091575091566,
          "map@12": 0.03181651849791059,
          "users": 4793,
          "long_tail_users": 3497
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 23409,
        "tail_articles": 21068,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.2125183750176802,
      "evaluate_seconds": 1.0473185409791768,
      "shuffle_map@12": 0.002311538343080493,
      "shuffle_delta": -0.020365100340340666,
      "process_peak_rss_bytes": 555270144
    },
    "cosine": {
      "aggregate": {
        "precision@12": 0.003826054497946995,
        "recall@12": 0.017514562334773456,
        "dcg@12": 0.022748126472435234,
        "idcg@12": 1.989534111742608,
        "ndcg@12": 0.011585384969127463,
        "eligibility_recall_ceiling@12": 0.9054688812278615,
        "candidate_recall@100": 0.06732492185333158,
        "candidate_recall_ceiling@12|100": 0.06732492185333158,
        "candidate_recall@200": 0.10273484636021418,
        "candidate_recall_ceiling@12|200": 0.10273484636021418,
        "long_tail_recall@12": 0.014903797092575588,
        "map@12": 0.006926485591470026,
        "coverage@12": 0.6724763979665941,
        "evaluated_users": 7144,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5133
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0033319154969516517,
          "recall@12": 0.011894453491896382,
          "dcg@12": 0.019356031942591872,
          "idcg@12": 1.9918090157166701,
          "ndcg@12": 0.00811049969893157,
          "eligibility_recall_ceiling@12": 0.9092973086726946,
          "candidate_recall@100": 0.07322770528665391,
          "candidate_recall_ceiling@12|100": 0.07322770528665391,
          "candidate_recall@200": 0.10618740828038499,
          "candidate_recall_ceiling@12|200": 0.10618740828038499,
          "long_tail_recall@12": 0.0,
          "map@12": 0.004043102336824866,
          "users": 2351,
          "long_tail_users": 1636
        },
        "returning": {
          "precision@12": 0.004068433131650323,
          "recall@12": 0.02027126500316569,
          "dcg@12": 0.024411972547891476,
          "idcg@12": 1.9884182554432086,
          "ndcg@12": 0.013289840481380863,
          "eligibility_recall_ceiling@12": 0.9035910108079153,
          "candidate_recall@100": 0.06442956532261161,
          "candidate_recall_ceiling@12|100": 0.06442956532261161,
          "candidate_recall@200": 0.10104134060717401,
          "candidate_recall_ceiling@12|200": 0.10104134060717401,
          "long_tail_recall@12": 0.021876234050955245,
          "map@12": 0.008340805230875572,
          "users": 4793,
          "long_tail_users": 3497
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 23409,
        "tail_articles": 21068,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.6638302910141647,
      "evaluate_seconds": 1.0709222499281168,
      "shuffle_map@12": 0.001325334481275364,
      "shuffle_delta": -0.005601151110194662,
      "process_peak_rss_bytes": 555270144
    },
    "cooccurrence": {
      "aggregate": {
        "precision@12": 0.006753919372900336,
        "recall@12": 0.028590658048879718,
        "dcg@12": 0.03857792095530607,
        "idcg@12": 1.989534111742608,
        "ndcg@12": 0.018295041798923842,
        "eligibility_recall_ceiling@12": 0.9054688812278615,
        "candidate_recall@100": 0.09609783450143489,
        "candidate_recall_ceiling@12|100": 0.09609783450143489,
        "candidate_recall@200": 0.1298508077657926,
        "candidate_recall_ceiling@12|200": 0.1298508077657926,
        "long_tail_recall@12": 0.009100080710250202,
        "map@12": 0.010246681485821101,
        "coverage@12": 0.2524242812593447,
        "evaluated_users": 7144,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5133
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0033319154969516517,
          "recall@12": 0.011894453491896382,
          "dcg@12": 0.019356031942591872,
          "idcg@12": 1.9918090157166701,
          "ndcg@12": 0.00811049969893157,
          "eligibility_recall_ceiling@12": 0.9092973086726946,
          "candidate_recall@100": 0.07322770528665391,
          "candidate_recall_ceiling@12|100": 0.07322770528665391,
          "candidate_recall@200": 0.10618740828038499,
          "candidate_recall_ceiling@12|200": 0.10618740828038499,
          "long_tail_recall@12": 0.0,
          "map@12": 0.004043102336824866,
          "users": 2351,
          "long_tail_users": 1636
        },
        "returning": {
          "precision@12": 0.008432436191668405,
          "recall@12": 0.03678026307985569,
          "dcg@12": 0.04800639186473462,
          "idcg@12": 1.9884182554432086,
          "ndcg@12": 0.02329063088239595,
          "eligibility_recall_ceiling@12": 0.9035910108079153,
          "candidate_recall@100": 0.10731579272883944,
          "candidate_recall_ceiling@12|100": 0.10731579272883944,
          "candidate_recall@200": 0.1414578706053906,
          "candidate_recall_ceiling@12|200": 0.1414578706053906,
          "long_tail_recall@12": 0.013357367539523674,
          "map@12": 0.013289580417448509,
          "users": 4793,
          "long_tail_users": 3497
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 23409,
        "tail_articles": 21068,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.4999223749618977,
      "evaluate_seconds": 1.0614715409465134,
      "shuffle_map@12": 0.0026039982031606703,
      "shuffle_delta": -0.007642683282660431,
      "process_peak_rss_bytes": 555270144
    },
    "hybrid": {
      "aggregate": {
        "precision@12": 0.008107036207540125,
        "recall@12": 0.04175163424071176,
        "dcg@12": 0.05562860654578047,
        "idcg@12": 1.989534111742608,
        "ndcg@12": 0.03122825821719725,
        "eligibility_recall_ceiling@12": 0.9054688812278615,
        "candidate_recall@100": 0.10695224386165046,
        "candidate_recall_ceiling@12|100": 0.10695224386165046,
        "candidate_recall@200": 0.14932575154539482,
        "candidate_recall_ceiling@12|200": 0.14932575154539482,
        "long_tail_recall@12": 0.022220830666184264,
        "map@12": 0.021904040844085437,
        "coverage@12": 0.5456448374556795,
        "evaluated_users": 7144,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5133
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.004572522330923011,
          "recall@12": 0.019585850544203687,
          "dcg@12": 0.024922068940702112,
          "idcg@12": 1.9918090157166701,
          "ndcg@12": 0.01200596220665915,
          "eligibility_recall_ceiling@12": 0.9092973086726946,
          "candidate_recall@100": 0.07324860928458897,
          "candidate_recall_ceiling@12|100": 0.07324860928458897,
          "candidate_recall@200": 0.11538661802191715,
          "candidate_recall_ceiling@12|200": 0.11538661802191715,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0061748582521657805,
          "users": 2351,
          "long_tail_users": 1636
        },
        "returning": {
          "precision@12": 0.0098407399680089,
          "recall@12": 0.05262410606847944,
          "dcg@12": 0.0706903778601012,
          "idcg@12": 1.9884182554432086,
          "ndcg@12": 0.040656928761903084,
          "eligibility_recall_ceiling@12": 0.9035910108079153,
          "candidate_recall@100": 0.12348411218851706,
          "candidate_recall_ceiling@12|100": 0.12348411218851706,
          "candidate_recall@200": 0.16597313375146538,
          "candidate_recall_ceiling@12|200": 0.16597313375146538,
          "long_tail_recall@12": 0.03261639228181979,
          "map@12": 0.02961931484233353,
          "users": 4793,
          "long_tail_users": 3497
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 23409,
        "tail_articles": 21068,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 2.8601764170452952,
      "evaluate_seconds": 1.0916203749366105,
      "shuffle_map@12": 0.0037909606180182892,
      "shuffle_delta": -0.018113080226067148,
      "process_peak_rss_bytes": 555270144
    }
  },
  "paired_hybrid_minus_source": {
    "recent": {
      "ap@12": {
        "users": 7144,
        "baseline_mean": 0.005940267286292452,
        "new_mean": 0.021904040844085437,
        "absolute_improvement": 0.015963773557792986,
        "relative_improvement": 2.687383039923206,
        "lower": 0.013243799171964719,
        "upper": 0.018605063772248846,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7144,
        "baseline_mean": 0.09374913244682818,
        "new_mean": 0.10695224386165046,
        "absolute_improvement": 0.01320311141482228,
        "relative_improvement": 0.140834491693144,
        "lower": 0.007172549688308899,
        "upper": 0.018972009498230774,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7144,
        "baseline_mean": 0.1573316582954083,
        "new_mean": 0.14932575154539482,
        "absolute_improvement": -0.00800590675001345,
        "relative_improvement": -0.050885542278982655,
        "lower": -0.015014939916338229,
        "upper": -0.0014047838258194512,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "decayed": {
      "ap@12": {
        "users": 7144,
        "baseline_mean": 0.006445547490259503,
        "new_mean": 0.021904040844085437,
        "absolute_improvement": 0.015458493353825934,
        "relative_improvement": 2.3983212251847923,
        "lower": 0.012773222922890539,
        "upper": 0.018122578163568062,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7144,
        "baseline_mean": 0.10053283867379899,
        "new_mean": 0.10695224386165046,
        "absolute_improvement": 0.006419405187851462,
        "relative_improvement": 0.06385381406249396,
        "lower": 0.0008961313648777084,
        "upper": 0.011988153251108616,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7144,
        "baseline_mean": 0.15878499403993954,
        "new_mean": 0.14932575154539482,
        "absolute_improvement": -0.009459242494544695,
        "relative_improvement": -0.059572647602741294,
        "lower": -0.0158441295834009,
        "upper": -0.0030924674126283852,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "repeat": {
      "ap@12": {
        "users": 7144,
        "baseline_mean": 0.02267663868342116,
        "new_mean": 0.021904040844085437,
        "absolute_improvement": -0.0007725978393357218,
        "relative_improvement": -0.034070209880821815,
        "lower": -0.0016779484538071005,
        "upper": 0.00022824324703912127,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7144,
        "baseline_mean": 0.09520575862542882,
        "new_mean": 0.10695224386165046,
        "absolute_improvement": 0.011746485236221646,
        "relative_improvement": 0.1233799867341663,
        "lower": 0.008323298184487054,
        "upper": 0.015403401149394596,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7144,
        "baseline_mean": 0.12626200922788328,
        "new_mean": 0.14932575154539482,
        "absolute_improvement": 0.02306374231751154,
        "relative_improvement": 0.1826657318266263,
        "lower": 0.01907688138958467,
        "upper": 0.02716335695492135,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cosine": {
      "ap@12": {
        "users": 7144,
        "baseline_mean": 0.006926485591470026,
        "new_mean": 0.021904040844085437,
        "absolute_improvement": 0.014977555252615408,
        "relative_improvement": 2.162359981093483,
        "lower": 0.012540012723896113,
        "upper": 0.017508538619340788,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7144,
        "baseline_mean": 0.06732492185333158,
        "new_mean": 0.10695224386165046,
        "absolute_improvement": 0.03962732200831888,
        "relative_improvement": 0.5885981137066544,
        "lower": 0.03540570522083614,
        "upper": 0.0436748047794577,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7144,
        "baseline_mean": 0.10273484636021418,
        "new_mean": 0.14932575154539482,
        "absolute_improvement": 0.04659090518518064,
        "relative_improvement": 0.4535063499469422,
        "lower": 0.04230241973931362,
        "upper": 0.05088154573614407,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cooccurrence": {
      "ap@12": {
        "users": 7144,
        "baseline_mean": 0.010246681485821101,
        "new_mean": 0.021904040844085437,
        "absolute_improvement": 0.011657359358264336,
        "relative_improvement": 1.1376716817435253,
        "lower": 0.009015824041193514,
        "upper": 0.01438815883272901,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7144,
        "baseline_mean": 0.09609783450143489,
        "new_mean": 0.10695224386165046,
        "absolute_improvement": 0.010854409360215566,
        "relative_improvement": 0.11295165407763162,
        "lower": 0.007146328518595768,
        "upper": 0.014479260720569853,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7144,
        "baseline_mean": 0.1298508077657926,
        "new_mean": 0.14932575154539482,
        "absolute_improvement": 0.019474943779602228,
        "relative_improvement": 0.14997938106575745,
        "lower": 0.015414276885959213,
        "upper": 0.02363190043132208,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    }
  },
  "elapsed_seconds": 19.794553666957654,
  "process_peak_rss_bytes": 555270144
}
```

Decision: Development result only; no W12 outcomes accessed.

## R3 subset profile B W9 — 2026-12-10T01:44:29+05:30

Command: `python scripts/run_baselines.py --config configs/baselines.toml --mode subset`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "profile": "B",
  "label_week": 9,
  "subset": true,
  "artifact_key": "387fc592aec205bfb04e2fc108a8e7f52250c43418a7d5778a1575dd67d387c0",
  "fit_identity": {
    "cutoff": "2020-08-26",
    "subset": true,
    "profile": {
      "recent_days": 14,
      "decay_half_life": 14.0,
      "repeat_strategy": "frequency",
      "cosine_days": 77,
      "cooccurrence_days": 42,
      "cooccurrence_half_life": 14.0,
      "neighbours": 60,
      "block_size": 32,
      "max_block_nnz": 3000000,
      "priority": [
        "cosine",
        "cooccurrence",
        "repeat",
        "decayed",
        "recent"
      ],
      "quotas_12": [
        5,
        3,
        1,
        2,
        1
      ],
      "quotas_100": [
        45,
        30,
        5,
        15,
        5
      ],
      "quotas_200": [
        90,
        60,
        10,
        30,
        10
      ]
    },
    "history_sha256": "b0dd37a72ee2f33c64119313c923a5c568c7bfa8247dfc03d5d17bd0dfd14da2",
    "code_sha256": "c3e412817ddefb53cfb2c3c0f76a52b4eed01c8ab5de17662041efd4b23eca1b"
  },
  "history_records": 233690,
  "evaluation_users": 7982,
  "eligible_articles": 21168,
  "cold_start_users": 3028,
  "fit_seconds": 2.3698658749926835,
  "graphs": {
    "cosine": {
      "shape": [
        21168,
        21168
      ],
      "nnz": 768245,
      "payload_bytes": 9303616,
      "max_product_block_nnz": 12310,
      "worst_case_block_entries": 677376,
      "interaction_nnz": 207409,
      "interaction_shape": [
        38531,
        21168
      ]
    },
    "cooccurrence": {
      "shape": [
        21168,
        21168
      ],
      "nnz": 609574,
      "payload_bytes": 7399564,
      "max_product_block_nnz": 7636,
      "worst_case_block_entries": 677376,
      "interaction_nnz": 152435,
      "interaction_shape": [
        38531,
        21168
      ]
    }
  },
  "models": {
    "recent": {
      "aggregate": {
        "precision@12": 0.004374425791363902,
        "recall@12": 0.020202909762127866,
        "dcg@12": 0.023618783966508048,
        "idcg@12": 2.0092733095181896,
        "ndcg@12": 0.011654158393860196,
        "eligibility_recall_ceiling@12": 0.9120136144872587,
        "candidate_recall@100": 0.09930788570608945,
        "candidate_recall_ceiling@12|100": 0.09930788570608945,
        "candidate_recall@200": 0.15288981917239391,
        "candidate_recall_ceiling@12|200": 0.15288981917239391,
        "long_tail_recall@12": 0.0,
        "map@12": 0.00594091521296035,
        "coverage@12": 0.0005668934240362812,
        "evaluated_users": 7982,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 6045
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0044308674592690445,
          "recall@12": 0.020855737399855044,
          "dcg@12": 0.02361920877746013,
          "idcg@12": 2.0143620592328824,
          "ndcg@12": 0.011812249165765435,
          "eligibility_recall_ceiling@12": 0.9150131909551092,
          "candidate_recall@100": 0.10125416733097473,
          "candidate_recall_ceiling@12|100": 0.10125416733097473,
          "candidate_recall@200": 0.14989160897790776,
          "candidate_recall_ceiling@12|200": 0.14989160897790776,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006084934414100295,
          "users": 3028,
          "long_tail_users": 2278
        },
        "returning": {
          "precision@12": 0.004339927331449334,
          "recall@12": 0.019803886329136763,
          "dcg@12": 0.02361852431217561,
          "idcg@12": 2.006162947359108,
          "ndcg@12": 0.011557529637838989,
          "eligibility_recall_ceiling@12": 0.9101802035981486,
          "candidate_recall@100": 0.09811827311825083,
          "candidate_recall_ceiling@12|100": 0.09811827311825083,
          "candidate_recall@200": 0.1547223949634525,
          "candidate_recall_ceiling@12|200": 0.1547223949634525,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005852887328210299,
          "users": 4954,
          "long_tail_users": 3767
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 21168,
        "tail_articles": 19051,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.3212711659725755,
      "evaluate_seconds": 1.101142083061859,
      "shuffle_map@12": 0.0059409152129603505,
      "shuffle_delta": 8.673617379884035e-19,
      "process_peak_rss_bytes": 555270144
    },
    "decayed": {
      "aggregate": {
        "precision@12": 0.003998580138645285,
        "recall@12": 0.017206225393293657,
        "dcg@12": 0.022983597383629085,
        "idcg@12": 2.0092733095181896,
        "ndcg@12": 0.010971012367350808,
        "eligibility_recall_ceiling@12": 0.9120136144872587,
        "candidate_recall@100": 0.0843040634550428,
        "candidate_recall_ceiling@12|100": 0.0843040634550428,
        "candidate_recall@200": 0.12753732929130152,
        "candidate_recall_ceiling@12|200": 0.12753732929130152,
        "long_tail_recall@12": 0.0,
        "map@12": 0.005870013666570734,
        "coverage@12": 0.0005668934240362812,
        "evaluated_users": 7982,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 6045
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.004375825627476883,
          "recall@12": 0.01919530179933086,
          "dcg@12": 0.02430518226783094,
          "idcg@12": 2.0143620592328824,
          "ndcg@12": 0.011721287665237603,
          "eligibility_recall_ceiling@12": 0.9150131909551092,
          "candidate_recall@100": 0.08943705097994936,
          "candidate_recall_ceiling@12|100": 0.08943705097994936,
          "candidate_recall@200": 0.12996509485813645,
          "candidate_recall_ceiling@12|200": 0.12996509485813645,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006169026438087174,
          "users": 3028,
          "long_tail_users": 2278
        },
        "returning": {
          "precision@12": 0.0037679989234288783,
          "recall@12": 0.015990455640067854,
          "dcg@12": 0.022175813970354317,
          "idcg@12": 2.006162947359108,
          "ndcg@12": 0.010512426658428478,
          "eligibility_recall_ceiling@12": 0.9101802035981486,
          "candidate_recall@100": 0.08116666211765543,
          "candidate_recall_ceiling@12|100": 0.08116666211765543,
          "candidate_recall@200": 0.12605342252174634,
          "candidate_recall_ceiling@12|200": 0.12605342252174634,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0056872501073959685,
          "users": 4954,
          "long_tail_users": 3767
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 21168,
        "tail_articles": 19051,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.3501015841029584,
      "evaluate_seconds": 1.0966315830592066,
      "shuffle_map@12": 0.005870013666570733,
      "shuffle_delta": -8.673617379884035e-19,
      "process_peak_rss_bytes": 555270144
    },
    "repeat": {
      "aggregate": {
        "precision@12": 0.007443831955232605,
        "recall@12": 0.036029653652577286,
        "dcg@12": 0.04880268884047231,
        "idcg@12": 2.0092733095181896,
        "ndcg@12": 0.026128759302082534,
        "eligibility_recall_ceiling@12": 0.9120136144872587,
        "candidate_recall@100": 0.07619984013722844,
        "candidate_recall_ceiling@12|100": 0.07619984013722844,
        "candidate_recall@200": 0.10319018836650205,
        "candidate_recall_ceiling@12|200": 0.10319018836650205,
        "long_tail_recall@12": 0.0189520634681925,
        "map@12": 0.017512777348262846,
        "coverage@12": 0.4953231292517007,
        "evaluated_users": 7982,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 6045
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.003550198150594452,
          "recall@12": 0.015846125472941855,
          "dcg@12": 0.02171162493701653,
          "idcg@12": 2.0143620592328824,
          "ndcg@12": 0.01020668140129542,
          "eligibility_recall_ceiling@12": 0.9150131909551092,
          "candidate_recall@100": 0.058508249950033245,
          "candidate_recall_ceiling@12|100": 0.058508249950033245,
          "candidate_recall@200": 0.08493034156707006,
          "candidate_recall_ceiling@12|200": 0.08493034156707006,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005359420551909701,
          "users": 3028,
          "long_tail_users": 2278
        },
        "returning": {
          "precision@12": 0.009823711478939578,
          "recall@12": 0.04836629542244731,
          "dcg@12": 0.06536137707213645,
          "idcg@12": 2.006162947359108,
          "ndcg@12": 0.03586070356602752,
          "eligibility_recall_ceiling@12": 0.9101802035981486,
          "candidate_recall@100": 0.0870133514587519,
          "candidate_recall_ceiling@12|100": 0.0870133514587519,
          "candidate_recall@200": 0.11435103134362759,
          "candidate_recall_ceiling@12|200": 0.11435103134362759,
          "long_tail_recall@12": 0.030412854702740556,
          "map@12": 0.024941191635577602,
          "users": 4954,
          "long_tail_users": 3767
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 21168,
        "tail_articles": 19051,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.4587049579713494,
      "evaluate_seconds": 1.138908875058405,
      "shuffle_map@12": 0.0029209892383346915,
      "shuffle_delta": -0.014591788109928155,
      "process_peak_rss_bytes": 555270144
    },
    "cosine": {
      "aggregate": {
        "precision@12": 0.004071661237785016,
        "recall@12": 0.018820151613698124,
        "dcg@12": 0.02406321135151711,
        "idcg@12": 2.0092733095181896,
        "ndcg@12": 0.01205608350395268,
        "eligibility_recall_ceiling@12": 0.9120136144872587,
        "candidate_recall@100": 0.05440363698515942,
        "candidate_recall_ceiling@12|100": 0.05440363698515942,
        "candidate_recall@200": 0.08070696773304926,
        "candidate_recall_ceiling@12|200": 0.08070696773304926,
        "long_tail_recall@12": 0.014683876458070006,
        "map@12": 0.006990495969526914,
        "coverage@12": 0.7935090702947846,
        "evaluated_users": 7982,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 6045
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.003550198150594452,
          "recall@12": 0.015846125472941855,
          "dcg@12": 0.02171162493701653,
          "idcg@12": 2.0143620592328824,
          "ndcg@12": 0.01020668140129542,
          "eligibility_recall_ceiling@12": 0.9150131909551092,
          "candidate_recall@100": 0.058508249950033245,
          "candidate_recall_ceiling@12|100": 0.058508249950033245,
          "candidate_recall@200": 0.08493034156707006,
          "candidate_recall_ceiling@12|200": 0.08493034156707006,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005359420551909701,
          "users": 3028,
          "long_tail_users": 2278
        },
        "returning": {
          "precision@12": 0.004390391602745256,
          "recall@12": 0.02063794554874253,
          "dcg@12": 0.025500555651700348,
          "idcg@12": 2.006162947359108,
          "ndcg@12": 0.013186481074975328,
          "eligibility_recall_ceiling@12": 0.9101802035981486,
          "candidate_recall@100": 0.05189480209262047,
          "candidate_recall_ceiling@12|100": 0.05189480209262047,
          "candidate_recall@200": 0.07812554343562998,
          "candidate_recall_ceiling@12|200": 0.07812554343562998,
          "long_tail_recall@12": 0.023563587254853514,
          "map@12": 0.007987447193698276,
          "users": 4954,
          "long_tail_users": 3767
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 21168,
        "tail_articles": 19051,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.9686289170058444,
      "evaluate_seconds": 1.2169284579576924,
      "shuffle_map@12": 0.0019405431434458323,
      "shuffle_delta": -0.005049952826081082,
      "process_peak_rss_bytes": 555270144
    },
    "cooccurrence": {
      "aggregate": {
        "precision@12": 0.006305854840056794,
        "recall@12": 0.027634207637429863,
        "dcg@12": 0.03841356398988838,
        "idcg@12": 2.0092733095181896,
        "ndcg@12": 0.018394982123800474,
        "eligibility_recall_ceiling@12": 0.9120136144872587,
        "candidate_recall@100": 0.07673152597631855,
        "candidate_recall_ceiling@12|100": 0.07673152597631855,
        "candidate_recall@200": 0.10593720462482444,
        "candidate_recall_ceiling@12|200": 0.10593720462482444,
        "long_tail_recall@12": 0.00993596009725042,
        "map@12": 0.010662640627401368,
        "coverage@12": 0.34906462585034015,
        "evaluated_users": 7982,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 6045
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.003550198150594452,
          "recall@12": 0.015846125472941855,
          "dcg@12": 0.02171162493701653,
          "idcg@12": 2.0143620592328824,
          "ndcg@12": 0.01020668140129542,
          "eligibility_recall_ceiling@12": 0.9150131909551092,
          "candidate_recall@100": 0.058508249950033245,
          "candidate_recall_ceiling@12|100": 0.058508249950033245,
          "candidate_recall@200": 0.08493034156707006,
          "candidate_recall_ceiling@12|200": 0.08493034156707006,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005359420551909701,
          "users": 3028,
          "long_tail_users": 2278
        },
        "returning": {
          "precision@12": 0.00799017628852106,
          "recall@12": 0.03483935757567566,
          "dcg@12": 0.04862217752482903,
          "idcg@12": 2.006162947359108,
          "ndcg@12": 0.02339986193561826,
          "eligibility_recall_ceiling@12": 0.9101802035981486,
          "candidate_recall@100": 0.08787001604648242,
          "candidate_recall_ceiling@12|100": 0.08787001604648242,
          "candidate_recall@200": 0.1187770878179775,
          "candidate_recall_ceiling@12|200": 0.1187770878179775,
          "long_tail_recall@12": 0.015944486006869863,
          "map@12": 0.013904092058283237,
          "users": 4954,
          "long_tail_users": 3767
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 21168,
        "tail_articles": 19051,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.949448790983297,
      "evaluate_seconds": 1.1699361660284922,
      "shuffle_map@12": 0.0030989745047816457,
      "shuffle_delta": -0.007563666122619722,
      "process_peak_rss_bytes": 555270144
    },
    "hybrid": {
      "aggregate": {
        "precision@12": 0.0065564186085358715,
        "recall@12": 0.03196185260843993,
        "dcg@12": 0.03320150242106064,
        "idcg@12": 2.0092733095181896,
        "ndcg@12": 0.01720490645631987,
        "eligibility_recall_ceiling@12": 0.9120136144872587,
        "candidate_recall@100": 0.08880971020250428,
        "candidate_recall_ceiling@12|100": 0.08880971020250428,
        "candidate_recall@200": 0.1256618459630982,
        "candidate_recall_ceiling@12|200": 0.1256618459630982,
        "long_tail_recall@12": 0.014998442417797258,
        "map@12": 0.008886871816189716,
        "coverage@12": 0.6670918367346939,
        "evaluated_users": 7982,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 6045
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0037153236459709377,
          "recall@12": 0.016883401898263192,
          "dcg@12": 0.021252574071774735,
          "idcg@12": 2.0143620592328824,
          "ndcg@12": 0.010456755922372442,
          "eligibility_recall_ceiling@12": 0.9150131909551092,
          "candidate_recall@100": 0.0651274233789821,
          "candidate_recall_ceiling@12|100": 0.0651274233789821,
          "candidate_recall@200": 0.1018686278029416,
          "candidate_recall_ceiling@12|200": 0.1018686278029416,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005598398301227451,
          "users": 3028,
          "long_tail_users": 2278
        },
        "returning": {
          "precision@12": 0.008292961916296594,
          "recall@12": 0.04117815231583096,
          "dcg@12": 0.040504965287761825,
          "idcg@12": 2.006162947359108,
          "ndcg@12": 0.021329532983730613,
          "eligibility_recall_ceiling@12": 0.9101802035981486,
          "candidate_recall@100": 0.1032848746154282,
          "candidate_recall_ceiling@12|100": 0.1032848746154282,
          "candidate_recall@200": 0.14020481418856334,
          "candidate_recall_ceiling@12|200": 0.14020481418856334,
          "long_tail_recall@12": 0.024068379191819596,
          "map@12": 0.010896863298488008,
          "users": 4954,
          "long_tail_users": 3767
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 21168,
        "tail_articles": 19051,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 3.541772083961405,
      "evaluate_seconds": 1.7520402079680935,
      "shuffle_map@12": 0.002468643738420378,
      "shuffle_delta": -0.006418228077769338,
      "process_peak_rss_bytes": 555270144
    }
  },
  "paired_hybrid_minus_source": {
    "recent": {
      "ap@12": {
        "users": 7982,
        "baseline_mean": 0.00594091521296035,
        "new_mean": 0.008886871816189716,
        "absolute_improvement": 0.0029459566032293658,
        "relative_improvement": 0.4958758874058059,
        "lower": 0.0016527973325369406,
        "upper": 0.004277593427636567,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7982,
        "baseline_mean": 0.09930788570608945,
        "new_mean": 0.08880971020250428,
        "absolute_improvement": -0.010498175503585188,
        "relative_improvement": -0.10571341267556007,
        "lower": -0.01613288804385953,
        "upper": -0.005086281513077786,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7982,
        "baseline_mean": 0.15288981917239391,
        "new_mean": 0.1256618459630982,
        "absolute_improvement": -0.027227973209295715,
        "relative_improvement": -0.17808885743133937,
        "lower": -0.033280153606887394,
        "upper": -0.02121127239654182,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "decayed": {
      "ap@12": {
        "users": 7982,
        "baseline_mean": 0.005870013666570734,
        "new_mean": 0.008886871816189716,
        "absolute_improvement": 0.0030168581496189824,
        "relative_improvement": 0.5139439737252661,
        "lower": 0.0017518458242105689,
        "upper": 0.004330960688429519,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7982,
        "baseline_mean": 0.0843040634550428,
        "new_mean": 0.08880971020250428,
        "absolute_improvement": 0.004505646747461469,
        "relative_improvement": 0.05344519069195538,
        "lower": -0.0002857180670082406,
        "upper": 0.009110080903302353,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7982,
        "baseline_mean": 0.12753732929130152,
        "new_mean": 0.1256618459630982,
        "absolute_improvement": -0.0018754833282032953,
        "relative_improvement": -0.014705367743114641,
        "lower": -0.0069774134361780945,
        "upper": 0.0030378672945205374,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "repeat": {
      "ap@12": {
        "users": 7982,
        "baseline_mean": 0.017512777348262846,
        "new_mean": 0.008886871816189716,
        "absolute_improvement": -0.00862590553207313,
        "relative_improvement": -0.4925492604934399,
        "lower": -0.010589434863600658,
        "upper": -0.006865277635564445,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7982,
        "baseline_mean": 0.07619984013722844,
        "new_mean": 0.08880971020250428,
        "absolute_improvement": 0.012609870065275811,
        "relative_improvement": 0.16548420629973332,
        "lower": 0.00956400032544263,
        "upper": 0.01575635273720118,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7982,
        "baseline_mean": 0.10319018836650205,
        "new_mean": 0.1256618459630982,
        "absolute_improvement": 0.022471657596596174,
        "relative_improvement": 0.21776932431582807,
        "lower": 0.018425191795325844,
        "upper": 0.026565980318548746,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cosine": {
      "ap@12": {
        "users": 7982,
        "baseline_mean": 0.006990495969526914,
        "new_mean": 0.008886871816189716,
        "absolute_improvement": 0.0018963758466628016,
        "relative_improvement": 0.27127915600402525,
        "lower": 0.0012536697377005855,
        "upper": 0.0025999944355211344,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7982,
        "baseline_mean": 0.05440363698515942,
        "new_mean": 0.08880971020250428,
        "absolute_improvement": 0.034406073217344846,
        "relative_improvement": 0.6324222997578335,
        "lower": 0.03107385320178135,
        "upper": 0.037891090438219234,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7982,
        "baseline_mean": 0.08070696773304926,
        "new_mean": 0.1256618459630982,
        "absolute_improvement": 0.04495487823004896,
        "relative_improvement": 0.5570135948948566,
        "lower": 0.040792649643247005,
        "upper": 0.0489625229785774,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cooccurrence": {
      "ap@12": {
        "users": 7982,
        "baseline_mean": 0.010662640627401368,
        "new_mean": 0.008886871816189716,
        "absolute_improvement": -0.0017757688112116528,
        "relative_improvement": -0.16654118555287295,
        "lower": -0.0030469170236406933,
        "upper": -0.0005039155092232104,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7982,
        "baseline_mean": 0.07673152597631855,
        "new_mean": 0.08880971020250428,
        "absolute_improvement": 0.012078184226185725,
        "relative_improvement": 0.15740836732366542,
        "lower": 0.009165913545732462,
        "upper": 0.01517809318593945,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7982,
        "baseline_mean": 0.10593720462482444,
        "new_mean": 0.1256618459630982,
        "absolute_improvement": 0.019724641338273778,
        "relative_improvement": 0.1861918238085326,
        "lower": 0.015913229716017184,
        "upper": 0.02325839233724797,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    }
  },
  "elapsed_seconds": 23.011365749989636,
  "process_peak_rss_bytes": 555270144
}
```

Decision: Development result only; no W12 outcomes accessed.

## R3 subset profile B W10 — 2026-12-10T01:44:52+05:30

Command: `python scripts/run_baselines.py --config configs/baselines.toml --mode subset`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "profile": "B",
  "label_week": 10,
  "subset": true,
  "artifact_key": "40687c2c4f4aad095f9dceee928225f558e035cfa277b1a15950c42f6cc55e15",
  "fit_identity": {
    "cutoff": "2020-09-02",
    "subset": true,
    "profile": {
      "recent_days": 14,
      "decay_half_life": 14.0,
      "repeat_strategy": "frequency",
      "cosine_days": 77,
      "cooccurrence_days": 42,
      "cooccurrence_half_life": 14.0,
      "neighbours": 60,
      "block_size": 32,
      "max_block_nnz": 3000000,
      "priority": [
        "cosine",
        "cooccurrence",
        "repeat",
        "decayed",
        "recent"
      ],
      "quotas_12": [
        5,
        3,
        1,
        2,
        1
      ],
      "quotas_100": [
        45,
        30,
        5,
        15,
        5
      ],
      "quotas_200": [
        90,
        60,
        10,
        30,
        10
      ]
    },
    "history_sha256": "d82800ce66120ef70d96a95bbddae93c30baa3c2f33e5efe9cdf21ad599227b9",
    "code_sha256": "c3e412817ddefb53cfb2c3c0f76a52b4eed01c8ab5de17662041efd4b23eca1b"
  },
  "history_records": 261814,
  "evaluation_users": 7600,
  "eligible_articles": 22293,
  "cold_start_users": 2670,
  "fit_seconds": 3.7542447089217603,
  "graphs": {
    "cosine": {
      "shape": [
        22293,
        22293
      ],
      "nnz": 837589,
      "payload_bytes": 10140244,
      "max_product_block_nnz": 12660,
      "worst_case_block_entries": 713376,
      "interaction_nnz": 232088,
      "interaction_shape": [
        41559,
        22293
      ]
    },
    "cooccurrence": {
      "shape": [
        22293,
        22293
      ],
      "nnz": 611109,
      "payload_bytes": 7422484,
      "max_product_block_nnz": 6346,
      "worst_case_block_entries": 713376,
      "interaction_nnz": 152353,
      "interaction_shape": [
        41559,
        22293
      ]
    }
  },
  "models": {
    "recent": {
      "aggregate": {
        "precision@12": 0.005098684210526316,
        "recall@12": 0.021918442879721802,
        "dcg@12": 0.028361621085467505,
        "idcg@12": 2.007408413617429,
        "ndcg@12": 0.013490759003920565,
        "eligibility_recall_ceiling@12": 0.9064366543481748,
        "candidate_recall@100": 0.10661156989595684,
        "candidate_recall_ceiling@12|100": 0.10661156989595684,
        "candidate_recall@200": 0.16829484756578691,
        "candidate_recall_ceiling@12|200": 0.16829484756578691,
        "long_tail_recall@12": 0.0,
        "map@12": 0.007085270631710951,
        "coverage@12": 0.0005382855604898399,
        "evaluated_users": 7600,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5660
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.004900124843945068,
          "recall@12": 0.019953345655592845,
          "dcg@12": 0.02736215620623248,
          "idcg@12": 2.0237466410605998,
          "ndcg@12": 0.012827531555148134,
          "eligibility_recall_ceiling@12": 0.9123512683162925,
          "candidate_recall@100": 0.10195143673213049,
          "candidate_recall_ceiling@12|100": 0.10195143673213049,
          "candidate_recall@200": 0.1673487904201364,
          "candidate_recall_ceiling@12|200": 0.1673487904201364,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006789963573671439,
          "users": 2670,
          "long_tail_users": 1995
        },
        "returning": {
          "precision@12": 0.0052062204192021636,
          "recall@12": 0.02298270445952389,
          "dcg@12": 0.028902913423714465,
          "idcg@12": 1.9985599212699101,
          "ndcg@12": 0.013849951151633018,
          "eligibility_recall_ceiling@12": 0.9032334049983015,
          "candidate_recall@100": 0.10913541483458085,
          "candidate_recall_ceiling@12|100": 0.10913541483458085,
          "candidate_recall@200": 0.16880721522884717,
          "candidate_recall_ceiling@12|200": 0.16880721522884717,
          "long_tail_recall@12": 0.0,
          "map@12": 0.007245203663144114,
          "users": 4930,
          "long_tail_users": 3665
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 22293,
        "tail_articles": 20063,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.4893567910185084,
      "evaluate_seconds": 1.1284132919972762,
      "shuffle_map@12": 0.00708527063171095,
      "shuffle_delta": -8.673617379884035e-19,
      "process_peak_rss_bytes": 555270144
    },
    "decayed": {
      "aggregate": {
        "precision@12": 0.004967105263157895,
        "recall@12": 0.020369108394185792,
        "dcg@12": 0.02714972745932498,
        "idcg@12": 2.007408413617429,
        "ndcg@12": 0.012679638128312309,
        "eligibility_recall_ceiling@12": 0.9064366543481748,
        "candidate_recall@100": 0.09422717411273974,
        "candidate_recall_ceiling@12|100": 0.09422717411273974,
        "candidate_recall@200": 0.15265809635614588,
        "candidate_recall_ceiling@12|200": 0.15265809635614588,
        "long_tail_recall@12": 0.0,
        "map@12": 0.006619517858937431,
        "coverage@12": 0.0005382855604898399,
        "evaluated_users": 7600,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5660
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.004993757802746566,
          "recall@12": 0.020249971626376123,
          "dcg@12": 0.027691416302797874,
          "idcg@12": 2.0237466410605998,
          "ndcg@12": 0.012891489251791564,
          "eligibility_recall_ceiling@12": 0.9123512683162925,
          "candidate_recall@100": 0.09477352807514394,
          "candidate_recall_ceiling@12|100": 0.09477352807514394,
          "candidate_recall@200": 0.15696992558934725,
          "candidate_recall_ceiling@12|200": 0.15696992558934725,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006811048184562622,
          "users": 2670,
          "long_tail_users": 1995
        },
        "returning": {
          "precision@12": 0.0049526707234617984,
          "recall@12": 0.02043363074105229,
          "dcg@12": 0.026856358450790978,
          "idcg@12": 1.9985599212699101,
          "ndcg@12": 0.012564903341357014,
          "eligibility_recall_ceiling@12": 0.9032334049983015,
          "candidate_recall@100": 0.09393127855906447,
          "candidate_recall_ceiling@12|100": 0.09393127855906447,
          "candidate_recall@200": 0.15032288660915855,
          "candidate_recall_ceiling@12|200": 0.15032288660915855,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006515788453375714,
          "users": 4930,
          "long_tail_users": 3665
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 22293,
        "tail_articles": 20063,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.240096333087422,
      "evaluate_seconds": 1.064051749999635,
      "shuffle_map@12": 0.006619517858937431,
      "shuffle_delta": 0.0,
      "process_peak_rss_bytes": 555270144
    },
    "repeat": {
      "aggregate": {
        "precision@12": 0.00788377192982456,
        "recall@12": 0.04078404973079895,
        "dcg@12": 0.05341329541600783,
        "idcg@12": 2.007408413617429,
        "ndcg@12": 0.029950526375573112,
        "eligibility_recall_ceiling@12": 0.9064366543481748,
        "candidate_recall@100": 0.09090947840967457,
        "candidate_recall_ceiling@12|100": 0.09090947840967457,
        "candidate_recall@200": 0.12066400445057118,
        "candidate_recall_ceiling@12|200": 0.12066400445057118,
        "long_tail_recall@12": 0.02523312376669267,
        "map@12": 0.020920238820773186,
        "coverage@12": 0.4883147176243664,
        "evaluated_users": 7600,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5660
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0038077403245942577,
          "recall@12": 0.014541756620408302,
          "dcg@12": 0.023052025431519577,
          "idcg@12": 2.0237466410605998,
          "ndcg@12": 0.010212115762330665,
          "eligibility_recall_ceiling@12": 0.9123512683162925,
          "candidate_recall@100": 0.06799203741922402,
          "candidate_recall_ceiling@12|100": 0.06799203741922402,
          "candidate_recall@200": 0.10211220280137899,
          "candidate_recall_ceiling@12|200": 0.10211220280137899,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0055834475360483846,
          "users": 2670,
          "long_tail_users": 1995
        },
        "returning": {
          "precision@12": 0.010091277890466531,
          "recall@12": 0.054996407257116006,
          "dcg@12": 0.06985641729401668,
          "idcg@12": 1.9985599212699101,
          "ndcg@12": 0.04064049723507765,
          "eligibility_recall_ceiling@12": 0.9032334049983015,
          "candidate_recall@100": 0.1033211553761052,
          "candidate_recall_ceiling@12|100": 0.1033211553761052,
          "candidate_recall@200": 0.13071132907599575,
          "candidate_recall_ceiling@12|200": 0.13071132907599575,
          "long_tail_recall@12": 0.03896848036002197,
          "map@12": 0.029226371220411156,
          "users": 4930,
          "long_tail_users": 3665
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 22293,
        "tail_articles": 20063,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.3174245828995481,
      "evaluate_seconds": 1.104477750021033,
      "shuffle_map@12": 0.002897874813035584,
      "shuffle_delta": -0.0180223640077376,
      "process_peak_rss_bytes": 555270144
    },
    "cosine": {
      "aggregate": {
        "precision@12": 0.0043859649122807015,
        "recall@12": 0.02087171959017934,
        "dcg@12": 0.02557281342929963,
        "idcg@12": 2.007408413617429,
        "ndcg@12": 0.013017579102377486,
        "eligibility_recall_ceiling@12": 0.9064366543481748,
        "candidate_recall@100": 0.06291307094250205,
        "candidate_recall_ceiling@12|100": 0.06291307094250205,
        "candidate_recall@200": 0.09251177546573502,
        "candidate_recall_ceiling@12|200": 0.09251177546573502,
        "long_tail_recall@12": 0.017107387606504213,
        "map@12": 0.007567394679395206,
        "coverage@12": 0.7706903512313282,
        "evaluated_users": 7600,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5660
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0038077403245942577,
          "recall@12": 0.014541756620408302,
          "dcg@12": 0.023052025431519577,
          "idcg@12": 2.0237466410605998,
          "ndcg@12": 0.010212115762330665,
          "eligibility_recall_ceiling@12": 0.9123512683162925,
          "candidate_recall@100": 0.06799203741922402,
          "candidate_recall_ceiling@12|100": 0.06799203741922402,
          "candidate_recall@200": 0.10211220280137899,
          "candidate_recall_ceiling@12|200": 0.10211220280137899,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0055834475360483846,
          "users": 2670,
          "long_tail_users": 1995
        },
        "returning": {
          "precision@12": 0.004699121027721433,
          "recall@12": 0.02429991454541031,
          "dcg@12": 0.0269380272130872,
          "idcg@12": 1.9985599212699101,
          "ndcg@12": 0.014536967970110752,
          "eligibility_recall_ceiling@12": 0.9032334049983015,
          "candidate_recall@100": 0.060162393357745945,
          "candidate_recall_ceiling@12|100": 0.060162393357745945,
          "candidate_recall@200": 0.08731235538740452,
          "candidate_recall_ceiling@12|200": 0.08731235538740452,
          "long_tail_recall@12": 0.026419594502814146,
          "map@12": 0.008641865038976546,
          "users": 4930,
          "long_tail_users": 3665
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 22293,
        "tail_articles": 20063,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.7492561659310013,
      "evaluate_seconds": 1.1232747919857502,
      "shuffle_map@12": 0.002233222770827436,
      "shuffle_delta": -0.00533417190856777,
      "process_peak_rss_bytes": 555270144
    },
    "cooccurrence": {
      "aggregate": {
        "precision@12": 0.006589912280701753,
        "recall@12": 0.030915383373936005,
        "dcg@12": 0.03977916077593345,
        "idcg@12": 2.007408413617429,
        "ndcg@12": 0.020082618400883254,
        "eligibility_recall_ceiling@12": 0.9064366543481748,
        "candidate_recall@100": 0.09348631818281854,
        "candidate_recall_ceiling@12|100": 0.09348631818281854,
        "candidate_recall@200": 0.12730038726992715,
        "candidate_recall_ceiling@12|200": 0.12730038726992715,
        "long_tail_recall@12": 0.01223813730439172,
        "map@12": 0.01203869262368529,
        "coverage@12": 0.3272327636477818,
        "evaluated_users": 7600,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5660
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0038077403245942577,
          "recall@12": 0.014541756620408302,
          "dcg@12": 0.023052025431519577,
          "idcg@12": 2.0237466410605998,
          "ndcg@12": 0.010212115762330665,
          "eligibility_recall_ceiling@12": 0.9123512683162925,
          "candidate_recall@100": 0.06799203741922402,
          "candidate_recall_ceiling@12|100": 0.06799203741922402,
          "candidate_recall@200": 0.10211220280137899,
          "candidate_recall_ceiling@12|200": 0.10211220280137899,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0055834475360483846,
          "users": 2670,
          "long_tail_users": 1995
        },
        "returning": {
          "precision@12": 0.008096686950642326,
          "recall@12": 0.03978304735606967,
          "dcg@12": 0.048838278700798585,
          "idcg@12": 1.9985599212699101,
          "ndcg@12": 0.0254283064424523,
          "eligibility_recall_ceiling@12": 0.9032334049983015,
          "candidate_recall@100": 0.1072935655740553,
          "candidate_recall_ceiling@12|100": 0.1072935655740553,
          "candidate_recall@200": 0.14094185837155465,
          "candidate_recall_ceiling@12|200": 0.14094185837155465,
          "long_tail_recall@12": 0.0188998245955954,
          "map@12": 0.015534738137679312,
          "users": 4930,
          "long_tail_users": 3665
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 22293,
        "tail_articles": 20063,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.6579650840722024,
      "evaluate_seconds": 1.1049380420008674,
      "shuffle_map@12": 0.00279974497912596,
      "shuffle_delta": -0.00923894764455933,
      "process_peak_rss_bytes": 555270144
    },
    "hybrid": {
      "aggregate": {
        "precision@12": 0.006776315789473684,
        "recall@12": 0.03541719448207452,
        "dcg@12": 0.034761127424172034,
        "idcg@12": 2.007408413617429,
        "ndcg@12": 0.018579971653269547,
        "eligibility_recall_ceiling@12": 0.9064366543481748,
        "candidate_recall@100": 0.1024790885063117,
        "candidate_recall_ceiling@12|100": 0.1024790885063117,
        "candidate_recall@200": 0.13976560846378405,
        "candidate_recall_ceiling@12|200": 0.13976560846378405,
        "long_tail_recall@12": 0.01831742462484512,
        "map@12": 0.0096627490782331,
        "coverage@12": 0.636926389449603,
        "evaluated_users": 7600,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5660
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.003620474406991261,
          "recall@12": 0.01453999600067016,
          "dcg@12": 0.022429348521227115,
          "idcg@12": 2.0237466410605998,
          "ndcg@12": 0.010397352527314425,
          "eligibility_recall_ceiling@12": 0.9123512683162925,
          "candidate_recall@100": 0.07197126252204464,
          "candidate_recall_ceiling@12|100": 0.07197126252204464,
          "candidate_recall@200": 0.10946700415898933,
          "candidate_recall_ceiling@12|200": 0.10946700415898933,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006004332607328863,
          "users": 2670,
          "long_tail_users": 1995
        },
        "returning": {
          "precision@12": 0.008485463150777552,
          "recall@12": 0.04672391252372758,
          "dcg@12": 0.04143979875700427,
          "idcg@12": 1.9985599212699101,
          "ndcg@12": 0.023011532112965326,
          "eligibility_recall_ceiling@12": 0.9032334049983015,
          "candidate_recall@100": 0.11900158249779104,
          "candidate_recall_ceiling@12|100": 0.11900158249779104,
          "candidate_recall@200": 0.15617479172824694,
          "candidate_recall_ceiling@12|200": 0.15617479172824694,
          "long_tail_recall@12": 0.028288301057741713,
          "map@12": 0.011644082136511868,
          "users": 4930,
          "long_tail_users": 3665
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 22293,
        "tail_articles": 20063,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 3.22217212500982,
      "evaluate_seconds": 1.2094057908980176,
      "shuffle_map@12": 0.0029735898300043036,
      "shuffle_delta": -0.006689159248228797,
      "process_peak_rss_bytes": 555270144
    }
  },
  "paired_hybrid_minus_source": {
    "recent": {
      "ap@12": {
        "users": 7600,
        "baseline_mean": 0.007085270631710951,
        "new_mean": 0.0096627490782331,
        "absolute_improvement": 0.0025774784465221494,
        "relative_improvement": 0.3637798159729207,
        "lower": 0.0011041207322603195,
        "upper": 0.003999978655650745,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7600,
        "baseline_mean": 0.10661156989595684,
        "new_mean": 0.1024790885063117,
        "absolute_improvement": -0.0041324813896451516,
        "relative_improvement": -0.038762034868054907,
        "lower": -0.010280634926758426,
        "upper": 0.0019535797652122985,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7600,
        "baseline_mean": 0.16829484756578691,
        "new_mean": 0.13976560846378405,
        "absolute_improvement": -0.02852923910200287,
        "relative_improvement": -0.1695193852613385,
        "lower": -0.03544395821114218,
        "upper": -0.02098374756692758,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "decayed": {
      "ap@12": {
        "users": 7600,
        "baseline_mean": 0.006619517858937431,
        "new_mean": 0.0096627490782331,
        "absolute_improvement": 0.00304323121929567,
        "relative_improvement": 0.4597360841298752,
        "lower": 0.0015994269571052973,
        "upper": 0.0044497718807837315,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7600,
        "baseline_mean": 0.09422717411273974,
        "new_mean": 0.1024790885063117,
        "absolute_improvement": 0.008251914393571941,
        "relative_improvement": 0.08757467759458429,
        "lower": 0.0028943707329228156,
        "upper": 0.013773914630034249,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7600,
        "baseline_mean": 0.15265809635614588,
        "new_mean": 0.13976560846378405,
        "absolute_improvement": -0.01289248789236181,
        "relative_improvement": -0.08445335164067615,
        "lower": -0.01921864646507835,
        "upper": -0.0064653140827634235,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "repeat": {
      "ap@12": {
        "users": 7600,
        "baseline_mean": 0.020920238820773186,
        "new_mean": 0.0096627490782331,
        "absolute_improvement": -0.011257489742540082,
        "relative_improvement": -0.5381147815273373,
        "lower": -0.013363075146454146,
        "upper": -0.009049631759683865,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7600,
        "baseline_mean": 0.09090947840967457,
        "new_mean": 0.1024790885063117,
        "absolute_improvement": 0.011569610096637125,
        "relative_improvement": 0.12726516859441014,
        "lower": 0.007949639980753695,
        "upper": 0.015101594419367457,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7600,
        "baseline_mean": 0.12066400445057118,
        "new_mean": 0.13976560846378405,
        "absolute_improvement": 0.0191016040132129,
        "relative_improvement": 0.15830407833876992,
        "lower": 0.014867181022971921,
        "upper": 0.02319043258522116,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cosine": {
      "ap@12": {
        "users": 7600,
        "baseline_mean": 0.007567394679395206,
        "new_mean": 0.0096627490782331,
        "absolute_improvement": 0.0020953543988378944,
        "relative_improvement": 0.2768924428566157,
        "lower": 0.0015722532377213023,
        "upper": 0.0026408969247670483,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7600,
        "baseline_mean": 0.06291307094250205,
        "new_mean": 0.1024790885063117,
        "absolute_improvement": 0.03956601756380965,
        "relative_improvement": 0.6288997973087357,
        "lower": 0.03577899863481688,
        "upper": 0.043495599917306324,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7600,
        "baseline_mean": 0.09251177546573502,
        "new_mean": 0.13976560846378405,
        "absolute_improvement": 0.04725383299804904,
        "relative_improvement": 0.5107872242226197,
        "lower": 0.04280665985607426,
        "upper": 0.05172386919082808,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cooccurrence": {
      "ap@12": {
        "users": 7600,
        "baseline_mean": 0.01203869262368529,
        "new_mean": 0.0096627490782331,
        "absolute_improvement": -0.002375943545452189,
        "relative_improvement": -0.19735893420666675,
        "lower": -0.0036857728195930856,
        "upper": -0.001013495726168531,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7600,
        "baseline_mean": 0.09348631818281854,
        "new_mean": 0.1024790885063117,
        "absolute_improvement": 0.008992770323493172,
        "relative_improvement": 0.09619343769542008,
        "lower": 0.005499804524325865,
        "upper": 0.012723437987340146,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7600,
        "baseline_mean": 0.12730038726992715,
        "new_mean": 0.13976560846378405,
        "absolute_improvement": 0.012465221193856929,
        "relative_improvement": 0.0979197429103317,
        "lower": 0.00877311635516492,
        "upper": 0.016226344704224287,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    }
  },
  "elapsed_seconds": 22.72707599995192,
  "process_peak_rss_bytes": 555270144
}
```

Decision: Development result only; no W12 outcomes accessed.

## R3 subset profile B W11 — 2026-12-10T01:45:14+05:30

Command: `python scripts/run_baselines.py --config configs/baselines.toml --mode subset`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "profile": "B",
  "label_week": 11,
  "subset": true,
  "artifact_key": "65fe7d0896f09bd011048fffe59fbc3762c9a4596a40b5e747b67f34cd3e9534",
  "fit_identity": {
    "cutoff": "2020-09-09",
    "subset": true,
    "profile": {
      "recent_days": 14,
      "decay_half_life": 14.0,
      "repeat_strategy": "frequency",
      "cosine_days": 77,
      "cooccurrence_days": 42,
      "cooccurrence_half_life": 14.0,
      "neighbours": 60,
      "block_size": 32,
      "max_block_nnz": 3000000,
      "priority": [
        "cosine",
        "cooccurrence",
        "repeat",
        "decayed",
        "recent"
      ],
      "quotas_12": [
        5,
        3,
        1,
        2,
        1
      ],
      "quotas_100": [
        45,
        30,
        5,
        15,
        5
      ],
      "quotas_200": [
        90,
        60,
        10,
        30,
        10
      ]
    },
    "history_sha256": "d307cc02dd6bf73e1eb021c2ba5e3748c3973dd3d4ba9092de5c4b3266d35ece",
    "code_sha256": "c3e412817ddefb53cfb2c3c0f76a52b4eed01c8ab5de17662041efd4b23eca1b"
  },
  "history_records": 288496,
  "evaluation_users": 7144,
  "eligible_articles": 23409,
  "cold_start_users": 2351,
  "fit_seconds": 2.5873812079662457,
  "graphs": {
    "cosine": {
      "shape": [
        23409,
        23409
      ],
      "nnz": 903787,
      "payload_bytes": 10939084,
      "max_product_block_nnz": 16274,
      "worst_case_block_entries": 749088,
      "interaction_nnz": 255504,
      "interaction_shape": [
        44229,
        23409
      ]
    },
    "cooccurrence": {
      "shape": [
        23409,
        23409
      ],
      "nnz": 596292,
      "payload_bytes": 7249144,
      "max_product_block_nnz": 6987,
      "worst_case_block_entries": 749088,
      "interaction_nnz": 149082,
      "interaction_shape": [
        44229,
        23409
      ]
    }
  },
  "models": {
    "recent": {
      "aggregate": {
        "precision@12": 0.0045026129152668905,
        "recall@12": 0.020689323751959504,
        "dcg@12": 0.0245580252961061,
        "idcg@12": 1.989534111742608,
        "ndcg@12": 0.012146448884754756,
        "eligibility_recall_ceiling@12": 0.9054688812278615,
        "candidate_recall@100": 0.09675255768675267,
        "candidate_recall_ceiling@12|100": 0.09675255768675267,
        "candidate_recall@200": 0.15686892015762893,
        "candidate_recall_ceiling@12|200": 0.15686892015762893,
        "long_tail_recall@12": 0.0,
        "map@12": 0.006344052382420334,
        "coverage@12": 0.0005126233499935922,
        "evaluated_users": 7144,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5133
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.004182617325960584,
          "recall@12": 0.020913876874106563,
          "dcg@12": 0.023034775120712864,
          "idcg@12": 1.9918090157166701,
          "ndcg@12": 0.01180390492644107,
          "eligibility_recall_ceiling@12": 0.9092973086726946,
          "candidate_recall@100": 0.09479970399072409,
          "candidate_recall_ceiling@12|100": 0.09479970399072409,
          "candidate_recall@200": 0.16056415540489902,
          "candidate_recall_ceiling@12|200": 0.16056415540489902,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005991520295008173,
          "users": 2351,
          "long_tail_users": 1636
        },
        "returning": {
          "precision@12": 0.00465957298838584,
          "recall@12": 0.020579178876063878,
          "dcg@12": 0.025305190153679533,
          "idcg@12": 1.9884182554432086,
          "ndcg@12": 0.012314469090470485,
          "eligibility_recall_ceiling@12": 0.9035910108079153,
          "candidate_recall@100": 0.0977104460738512,
          "candidate_recall_ceiling@12|100": 0.0977104460738512,
          "candidate_recall@200": 0.15505638144151537,
          "candidate_recall_ceiling@12|200": 0.15505638144151537,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006516971835269488,
          "users": 4793,
          "long_tail_users": 3497
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 23409,
        "tail_articles": 21068,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.1409721670206636,
      "evaluate_seconds": 0.9810182909714058,
      "shuffle_map@12": 0.0063440523824203334,
      "shuffle_delta": -8.673617379884035e-19,
      "process_peak_rss_bytes": 555270144
    },
    "decayed": {
      "aggregate": {
        "precision@12": 0.004934210526315789,
        "recall@12": 0.020848441706862484,
        "dcg@12": 0.02599318597758552,
        "idcg@12": 1.989534111742608,
        "ndcg@12": 0.012071984019805337,
        "eligibility_recall_ceiling@12": 0.9054688812278615,
        "candidate_recall@100": 0.09684029636406645,
        "candidate_recall_ceiling@12|100": 0.09684029636406645,
        "candidate_recall@200": 0.15202279429685064,
        "candidate_recall_ceiling@12|200": 0.15202279429685064,
        "long_tail_recall@12": 0.0,
        "map@12": 0.005819351227035996,
        "coverage@12": 0.0005126233499935922,
        "evaluated_users": 7144,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5133
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.004997873245427478,
          "recall@12": 0.022247189158328344,
          "dcg@12": 0.02666421101161668,
          "idcg@12": 1.9918090157166701,
          "ndcg@12": 0.012675116536563145,
          "eligibility_recall_ceiling@12": 0.9092973086726946,
          "candidate_recall@100": 0.09557504283496977,
          "candidate_recall_ceiling@12|100": 0.09557504283496977,
          "candidate_recall@200": 0.1587392582216437,
          "candidate_recall_ceiling@12|200": 0.1587392582216437,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0060419241567334575,
          "users": 2351,
          "long_tail_users": 1636
        },
        "returning": {
          "precision@12": 0.004902983517629877,
          "recall@12": 0.020162346305569716,
          "dcg@12": 0.025664043508358058,
          "idcg@12": 1.9884182554432086,
          "ndcg@12": 0.011776143304825657,
          "eligibility_recall_ceiling@12": 0.9035910108079153,
          "candidate_recall@100": 0.09746091206340012,
          "candidate_recall_ceiling@12|100": 0.09746091206340012,
          "candidate_recall@200": 0.1487283217979589,
          "candidate_recall_ceiling@12|200": 0.1487283217979589,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0057101776493771765,
          "users": 4793,
          "long_tail_users": 3497
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 23409,
        "tail_articles": 21068,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.1587989160325378,
      "evaluate_seconds": 0.9672904160106555,
      "shuffle_map@12": 0.005819351227035997,
      "shuffle_delta": 8.673617379884035e-19,
      "process_peak_rss_bytes": 555270144
    },
    "repeat": {
      "aggregate": {
        "precision@12": 0.008351997013811124,
        "recall@12": 0.040621382266035684,
        "dcg@12": 0.05455156350548536,
        "idcg@12": 1.989534111742608,
        "ndcg@12": 0.029614593219294078,
        "eligibility_recall_ceiling@12": 0.9054688812278615,
        "candidate_recall@100": 0.09520575862542882,
        "candidate_recall_ceiling@12|100": 0.09520575862542882,
        "candidate_recall@200": 0.12626200922788328,
        "candidate_recall_ceiling@12|200": 0.12626200922788328,
        "long_tail_recall@12": 0.027401910058251377,
        "map@12": 0.020272387673893586,
        "coverage@12": 0.4734076637190824,
        "evaluated_users": 7144,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5133
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0033319154969516517,
          "recall@12": 0.011894453491896382,
          "dcg@12": 0.019356031942591872,
          "idcg@12": 1.9918090157166701,
          "ndcg@12": 0.00811049969893157,
          "eligibility_recall_ceiling@12": 0.9092973086726946,
          "candidate_recall@100": 0.07322770528665391,
          "candidate_recall_ceiling@12|100": 0.07322770528665391,
          "candidate_recall@200": 0.10618740828038499,
          "candidate_recall_ceiling@12|200": 0.10618740828038499,
          "long_tail_recall@12": 0.0,
          "map@12": 0.004043102336824866,
          "users": 2351,
          "long_tail_users": 1636
        },
        "returning": {
          "precision@12": 0.010814382084985046,
          "recall@12": 0.054712141612583046,
          "dcg@12": 0.07181521773130689,
          "idcg@12": 1.9884182554432086,
          "ndcg@12": 0.04016250139087185,
          "eligibility_recall_ceiling@12": 0.9035910108079153,
          "candidate_recall@100": 0.1059861474006134,
          "candidate_recall_ceiling@12|100": 0.1059861474006134,
          "candidate_recall@200": 0.1361087413012337,
          "candidate_recall_ceiling@12|200": 0.1361087413012337,
          "long_tail_recall@12": 0.0402213338086944,
          "map@12": 0.028232965564035158,
          "users": 4793,
          "long_tail_users": 3497
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 23409,
        "tail_articles": 21068,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 1.188329332973808,
      "evaluate_seconds": 1.0193049169611186,
      "shuffle_map@12": 0.002287899027727852,
      "shuffle_delta": -0.017984488646165735,
      "process_peak_rss_bytes": 555270144
    },
    "cosine": {
      "aggregate": {
        "precision@12": 0.0037910600970511377,
        "recall@12": 0.0180020070708884,
        "dcg@12": 0.02245855071617756,
        "idcg@12": 1.989534111742608,
        "ndcg@12": 0.011714480222934023,
        "eligibility_recall_ceiling@12": 0.9054688812278615,
        "candidate_recall@100": 0.06252210179200474,
        "candidate_recall_ceiling@12|100": 0.06252210179200474,
        "candidate_recall@200": 0.09275988545549105,
        "candidate_recall_ceiling@12|200": 0.09275988545549105,
        "long_tail_recall@12": 0.015527214197582403,
        "map@12": 0.007066890651912882,
        "coverage@12": 0.7449698833781879,
        "evaluated_users": 7144,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5133
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0033319154969516517,
          "recall@12": 0.011894453491896382,
          "dcg@12": 0.019356031942591872,
          "idcg@12": 1.9918090157166701,
          "ndcg@12": 0.00811049969893157,
          "eligibility_recall_ceiling@12": 0.9092973086726946,
          "candidate_recall@100": 0.07322770528665391,
          "candidate_recall_ceiling@12|100": 0.07322770528665391,
          "candidate_recall@200": 0.10618740828038499,
          "candidate_recall_ceiling@12|200": 0.10618740828038499,
          "long_tail_recall@12": 0.0,
          "map@12": 0.004043102336824866,
          "users": 2351,
          "long_tail_users": 1636
        },
        "returning": {
          "precision@12": 0.004016273732526601,
          "recall@12": 0.02099780478927151,
          "dcg@12": 0.023980357859240346,
          "idcg@12": 1.9884182554432086,
          "ndcg@12": 0.013482257859472675,
          "eligibility_recall_ceiling@12": 0.9035910108079153,
          "candidate_recall@100": 0.05727092845256801,
          "candidate_recall_ceiling@12|100": 0.05727092845256801,
          "candidate_recall@200": 0.08617359166009661,
          "candidate_recall_ceiling@12|200": 0.08617359166009661,
          "long_tail_recall@12": 0.022791304111006713,
          "map@12": 0.008550079954807086,
          "users": 4793,
          "long_tail_users": 3497
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 23409,
        "tail_articles": 21068,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 2.0454925830708817,
      "evaluate_seconds": 1.2538714170223102,
      "shuffle_map@12": 0.0010823687261665518,
      "shuffle_delta": -0.005984521925746331,
      "process_peak_rss_bytes": 555270144
    },
    "cooccurrence": {
      "aggregate": {
        "precision@12": 0.006765584173198954,
        "recall@12": 0.028409789260613112,
        "dcg@12": 0.038874865127488695,
        "idcg@12": 1.989534111742608,
        "ndcg@12": 0.018505663531624313,
        "eligibility_recall_ceiling@12": 0.9054688812278615,
        "candidate_recall@100": 0.0942237888347784,
        "candidate_recall_ceiling@12|100": 0.0942237888347784,
        "candidate_recall@200": 0.13181301202019124,
        "candidate_recall_ceiling@12|200": 0.13181301202019124,
        "long_tail_recall@12": 0.009240712206813901,
        "map@12": 0.010647615371585293,
        "coverage@12": 0.29322055619633475,
        "evaluated_users": 7144,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5133
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0033319154969516517,
          "recall@12": 0.011894453491896382,
          "dcg@12": 0.019356031942591872,
          "idcg@12": 1.9918090157166701,
          "ndcg@12": 0.00811049969893157,
          "eligibility_recall_ceiling@12": 0.9092973086726946,
          "candidate_recall@100": 0.07322770528665391,
          "candidate_recall_ceiling@12|100": 0.07322770528665391,
          "candidate_recall@200": 0.10618740828038499,
          "candidate_recall_ceiling@12|200": 0.10618740828038499,
          "long_tail_recall@12": 0.0,
          "map@12": 0.004043102336824866,
          "users": 2351,
          "long_tail_users": 1636
        },
        "returning": {
          "precision@12": 0.008449822658042979,
          "recall@12": 0.03651067688678734,
          "dcg@12": 0.0484489892288224,
          "idcg@12": 1.9884182554432086,
          "ndcg@12": 0.02360456404709701,
          "eligibility_recall_ceiling@12": 0.9035910108079153,
          "candidate_recall@100": 0.1045225145643091,
          "candidate_recall_ceiling@12|100": 0.1045225145643091,
          "candidate_recall@200": 0.1443825497611227,
          "candidate_recall_ceiling@12|200": 0.1443825497611227,
          "long_tail_recall@12": 0.013563790608400274,
          "map@12": 0.013887175176451093,
          "users": 4793,
          "long_tail_users": 3497
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 23409,
        "tail_articles": 21068,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 2.2355185829801485,
      "evaluate_seconds": 1.2894092500209808,
      "shuffle_map@12": 0.0022856965520597675,
      "shuffle_delta": -0.008361918819525525,
      "process_peak_rss_bytes": 555270144
    },
    "hybrid": {
      "aggregate": {
        "precision@12": 0.0072088465845464725,
        "recall@12": 0.036078585246344184,
        "dcg@12": 0.03523733388702157,
        "idcg@12": 1.989534111742608,
        "ndcg@12": 0.018703159129908793,
        "eligibility_recall_ceiling@12": 0.9054688812278615,
        "candidate_recall@100": 0.10460461207166967,
        "candidate_recall_ceiling@12|100": 0.10460461207166967,
        "candidate_recall@200": 0.1447056806802914,
        "candidate_recall_ceiling@12|200": 0.1447056806802914,
        "long_tail_recall@12": 0.019408959765476422,
        "map@12": 0.009528705323556177,
        "coverage@12": 0.6085693536673928,
        "evaluated_users": 7144,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 5133
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0038990500496242733,
          "recall@12": 0.015584050439681332,
          "dcg@12": 0.021537651169311625,
          "idcg@12": 1.9918090157166701,
          "ndcg@12": 0.009686812220874051,
          "eligibility_recall_ceiling@12": 0.9092973086726946,
          "candidate_recall@100": 0.0752827087453154,
          "candidate_recall_ceiling@12|100": 0.0752827087453154,
          "candidate_recall@200": 0.11118102518382748,
          "candidate_recall_ceiling@12|200": 0.11118102518382748,
          "long_tail_recall@12": 0.0,
          "map@12": 0.00476522485966289,
          "users": 2351,
          "long_tail_users": 1636
        },
        "returning": {
          "precision@12": 0.008832324918283608,
          "recall@12": 0.0461312978126835,
          "dcg@12": 0.04195712401206561,
          "idcg@12": 1.9884182554432086,
          "ndcg@12": 0.0231257403072801,
          "eligibility_recall_ceiling@12": 0.9035910108079153,
          "candidate_recall@100": 0.11898721059456951,
          "candidate_recall_ceiling@12|100": 0.11898721059456951,
          "candidate_recall@200": 0.16114975851717575,
          "candidate_recall_ceiling@12|200": 0.16114975851717575,
          "long_tail_recall@12": 0.028489045031795956,
          "map@12": 0.011865225784773186,
          "users": 4793,
          "long_tail_users": 3497
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 23409,
        "tail_articles": 21068,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 3.4571608329424635,
      "evaluate_seconds": 1.1829292919719592,
      "shuffle_map@12": 0.002338357412619394,
      "shuffle_delta": -0.007190347910936782,
      "process_peak_rss_bytes": 555270144
    }
  },
  "paired_hybrid_minus_source": {
    "recent": {
      "ap@12": {
        "users": 7144,
        "baseline_mean": 0.006344052382420334,
        "new_mean": 0.009528705323556177,
        "absolute_improvement": 0.003184652941135843,
        "relative_improvement": 0.5019903287622065,
        "lower": 0.0016101811858815552,
        "upper": 0.004752380268953999,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7144,
        "baseline_mean": 0.09675255768675267,
        "new_mean": 0.10460461207166967,
        "absolute_improvement": 0.007852054384916991,
        "relative_improvement": 0.08115603941281742,
        "lower": 0.0018697669405498853,
        "upper": 0.013709072004790233,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7144,
        "baseline_mean": 0.15686892015762893,
        "new_mean": 0.1447056806802914,
        "absolute_improvement": -0.012163239477337504,
        "relative_improvement": -0.07753759932251293,
        "lower": -0.01900139811462368,
        "upper": -0.005507455887121776,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "decayed": {
      "ap@12": {
        "users": 7144,
        "baseline_mean": 0.005819351227035996,
        "new_mean": 0.009528705323556177,
        "absolute_improvement": 0.0037093540965201805,
        "relative_improvement": 0.6374171195041423,
        "lower": 0.002256067445159407,
        "upper": 0.00517687454923019,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7144,
        "baseline_mean": 0.09684029636406645,
        "new_mean": 0.10460461207166967,
        "absolute_improvement": 0.007764315707603217,
        "relative_improvement": 0.08017649675929991,
        "lower": 0.0021154543322616016,
        "upper": 0.01343475198955616,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7144,
        "baseline_mean": 0.15202279429685064,
        "new_mean": 0.1447056806802914,
        "absolute_improvement": -0.007317113616559281,
        "relative_improvement": -0.04813168742492233,
        "lower": -0.013529580374243712,
        "upper": -0.0016124597609308555,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "repeat": {
      "ap@12": {
        "users": 7144,
        "baseline_mean": 0.020272387673893586,
        "new_mean": 0.009528705323556177,
        "absolute_improvement": -0.010743682350337408,
        "relative_improvement": -0.5299663030898392,
        "lower": -0.013012840060284372,
        "upper": -0.008516904480578527,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7144,
        "baseline_mean": 0.09520575862542882,
        "new_mean": 0.10460461207166967,
        "absolute_improvement": 0.009398853446240849,
        "relative_improvement": 0.09872148052744446,
        "lower": 0.005851268908025086,
        "upper": 0.012951374033321006,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7144,
        "baseline_mean": 0.12626200922788328,
        "new_mean": 0.1447056806802914,
        "absolute_improvement": 0.0184436714524081,
        "relative_improvement": 0.14607459175720974,
        "lower": 0.014461916347874321,
        "upper": 0.0226828899650763,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cosine": {
      "ap@12": {
        "users": 7144,
        "baseline_mean": 0.007066890651912882,
        "new_mean": 0.009528705323556177,
        "absolute_improvement": 0.002461814671643296,
        "relative_improvement": 0.348358959109821,
        "lower": 0.0019993244290380137,
        "upper": 0.0029847542481189655,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7144,
        "baseline_mean": 0.06252210179200474,
        "new_mean": 0.10460461207166967,
        "absolute_improvement": 0.04208251027966493,
        "relative_improvement": 0.6730821433300951,
        "lower": 0.0379069092714726,
        "upper": 0.04618930548520271,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7144,
        "baseline_mean": 0.09275988545549105,
        "new_mean": 0.1447056806802914,
        "absolute_improvement": 0.051945795224800334,
        "relative_improvement": 0.5600027961410697,
        "lower": 0.04755032178656312,
        "upper": 0.05635812528100467,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cooccurrence": {
      "ap@12": {
        "users": 7144,
        "baseline_mean": 0.010647615371585293,
        "new_mean": 0.009528705323556177,
        "absolute_improvement": -0.0011189100480291164,
        "relative_improvement": -0.1050855059072748,
        "lower": -0.002617107532654265,
        "upper": 0.00031171971664172807,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 7144,
        "baseline_mean": 0.0942237888347784,
        "new_mean": 0.10460461207166967,
        "absolute_improvement": 0.010380823236891264,
        "relative_improvement": 0.1101719997175454,
        "lower": 0.006626667985024004,
        "upper": 0.013990026066829796,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 7144,
        "baseline_mean": 0.13181301202019124,
        "new_mean": 0.1447056806802914,
        "absolute_improvement": 0.01289266866010016,
        "relative_improvement": 0.0978102879412637,
        "lower": 0.009133409116787223,
        "upper": 0.016894245768329427,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    }
  },
  "elapsed_seconds": 22.10325062496122,
  "process_peak_rss_bytes": 555270144
}
```

Decision: Development result only; no W12 outcomes accessed.

## R3 development bundle selection — 2026-12-10T01:45:58+05:30

Command: `python -`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "subset_run": "outputs/r3/20261210-014303-665715/results.json",
  "mean_hybrid_map@12": {
    "A": 0.02037666992653595,
    "B": 0.009359442072659664
  },
  "selected_profile": "A",
  "rule": "Highest unweighted mean hybrid MAP@12 over W9-W11; lexical tie break"
}
```

Decision: Select a coherent source/quota bundle using development folds only; full development run will not retune it.

## R3 results summary and selection — 2026-12-10T01:47:52+05:30

Command: `python scripts/summarize_baselines.py --subset-run outputs/r3/20261210-014303-665715/results.json`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "selected_profile": "A",
  "subset_means": {
    "A": {
      "recent": {
        "map@12": 0.00655617907903015,
        "precision@12": 0.004901342367253032,
        "recall@12": 0.021073941626947913,
        "ndcg@12": 0.012677363755916807,
        "candidate_recall@100": 0.10366459237469466,
        "candidate_recall@200": 0.16692101424226066,
        "coverage@12": 0.0005392674448399045,
        "long_tail_recall@12": 0.0
      },
      "decayed": {
        "map@12": 0.006635542956538485,
        "precision@12": 0.0048475638869801205,
        "recall@12": 0.021149831038210432,
        "ndcg@12": 0.01275057039808606,
        "candidate_recall@100": 0.1035612196337855,
        "candidate_recall@200": 0.1604339259465294,
        "coverage@12": 0.0005392674448399045,
        "long_tail_recall@12": 0.0
      },
      "repeat": {
        "map@12": 0.021296145577645264,
        "precision@12": 0.008035122465263153,
        "recall@12": 0.03952134944011534,
        "ndcg@12": 0.030209375084965573,
        "candidate_recall@100": 0.08743835905744395,
        "candidate_recall@200": 0.11670540068165218,
        "coverage@12": 0.4870235899245256,
        "long_tail_recall@12": 0.024513924252540408
      },
      "cosine": {
        "map@12": 0.007146070188998036,
        "precision@12": 0.00391513512797723,
        "recall@12": 0.018313274204480732,
        "ndcg@12": 0.01196420571335507,
        "candidate_recall@100": 0.06230541312188518,
        "candidate_recall@200": 0.09561913393730596,
        "coverage@12": 0.7143147953320494,
        "long_tail_recall@12": 0.014091329693685548
      },
      "cooccurrence": {
        "map@12": 0.01109226604887712,
        "precision@12": 0.006534925778004866,
        "recall@12": 0.02846423859190551,
        "ndcg@12": 0.018945063879561557,
        "candidate_recall@100": 0.08781524346763826,
        "candidate_recall@200": 0.12044403761701737,
        "coverage@12": 0.2823120139713016,
        "long_tail_recall@12": 0.00990523615498983
      },
      "hybrid": {
        "map@12": 0.02037666992653595,
        "precision@12": 0.007560596460082965,
        "recall@12": 0.03910535296328502,
        "ndcg@12": 0.02909016333983562,
        "candidate_recall@100": 0.10330125733886476,
        "candidate_recall@200": 0.1436795693277301,
        "coverage@12": 0.5846182394406185,
        "long_tail_recall@12": 0.019959051805525343
      }
    },
    "B": {
      "recent": {
        "map@12": 0.006456746075697212,
        "precision@12": 0.0046585743057190356,
        "recall@12": 0.020936892131269726,
        "ndcg@12": 0.012430455427511838,
        "candidate_recall@100": 0.10089067109626632,
        "candidate_recall@200": 0.1593511956319366,
        "coverage@12": 0.0005392674448399045,
        "long_tail_recall@12": 0.0
      },
      "decayed": {
        "map@12": 0.006102960917514721,
        "precision@12": 0.004633298642706323,
        "recall@12": 0.01947459183144731,
        "ndcg@12": 0.011907544838489485,
        "candidate_recall@100": 0.09179051131061633,
        "candidate_recall@200": 0.14407273998143266,
        "coverage@12": 0.0005392674448399045,
        "long_tail_recall@12": 0.0
      },
      "repeat": {
        "map@12": 0.019568467947643206,
        "precision@12": 0.007893200299622762,
        "recall@12": 0.03914502854980397,
        "ndcg@12": 0.02856462629898324,
        "candidate_recall@100": 0.08743835905744395,
        "candidate_recall@200": 0.11670540068165218,
        "coverage@12": 0.4856818368650499,
        "long_tail_recall@12": 0.02386236576437885
      },
      "cosine": {
        "map@12": 0.007208260433611668,
        "precision@12": 0.004082895415705619,
        "recall@12": 0.019231292758255285,
        "ndcg@12": 0.012262714276421395,
        "candidate_recall@100": 0.059946269906555404,
        "candidate_recall@200": 0.08865954288475845,
        "coverage@12": 0.7697231016347669,
        "long_tail_recall@12": 0.015772826087385543
      },
      "cooccurrence": {
        "map@12": 0.011116316207557314,
        "precision@12": 0.006553783764652501,
        "recall@12": 0.028986460090659655,
        "ndcg@12": 0.01899442135210268,
        "candidate_recall@100": 0.08814721099797183,
        "candidate_recall@200": 0.12168353463831427,
        "coverage@12": 0.3231726485648189,
        "long_tail_recall@12": 0.01047160320281868
      },
      "hybrid": {
        "map@12": 0.009359442072659664,
        "precision@12": 0.006847193660852009,
        "recall@12": 0.034485877445619546,
        "ndcg@12": 0.018162679079832735,
        "candidate_recall@100": 0.09863113692682855,
        "candidate_recall@200": 0.13671104503572454,
        "coverage@12": 0.6375291932838966,
        "long_tail_recall@12": 0.017574942269372933
      }
    }
  },
  "reports": {
    "Subset": 3
  }
}
```

Decision: Development comparisons reported honestly; W12 remains sealed; no R4 implemented.

## R3 full profile A W9 — 2026-12-10T01:50:51+05:30

Command: `python scripts/run_baselines.py --config configs/baselines.toml --mode full --profile A`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "profile": "A",
  "label_week": 9,
  "subset": false,
  "artifact_key": "e367724bee8594135b931f5ce2cba0137b214d38594e443f5ec3d4c3f2fa5f1b",
  "fit_identity": {
    "cutoff": "2020-08-26",
    "subset": false,
    "profile": {
      "recent_days": 7,
      "decay_half_life": 7.0,
      "repeat_strategy": "recency",
      "cosine_days": 56,
      "cooccurrence_days": 28,
      "cooccurrence_half_life": 7.0,
      "neighbours": 30,
      "block_size": 32,
      "max_block_nnz": 3000000,
      "priority": [
        "repeat",
        "cosine",
        "cooccurrence",
        "decayed",
        "recent"
      ],
      "quotas_12": [
        2,
        4,
        2,
        3,
        1
      ],
      "quotas_100": [
        10,
        40,
        25,
        20,
        5
      ],
      "quotas_200": [
        20,
        80,
        50,
        40,
        10
      ]
    },
    "history_sha256": "91868d5b0941018d1cacb1564fca335697283ec6d24b603825f54a36a47fae3d",
    "code_sha256": "c3e412817ddefb53cfb2c3c0f76a52b4eed01c8ab5de17662041efd4b23eca1b"
  },
  "history_records": 2343573,
  "evaluation_users": 80253,
  "eligible_articles": 35882,
  "cold_start_users": 30646,
  "fit_seconds": 20.617201582994312,
  "graphs": {
    "cosine": {
      "shape": [
        35882,
        35882
      ],
      "nnz": 893210,
      "payload_bytes": 10862052,
      "max_product_block_nnz": 82330,
      "worst_case_block_entries": 1148224,
      "interaction_nnz": 2080435,
      "interaction_shape": [
        386841,
        35882
      ]
    },
    "cooccurrence": {
      "shape": [
        35882,
        35882
      ],
      "nnz": 666757,
      "payload_bytes": 8144616,
      "max_product_block_nnz": 34238,
      "worst_case_block_entries": 1148224,
      "interaction_nnz": 1002743,
      "interaction_shape": [
        386841,
        35882
      ]
    }
  },
  "models": {
    "recent": {
      "aggregate": {
        "precision@12": 0.00517529978110891,
        "recall@12": 0.023267015438188304,
        "dcg@12": 0.026951731656141148,
        "idcg@12": 2.01804326067528,
        "ndcg@12": 0.013366627087098912,
        "eligibility_recall_ceiling@12": 0.9678506223514601,
        "candidate_recall@100": 0.11397651663131242,
        "candidate_recall_ceiling@12|100": 0.11397651663131242,
        "candidate_recall@200": 0.17618542538356166,
        "candidate_recall_ceiling@12|200": 0.17618484582107916,
        "long_tail_recall@12": 0.0,
        "map@12": 0.006828450550800507,
        "coverage@12": 0.0003344295189788752,
        "evaluated_users": 80253,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 56212
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.005144771476429767,
          "recall@12": 0.022819648508225474,
          "dcg@12": 0.025516107717814783,
          "idcg@12": 2.0302551143133756,
          "ndcg@12": 0.012549055700839449,
          "eligibility_recall_ceiling@12": 0.970758339472684,
          "candidate_recall@100": 0.11416418030615812,
          "candidate_recall_ceiling@12|100": 0.11416418030615812,
          "candidate_recall@200": 0.1788935360177522,
          "candidate_recall_ceiling@12|200": 0.17889201831143142,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006052791920816194,
          "users": 30646,
          "long_tail_users": 21336
        },
        "returning": {
          "precision@12": 0.005194159426425034,
          "recall@12": 0.023543387864169336,
          "dcg@12": 0.027838625264179323,
          "idcg@12": 2.0104990740364377,
          "ndcg@12": 0.013871702836555791,
          "eligibility_recall_ceiling@12": 0.9660543053216659,
          "candidate_recall@100": 0.11386058257000416,
          "candidate_recall_ceiling@12|100": 0.11386058257000416,
          "candidate_recall@200": 0.17451242039443912,
          "candidate_recall_ceiling@12|200": 0.17451242039443912,
          "long_tail_recall@12": 0.0,
          "map@12": 0.007307633617192332,
          "users": 49607,
          "long_tail_users": 34876
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 35882,
        "tail_articles": 32293,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 21.77240654209163,
      "evaluate_seconds": 11.09179433400277,
      "shuffle_map@12": 0.006828450550800507,
      "shuffle_delta": 0.0,
      "process_peak_rss_bytes": 1611268096
    },
    "decayed": {
      "aggregate": {
        "precision@12": 0.004849247587836799,
        "recall@12": 0.02093670324431951,
        "dcg@12": 0.02680840271632753,
        "idcg@12": 2.01804326067528,
        "ndcg@12": 0.01289570859739474,
        "eligibility_recall_ceiling@12": 0.9678506223514601,
        "candidate_recall@100": 0.10175819825982155,
        "candidate_recall_ceiling@12|100": 0.10175819825982155,
        "candidate_recall@200": 0.1556576283329973,
        "candidate_recall_ceiling@12|200": 0.1556576283329973,
        "long_tail_recall@12": 0.0,
        "map@12": 0.006775151310813704,
        "coverage@12": 0.0003344295189788752,
        "evaluated_users": 80253,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 56212
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0052943287867910985,
          "recall@12": 0.022389989899687192,
          "dcg@12": 0.028129511898472438,
          "idcg@12": 2.0302551143133756,
          "ndcg@12": 0.013367446618825624,
          "eligibility_recall_ceiling@12": 0.970758339472684,
          "candidate_recall@100": 0.1041679303280652,
          "candidate_recall_ceiling@12|100": 0.1041679303280652,
          "candidate_recall@200": 0.1567546370650806,
          "candidate_recall_ceiling@12|200": 0.1567546370650806,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006728056283628019,
          "users": 30646,
          "long_tail_users": 21336
        },
        "returning": {
          "precision@12": 0.004574287230968747,
          "recall@12": 0.020038898038594547,
          "dcg@12": 0.025992253543912092,
          "idcg@12": 2.0104990740364377,
          "ndcg@12": 0.012604280302904631,
          "eligibility_recall_ceiling@12": 0.9660543053216659,
          "candidate_recall@100": 0.10026952430325502,
          "candidate_recall_ceiling@12|100": 0.10026952430325502,
          "candidate_recall@200": 0.1549799229768293,
          "candidate_recall_ceiling@12|200": 0.1549799229768293,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006804245475006913,
          "users": 49607,
          "long_tail_users": 34876
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 35882,
        "tail_articles": 32293,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 22.976126958034,
      "evaluate_seconds": 11.331156582920812,
      "shuffle_map@12": 0.006775151310813704,
      "shuffle_delta": 0.0,
      "process_peak_rss_bytes": 1611268096
    },
    "repeat": {
      "aggregate": {
        "precision@12": 0.00753242869425442,
        "recall@12": 0.03632446736022981,
        "dcg@12": 0.051360236027398656,
        "idcg@12": 2.01804326067528,
        "ndcg@12": 0.027595772781180066,
        "eligibility_recall_ceiling@12": 0.9678506223514601,
        "candidate_recall@100": 0.0784229310065086,
        "candidate_recall_ceiling@12|100": 0.07842254161296569,
        "candidate_recall@200": 0.10547861122801783,
        "candidate_recall_ceiling@12|200": 0.10547666426030322,
        "long_tail_recall@12": 0.017070682454039334,
        "map@12": 0.019048494911880796,
        "coverage@12": 0.6592441892871077,
        "evaluated_users": 80253,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 56212
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.00386673627879658,
          "recall@12": 0.015166093696175954,
          "dcg@12": 0.02475534702827744,
          "idcg@12": 2.0302551143133756,
          "ndcg@12": 0.010986828039279771,
          "eligibility_recall_ceiling@12": 0.970758339472684,
          "candidate_recall@100": 0.05985591962337434,
          "candidate_recall_ceiling@12|100": 0.05985591962337434,
          "candidate_recall@200": 0.08817946272632303,
          "candidate_recall_ceiling@12|200": 0.08817946272632303,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005998833489601725,
          "users": 30646,
          "long_tail_users": 21336
        },
        "returning": {
          "precision@12": 0.009797004455016429,
          "recall@12": 0.04939559682398684,
          "dcg@12": 0.0677960904081729,
          "idcg@12": 2.0104990740364377,
          "ndcg@12": 0.03785637552999125,
          "eligibility_recall_ceiling@12": 0.9660543053216659,
          "candidate_recall@100": 0.08989317977880953,
          "candidate_recall_ceiling@12|100": 0.08989254982739138,
          "candidate_recall@200": 0.11616560509950652,
          "candidate_recall_ceiling@12|200": 0.11616245534241579,
          "long_tail_recall@12": 0.027513969552312736,
          "map@12": 0.027110258855420306,
          "users": 49607,
          "long_tail_users": 34876
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 35882,
        "tail_articles": 32293,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 23.84261958405841,
      "evaluate_seconds": 11.41010045807343,
      "shuffle_map@12": 0.003084685075778833,
      "shuffle_delta": -0.01596380983610196,
      "process_peak_rss_bytes": 1611268096
    },
    "cosine": {
      "aggregate": {
        "precision@12": 0.004899089961330625,
        "recall@12": 0.02207828643246166,
        "dcg@12": 0.030282878083509258,
        "idcg@12": 2.01804326067528,
        "ndcg@12": 0.014982120789988179,
        "eligibility_recall_ceiling@12": 0.9678506223514601,
        "candidate_recall@100": 0.06455657415847556,
        "candidate_recall_ceiling@12|100": 0.0645553682946007,
        "candidate_recall@200": 0.09429957627108616,
        "candidate_recall_ceiling@12|200": 0.09429717710441848,
        "long_tail_recall@12": 0.008156065070056116,
        "map@12": 0.0089748772721443,
        "coverage@12": 0.9010924697619976,
        "evaluated_users": 80253,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 56212
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.00386673627879658,
          "recall@12": 0.015166093696175954,
          "dcg@12": 0.02475534702827744,
          "idcg@12": 2.0302551143133756,
          "ndcg@12": 0.010986828039279771,
          "eligibility_recall_ceiling@12": 0.970758339472684,
          "candidate_recall@100": 0.05985591962337434,
          "candidate_recall_ceiling@12|100": 0.05985591962337434,
          "candidate_recall@200": 0.08817946272632303,
          "candidate_recall_ceiling@12|200": 0.08817946272632303,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005998833489601725,
          "users": 30646,
          "long_tail_users": 21336
        },
        "returning": {
          "precision@12": 0.005536852997896802,
          "recall@12": 0.026348471257107615,
          "dcg@12": 0.03369765254515044,
          "idcg@12": 2.0104990740364377,
          "ndcg@12": 0.01745031563422811,
          "eligibility_recall_ceiling@12": 0.9660543053216659,
          "candidate_recall@100": 0.06746052438490957,
          "candidate_recall_ceiling@12|100": 0.06745857356761467,
          "candidate_recall@200": 0.0980804338051602,
          "candidate_recall_ceiling@12|200": 0.09807655249158388,
          "long_tail_recall@12": 0.013145679829051337,
          "map@12": 0.01081340485413474,
          "users": 49607,
          "long_tail_users": 34876
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 35882,
        "tail_articles": 32293,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 28.77692237496376,
      "evaluate_seconds": 12.29232804197818,
      "shuffle_map@12": 0.002151484518331211,
      "shuffle_delta": -0.0068233927538130885,
      "process_peak_rss_bytes": 1611268096
    },
    "cooccurrence": {
      "aggregate": {
        "precision@12": 0.0060662322073110455,
        "recall@12": 0.026697874182591827,
        "dcg@12": 0.03786614626019865,
        "idcg@12": 2.01804326067528,
        "ndcg@12": 0.018381058631540378,
        "eligibility_recall_ceiling@12": 0.9678506223514601,
        "candidate_recall@100": 0.08534070388644889,
        "candidate_recall_ceiling@12|100": 0.08533789020407423,
        "candidate_recall@200": 0.11721152533748508,
        "candidate_recall_ceiling@12|200": 0.11720636273277088,
        "long_tail_recall@12": 0.004449814054080048,
        "map@12": 0.010994861291930233,
        "coverage@12": 0.2951619196254389,
        "evaluated_users": 80253,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 56212
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.00386673627879658,
          "recall@12": 0.015166093696175954,
          "dcg@12": 0.02475534702827744,
          "idcg@12": 2.0302551143133756,
          "ndcg@12": 0.010986828039279771,
          "eligibility_recall_ceiling@12": 0.970758339472684,
          "candidate_recall@100": 0.05985591962337434,
          "candidate_recall_ceiling@12|100": 0.05985591962337434,
          "candidate_recall@200": 0.08817946272632303,
          "candidate_recall_ceiling@12|200": 0.08817946272632303,
          "long_tail_recall@12": 0.0,
          "map@12": 0.005998833489601725,
          "users": 30646,
          "long_tail_users": 21336
        },
        "returning": {
          "precision@12": 0.007425027381888308,
          "recall@12": 0.03382192814245033,
          "dcg@12": 0.045965679657934,
          "idcg@12": 2.0104990740364377,
          "ndcg@12": 0.02294903473834826,
          "eligibility_recall_ceiling@12": 0.9660543053216659,
          "candidate_recall@100": 0.1010845847606437,
          "candidate_recall_ceiling@12|100": 0.10108003285362224,
          "candidate_recall@200": 0.1351468286370531,
          "candidate_recall_ceiling@12|200": 0.1351384767005093,
          "long_tail_recall@12": 0.0071720652485361734,
          "map@12": 0.014081285950348589,
          "users": 49607,
          "long_tail_users": 34876
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 35882,
        "tail_articles": 32293,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 28.185975083964877,
      "evaluate_seconds": 12.14863095805049,
      "shuffle_map@12": 0.0034531290924568196,
      "shuffle_delta": -0.007541732199473414,
      "process_peak_rss_bytes": 1611268096
    },
    "hybrid": {
      "aggregate": {
        "precision@12": 0.007800331451783734,
        "recall@12": 0.039122192668590586,
        "dcg@12": 0.05061837770261513,
        "idcg@12": 2.01804326067528,
        "ndcg@12": 0.027921953543541114,
        "eligibility_recall_ceiling@12": 0.9678506223514601,
        "candidate_recall@100": 0.10752727859013107,
        "candidate_recall_ceiling@12|100": 0.10752687663550613,
        "candidate_recall@200": 0.15105198922991966,
        "candidate_recall_ceiling@12|200": 0.1510487861540021,
        "long_tail_recall@12": 0.012880675719270472,
        "map@12": 0.01878347822841415,
        "coverage@12": 0.8411738476116158,
        "evaluated_users": 80253,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 56212
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.004258304509560791,
          "recall@12": 0.01743548372102106,
          "dcg@12": 0.024393411763452576,
          "idcg@12": 2.0302551143133756,
          "ndcg@12": 0.011426677460031516,
          "eligibility_recall_ceiling@12": 0.970758339472684,
          "candidate_recall@100": 0.07170625070709724,
          "candidate_recall_ceiling@12|100": 0.07170625070709724,
          "candidate_recall@200": 0.1123164492125081,
          "candidate_recall_ceiling@12|200": 0.1123164492125081,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006037277452753522,
          "users": 30646,
          "long_tail_users": 21336
        },
        "returning": {
          "precision@12": 0.009988509686133006,
          "recall@12": 0.05251971484101012,
          "dcg@12": 0.06681952484256666,
          "idcg@12": 2.0104990740364377,
          "ndcg@12": 0.038112334555399016,
          "eligibility_recall_ceiling@12": 0.9660543053216659,
          "candidate_recall@100": 0.12965663977914582,
          "candidate_recall_ceiling@12|100": 0.12965598950671423,
          "candidate_recall@200": 0.17498186524285322,
          "candidate_recall_ceiling@12|200": 0.17497668338441363,
          "long_tail_recall@12": 0.020760653272497757,
          "map@12": 0.02665777155336619,
          "users": 49607,
          "long_tail_users": 34876
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 35882,
        "tail_articles": 32293,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 49.44195683300495,
      "evaluate_seconds": 11.875410416978411,
      "shuffle_map@12": 0.0034528952548433067,
      "shuffle_delta": -0.015330582973570844,
      "process_peak_rss_bytes": 1611268096
    }
  },
  "oracle_candidate_union_recall": {
    "recent+decayed": 0.1877301470266069,
    "recent+repeat": 0.2179847519170928,
    "recent+cosine": 0.22011875921448576,
    "recent+cooccurrence": 0.22647878694007903,
    "decayed+repeat": 0.19137397759737032,
    "decayed+cosine": 0.19524564880938508,
    "decayed+cooccurrence": 0.20082422160742772,
    "repeat+cosine": 0.13031316858396,
    "repeat+cooccurrence": 0.1367450032772123,
    "cosine+cooccurrence": 0.12858570701816457,
    "all_five_sources_union": 0.2511623623529946
  },
  "paired_hybrid_minus_source": {
    "recent": {
      "ap@12": {
        "users": 80253,
        "baseline_mean": 0.006828450550800507,
        "new_mean": 0.01878347822841415,
        "absolute_improvement": 0.011955027677613644,
        "relative_improvement": 1.750767262451969,
        "lower": 0.011226837881171363,
        "upper": 0.012716958138341691,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 80253,
        "baseline_mean": 0.11397651663131242,
        "new_mean": 0.10752727859013107,
        "absolute_improvement": -0.006449238041181354,
        "relative_improvement": -0.056583919493198256,
        "lower": -0.008369397626675556,
        "upper": -0.004608239362572877,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 80253,
        "baseline_mean": 0.17618542538356166,
        "new_mean": 0.15105198922991966,
        "absolute_improvement": -0.025133436153642018,
        "relative_improvement": -0.1426533216293327,
        "lower": -0.02724363027612658,
        "upper": -0.023101046989090938,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "decayed": {
      "ap@12": {
        "users": 80253,
        "baseline_mean": 0.006775151310813704,
        "new_mean": 0.01878347822841415,
        "absolute_improvement": 0.012008326917600447,
        "relative_improvement": 1.7724071930960656,
        "lower": 0.011281584571118887,
        "upper": 0.012755251984297684,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 80253,
        "baseline_mean": 0.10175819825982155,
        "new_mean": 0.10752727859013107,
        "absolute_improvement": 0.005769080330309533,
        "relative_improvement": 0.056694010202295524,
        "lower": 0.004025652645165151,
        "upper": 0.007448492510776202,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 80253,
        "baseline_mean": 0.1556576283329973,
        "new_mean": 0.15105198922991966,
        "absolute_improvement": -0.004605639103077629,
        "relative_improvement": -0.029588264657513713,
        "lower": -0.006455965701589111,
        "upper": -0.002855466513227848,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "repeat": {
      "ap@12": {
        "users": 80253,
        "baseline_mean": 0.019048494911880796,
        "new_mean": 0.01878347822841415,
        "absolute_improvement": -0.00026501668346664447,
        "relative_improvement": -0.013912736134409763,
        "lower": -0.0005604871063614356,
        "upper": 1.684005122035811e-05,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 80253,
        "baseline_mean": 0.0784229310065086,
        "new_mean": 0.10752727859013107,
        "absolute_improvement": 0.029104347583622486,
        "relative_improvement": 0.37112037525359787,
        "lower": 0.02791329312636125,
        "upper": 0.03030848914328778,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 80253,
        "baseline_mean": 0.10547861122801783,
        "new_mean": 0.15105198922991966,
        "absolute_improvement": 0.045573378001901844,
        "relative_improvement": 0.43206274211729845,
        "lower": 0.044130919224425025,
        "upper": 0.04691758641272083,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cosine": {
      "ap@12": {
        "users": 80253,
        "baseline_mean": 0.0089748772721443,
        "new_mean": 0.01878347822841415,
        "absolute_improvement": 0.00980860095626985,
        "relative_improvement": 1.0928952740906235,
        "lower": 0.009131333270549508,
        "upper": 0.01049847213353965,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 80253,
        "baseline_mean": 0.06455657415847556,
        "new_mean": 0.10752727859013107,
        "absolute_improvement": 0.04297070443165552,
        "relative_improvement": 0.6656286364603186,
        "lower": 0.04178201209441572,
        "upper": 0.044239804877015516,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 80253,
        "baseline_mean": 0.09429957627108616,
        "new_mean": 0.15105198922991966,
        "absolute_improvement": 0.0567524129588335,
        "relative_improvement": 0.6018310495445434,
        "lower": 0.055320872236345235,
        "upper": 0.058148024135648596,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cooccurrence": {
      "ap@12": {
        "users": 80253,
        "baseline_mean": 0.010994861291930233,
        "new_mean": 0.01878347822841415,
        "absolute_improvement": 0.007788616936483919,
        "relative_improvement": 0.7083870118671198,
        "lower": 0.007075703992677865,
        "upper": 0.008485366653346902,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 80253,
        "baseline_mean": 0.08534070388644889,
        "new_mean": 0.10752727859013107,
        "absolute_improvement": 0.022186574703682203,
        "relative_improvement": 0.2599764671873672,
        "lower": 0.021002438671527197,
        "upper": 0.023371479810176163,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 80253,
        "baseline_mean": 0.11721152533748508,
        "new_mean": 0.15105198922991966,
        "absolute_improvement": 0.0338404638924346,
        "relative_improvement": 0.2887127677504268,
        "lower": 0.03244216134838138,
        "upper": 0.03511882103820172,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    }
  },
  "elapsed_seconds": 280.78898929199204,
  "process_peak_rss_bytes": 1611268096
}
```

Decision: Development result only; no W12 outcomes accessed.

## R3 verification — 2026-12-10T01:51:11+05:30

Command: `python scripts/run_baselines.py --config configs/baselines.toml --verify-only`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "dependencies": {
    "command": "python -m pip --no-cache-dir check",
    "exit_status": 0,
    "stdout": "No broken requirements found.",
    "stderr": ""
  },
  "pytest": {
    "command": "python -m pytest -q",
    "exit_status": 0,
    "stdout": "........................................................................ [ 39%]\n........................................................................ [ 79%]\n.....................................                                    [100%]\n181 passed in 2.11s",
    "stderr": ""
  }
}
```

Decision: Full R1/R2/R3 test suite and dependencies pass; no W12 data read.

## R3 full profile A W10 — 2026-12-10T01:55:14+05:30

Command: `python scripts/run_baselines.py --config configs/baselines.toml --mode full --profile A`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "profile": "A",
  "label_week": 10,
  "subset": false,
  "artifact_key": "8ef6510cc3a55d0e71fbc31e48e501d41b697780cbaf71d02ebd779052217faa",
  "fit_identity": {
    "cutoff": "2020-09-02",
    "subset": false,
    "profile": {
      "recent_days": 7,
      "decay_half_life": 7.0,
      "repeat_strategy": "recency",
      "cosine_days": 56,
      "cooccurrence_days": 28,
      "cooccurrence_half_life": 7.0,
      "neighbours": 30,
      "block_size": 32,
      "max_block_nnz": 3000000,
      "priority": [
        "repeat",
        "cosine",
        "cooccurrence",
        "decayed",
        "recent"
      ],
      "quotas_12": [
        2,
        4,
        2,
        3,
        1
      ],
      "quotas_100": [
        10,
        40,
        25,
        20,
        5
      ],
      "quotas_200": [
        20,
        80,
        50,
        40,
        10
      ]
    },
    "history_sha256": "57984e2f8cea1fdf657fed10fba2ecee14945731eb9631559dad868b123249f3",
    "code_sha256": "c3e412817ddefb53cfb2c3c0f76a52b4eed01c8ab5de17662041efd4b23eca1b"
  },
  "history_records": 2626754,
  "evaluation_users": 75822,
  "eligible_articles": 37196,
  "cold_start_users": 26944,
  "fit_seconds": 22.27206574997399,
  "graphs": {
    "cosine": {
      "shape": [
        37196,
        37196
      ],
      "nnz": 890402,
      "payload_bytes": 10833612,
      "max_product_block_nnz": 63017,
      "worst_case_block_entries": 1190272,
      "interaction_nnz": 2031653,
      "interaction_shape": [
        417487,
        37196
      ]
    },
    "cooccurrence": {
      "shape": [
        37196,
        37196
      ],
      "nnz": 660311,
      "payload_bytes": 8072520,
      "max_product_block_nnz": 29836,
      "worst_case_block_entries": 1190272,
      "interaction_nnz": 970836,
      "interaction_shape": [
        417487,
        37196
      ]
    }
  },
  "models": {
    "recent": {
      "aggregate": {
        "precision@12": 0.00574591367501077,
        "recall@12": 0.025530120875924416,
        "dcg@12": 0.0286770402115987,
        "idcg@12": 2.000154890107558,
        "ndcg@12": 0.014006634772290326,
        "eligibility_recall_ceiling@12": 0.948052095135031,
        "candidate_recall@100": 0.11521266281326928,
        "candidate_recall_ceiling@12|100": 0.11521266281326928,
        "candidate_recall@200": 0.1803237071232947,
        "candidate_recall_ceiling@12|200": 0.1803227420903002,
        "long_tail_recall@12": 0.0,
        "map@12": 0.006732129931170216,
        "coverage@12": 0.0003226153349822562,
        "evaluated_users": 75822,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 49365
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0055083382818685665,
          "recall@12": 0.02465721366124011,
          "dcg@12": 0.026567425355193845,
          "idcg@12": 2.0101973637900974,
          "ndcg@12": 0.013114830673804194,
          "eligibility_recall_ceiling@12": 0.9526000370610341,
          "candidate_recall@100": 0.11459045759898286,
          "candidate_recall_ceiling@12|100": 0.11459045759898286,
          "candidate_recall@200": 0.1813732765162569,
          "candidate_recall_ceiling@12|200": 0.1813705608566775,
          "long_tail_recall@12": 0.0,
          "map@12": 0.00610823782102829,
          "users": 26944,
          "long_tail_users": 17400
        },
        "returning": {
          "precision@12": 0.005876877122631859,
          "recall@12": 0.026011311022666385,
          "dcg@12": 0.02983996550909394,
          "idcg@12": 1.9946189759764081,
          "ndcg@12": 0.014498241827194587,
          "eligibility_recall_ceiling@12": 0.9455450419157048,
          "candidate_recall@100": 0.11555565346946906,
          "candidate_recall_ceiling@12|100": 0.11555565346946906,
          "candidate_recall@200": 0.17974513194174113,
          "candidate_recall_ceiling@12|200": 0.17974513194174113,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0070760504887966355,
          "users": 48878,
          "long_tail_users": 31965
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 37196,
        "tail_articles": 33476,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 21.274876500014216,
      "evaluate_seconds": 11.397626042016782,
      "shuffle_map@12": 0.006732129931170217,
      "shuffle_delta": 8.673617379884035e-19,
      "process_peak_rss_bytes": 1646673920
    },
    "decayed": {
      "aggregate": {
        "precision@12": 0.005842631426235129,
        "recall@12": 0.026474024827062393,
        "dcg@12": 0.030903042432062402,
        "idcg@12": 2.000154890107558,
        "ndcg@12": 0.014859767645130797,
        "eligibility_recall_ceiling@12": 0.948052095135031,
        "candidate_recall@100": 0.11082118035944089,
        "candidate_recall_ceiling@12|100": 0.11082118035944089,
        "candidate_recall@200": 0.1720696145508344,
        "candidate_recall_ceiling@12|200": 0.1720696145508344,
        "long_tail_recall@12": 0.0,
        "map@12": 0.007274535406206483,
        "coverage@12": 0.0003226153349822562,
        "evaluated_users": 75822,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 49365
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.005526895288994457,
          "recall@12": 0.025070151542320403,
          "dcg@12": 0.030716503642085134,
          "idcg@12": 2.0101973637900974,
          "ndcg@12": 0.014769114631363402,
          "eligibility_recall_ceiling@12": 0.9526000370610341,
          "candidate_recall@100": 0.11171856797160422,
          "candidate_recall_ceiling@12|100": 0.11171856797160422,
          "candidate_recall@200": 0.1742314866779259,
          "candidate_recall_ceiling@12|200": 0.1742314866779259,
          "long_tail_recall@12": 0.0,
          "map@12": 0.007502351539276007,
          "users": 26944,
          "long_tail_users": 17400
        },
        "returning": {
          "precision@12": 0.006016680988038245,
          "recall@12": 0.02724791004708139,
          "dcg@12": 0.03100587194957841,
          "idcg@12": 1.9946189759764081,
          "ndcg@12": 0.014909740123606779,
          "eligibility_recall_ceiling@12": 0.9455450419157048,
          "candidate_recall@100": 0.11032649539233648,
          "candidate_recall_ceiling@12|100": 0.11032649539233648,
          "candidate_recall@200": 0.1708778824302003,
          "candidate_recall_ceiling@12|200": 0.1708778824302003,
          "long_tail_recall@12": 0.0,
          "map@12": 0.007148951751199624,
          "users": 48878,
          "long_tail_users": 31965
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 37196,
        "tail_articles": 33476,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 21.61664116603788,
      "evaluate_seconds": 10.346120707923546,
      "shuffle_map@12": 0.007274535406206485,
      "shuffle_delta": 1.734723475976807e-18,
      "process_peak_rss_bytes": 1646673920
    },
    "repeat": {
      "aggregate": {
        "precision@12": 0.008229801376909077,
        "recall@12": 0.04111318372984619,
        "dcg@12": 0.05704165393841546,
        "idcg@12": 2.000154890107558,
        "ndcg@12": 0.03146244431906068,
        "eligibility_recall_ceiling@12": 0.948052095135031,
        "candidate_recall@100": 0.09007827557452792,
        "candidate_recall_ceiling@12|100": 0.09007563781767633,
        "candidate_recall@200": 0.1216114071268348,
        "candidate_recall_ceiling@12|200": 0.12160801572516848,
        "long_tail_recall@12": 0.0212207021345581,
        "map@12": 0.0222934090352107,
        "coverage@12": 0.6528390149478438,
        "evaluated_users": 75822,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 49365
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0037516082739509097,
          "recall@12": 0.014415530260596093,
          "dcg@12": 0.02463136324714502,
          "idcg@12": 2.0101973637900974,
          "ndcg@12": 0.010913827750687598,
          "eligibility_recall_ceiling@12": 0.9526000370610341,
          "candidate_recall@100": 0.06741842169598139,
          "candidate_recall_ceiling@12|100": 0.06741842169598139,
          "candidate_recall@200": 0.09981632886038676,
          "candidate_recall_ceiling@12|200": 0.09981632886038676,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0061850779201669225,
          "users": 26944,
          "long_tail_users": 17400
        },
        "returning": {
          "precision@12": 0.01069840555396429,
          "recall@12": 0.055830266570295356,
          "dcg@12": 0.07490782833969192,
          "idcg@12": 1.9946189759764081,
          "ndcg@12": 0.04278987025339196,
          "eligibility_recall_ceiling@12": 0.9455450419157048,
          "candidate_recall@100": 0.10256952118407735,
          "candidate_recall_ceiling@12|100": 0.10256542936362645,
          "candidate_recall@200": 0.13362594513598358,
          "candidate_recall_ceiling@12|200": 0.13362068422397527,
          "long_tail_recall@12": 0.03277209325426125,
          "map@12": 0.031173127386283566,
          "users": 48878,
          "long_tail_users": 31965
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 37196,
        "tail_articles": 33476,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 21.662869041902013,
      "evaluate_seconds": 10.74680129205808,
      "shuffle_map@12": 0.0030689934320464064,
      "shuffle_delta": -0.01922441560316429,
      "process_peak_rss_bytes": 1646673920
    },
    "cosine": {
      "aggregate": {
        "precision@12": 0.005185390344051418,
        "recall@12": 0.0240301223670761,
        "dcg@12": 0.03208554427319121,
        "idcg@12": 2.000154890107558,
        "ndcg@12": 0.01616176371636832,
        "eligibility_recall_ceiling@12": 0.948052095135031,
        "candidate_recall@100": 0.07148675596211891,
        "candidate_recall_ceiling@12|100": 0.07148587670983506,
        "candidate_recall@200": 0.10668294025760877,
        "candidate_recall_ceiling@12|200": 0.10668168418291754,
        "long_tail_recall@12": 0.00961582808741727,
        "map@12": 0.009890737234275788,
        "coverage@12": 0.860200021507689,
        "evaluated_users": 75822,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 49365
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0037516082739509097,
          "recall@12": 0.014415530260596093,
          "dcg@12": 0.02463136324714502,
          "idcg@12": 2.0101973637900974,
          "ndcg@12": 0.010913827750687598,
          "eligibility_recall_ceiling@12": 0.9526000370610341,
          "candidate_recall@100": 0.06741842169598139,
          "candidate_recall_ceiling@12|100": 0.06741842169598139,
          "candidate_recall@200": 0.09981632886038676,
          "candidate_recall_ceiling@12|200": 0.09981632886038676,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0061850779201669225,
          "users": 26944,
          "long_tail_users": 17400
        },
        "returning": {
          "precision@12": 0.005975762783529058,
          "recall@12": 0.02933016675753801,
          "dcg@12": 0.03619466194506381,
          "idcg@12": 1.9946189759764081,
          "ndcg@12": 0.019054688685869965,
          "eligibility_recall_ceiling@12": 0.9455450419157048,
          "candidate_recall@100": 0.07372942543441338,
          "candidate_recall_ceiling@12|100": 0.07372806149426307,
          "candidate_recall@200": 0.11046816014153915,
          "candidate_recall_ceiling@12|200": 0.11046621165561017,
          "long_tail_recall@12": 0.014850159660108041,
          "map@12": 0.01193348212071446,
          "users": 48878,
          "long_tail_users": 31965
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 37196,
        "tail_articles": 33476,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 26.40704720793292,
      "evaluate_seconds": 11.081894500064664,
      "shuffle_map@12": 0.0023888699900322828,
      "shuffle_delta": -0.007501867244243505,
      "process_peak_rss_bytes": 1646673920
    },
    "cooccurrence": {
      "aggregate": {
        "precision@12": 0.006757053801447249,
        "recall@12": 0.03069939127905522,
        "dcg@12": 0.04192525431188509,
        "idcg@12": 2.000154890107558,
        "ndcg@12": 0.02080080089317427,
        "eligibility_recall_ceiling@12": 0.948052095135031,
        "candidate_recall@100": 0.09864744425468995,
        "candidate_recall_ceiling@12|100": 0.09864678481547705,
        "candidate_recall@200": 0.13457192710684399,
        "candidate_recall_ceiling@12|200": 0.13456529346238094,
        "long_tail_recall@12": 0.006308436041040112,
        "map@12": 0.012583444621666317,
        "coverage@12": 0.28384772556188836,
        "evaluated_users": 75822,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 49365
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0037516082739509097,
          "recall@12": 0.014415530260596093,
          "dcg@12": 0.02463136324714502,
          "idcg@12": 2.0101973637900974,
          "ndcg@12": 0.010913827750687598,
          "eligibility_recall_ceiling@12": 0.9526000370610341,
          "candidate_recall@100": 0.06741842169598139,
          "candidate_recall_ceiling@12|100": 0.06741842169598139,
          "candidate_recall@200": 0.09981632886038676,
          "candidate_recall_ceiling@12|200": 0.09981632886038676,
          "long_tail_recall@12": 0.0,
          "map@12": 0.0061850779201669225,
          "users": 26944,
          "long_tail_users": 17400
        },
        "returning": {
          "precision@12": 0.008413805802201399,
          "recall@12": 0.03967587049836376,
          "dcg@12": 0.051458512645866754,
          "idcg@12": 1.9946189759764081,
          "ndcg@12": 0.026250995343666532,
          "eligibility_recall_ceiling@12": 0.9455450419157048,
          "candidate_recall@100": 0.11586244453747244,
          "candidate_recall_ceiling@12|100": 0.11586142158235972,
          "candidate_recall@200": 0.15373095241787438,
          "candidate_recall_ceiling@12|200": 0.15372066197656178,
          "long_tail_recall@12": 0.009742404040855471,
          "map@12": 0.016110544593129952,
          "users": 48878,
          "long_tail_users": 31965
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 37196,
        "tail_articles": 33476,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 24.661207667086273,
      "evaluate_seconds": 10.950156500097364,
      "shuffle_map@12": 0.003654376252863891,
      "shuffle_delta": -0.008929068368802426,
      "process_peak_rss_bytes": 1646673920
    },
    "hybrid": {
      "aggregate": {
        "precision@12": 0.008249584553295877,
        "recall@12": 0.043112682637250294,
        "dcg@12": 0.05588433242755647,
        "idcg@12": 2.000154890107558,
        "ndcg@12": 0.031543899872157145,
        "eligibility_recall_ceiling@12": 0.948052095135031,
        "candidate_recall@100": 0.1219721533379543,
        "candidate_recall_ceiling@12|100": 0.12197089726326305,
        "candidate_recall@200": 0.16134133433039324,
        "candidate_recall_ceiling@12|200": 0.16133616872322556,
        "long_tail_recall@12": 0.01623510867965441,
        "map@12": 0.021969836629669906,
        "coverage@12": 0.8032315302720723,
        "evaluated_users": 75822,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 49365
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.003828929136975455,
          "recall@12": 0.015589574714288639,
          "dcg@12": 0.024465935647972226,
          "idcg@12": 2.0101973637900974,
          "ndcg@12": 0.011168895917629368,
          "eligibility_recall_ceiling@12": 0.9526000370610341,
          "candidate_recall@100": 0.07854784077492002,
          "candidate_recall_ceiling@12|100": 0.07854784077492002,
          "candidate_recall@200": 0.11423136703199521,
          "candidate_recall_ceiling@12|200": 0.11423136703199521,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006281878136398853,
          "users": 26944,
          "long_tail_users": 17400
        },
        "returning": {
          "precision@12": 0.01068647107764911,
          "recall@12": 0.05828479728752809,
          "dcg@12": 0.07320372525928276,
          "idcg@12": 1.9946189759764081,
          "ndcg@12": 0.04277562184422631,
          "eligibility_recall_ceiling@12": 0.9455450419157048,
          "candidate_recall@100": 0.14590980785938304,
          "candidate_recall_ceiling@12|100": 0.14590785937345402,
          "candidate_recall@200": 0.18731070621320423,
          "candidate_recall_ceiling@12|200": 0.18730269306482114,
          "long_tail_recall@12": 0.025072615046805566,
          "map@12": 0.030617824551489446,
          "users": 48878,
          "long_tail_users": 31965
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 37196,
        "tail_articles": 33476,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 44.778985875076614,
      "evaluate_seconds": 11.384315583040006,
      "shuffle_map@12": 0.0031810920344057477,
      "shuffle_delta": -0.018788744595264157,
      "process_peak_rss_bytes": 1646673920
    }
  },
  "oracle_candidate_union_recall": {
    "recent+decayed": 0.199886905624079,
    "recent+repeat": 0.22735122274010797,
    "recent+cosine": 0.22854668555306898,
    "recent+cooccurrence": 0.23608164021063255,
    "decayed+repeat": 0.21391071058096686,
    "decayed+cosine": 0.21595738272056902,
    "decayed+cooccurrence": 0.22251077909309935,
    "repeat+cosine": 0.14818785634186868,
    "repeat+cooccurrence": 0.15608589416165916,
    "cosine+cooccurrence": 0.14525421480619838,
    "all_five_sources_union": 0.2710253492421901
  },
  "paired_hybrid_minus_source": {
    "recent": {
      "ap@12": {
        "users": 75822,
        "baseline_mean": 0.006732129931170216,
        "new_mean": 0.021969836629669906,
        "absolute_improvement": 0.015237706698499692,
        "relative_improvement": 2.263430274562599,
        "lower": 0.014432549793263999,
        "upper": 0.01605875870389387,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 75822,
        "baseline_mean": 0.11521266281326928,
        "new_mean": 0.1219721533379543,
        "absolute_improvement": 0.006759490524685005,
        "relative_improvement": 0.05866968404020344,
        "lower": 0.00480589379285969,
        "upper": 0.008677075262053219,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 75822,
        "baseline_mean": 0.1803237071232947,
        "new_mean": 0.16134133433039324,
        "absolute_improvement": -0.018982372792901457,
        "relative_improvement": -0.10526831494165341,
        "lower": -0.021183367271212377,
        "upper": -0.01686372856203823,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "decayed": {
      "ap@12": {
        "users": 75822,
        "baseline_mean": 0.007274535406206483,
        "new_mean": 0.021969836629669906,
        "absolute_improvement": 0.014695301223463424,
        "relative_improvement": 2.0201016838718933,
        "lower": 0.013931910867740309,
        "upper": 0.015505126975715669,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 75822,
        "baseline_mean": 0.11082118035944089,
        "new_mean": 0.1219721533379543,
        "absolute_improvement": 0.011150972978513408,
        "relative_improvement": 0.10062131572995336,
        "lower": 0.009374348712497255,
        "upper": 0.013002373223304841,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 75822,
        "baseline_mean": 0.1720696145508344,
        "new_mean": 0.16134133433039324,
        "absolute_improvement": -0.010728280220441179,
        "relative_improvement": -0.062348487549332726,
        "lower": -0.01271954247074105,
        "upper": -0.008650708192612605,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "repeat": {
      "ap@12": {
        "users": 75822,
        "baseline_mean": 0.0222934090352107,
        "new_mean": 0.021969836629669906,
        "absolute_improvement": -0.00032357240554079246,
        "relative_improvement": -0.014514263163149929,
        "lower": -0.0005936954038578693,
        "upper": -5.79491074094212e-05,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 75822,
        "baseline_mean": 0.09007827557452792,
        "new_mean": 0.1219721533379543,
        "absolute_improvement": 0.03189387776342637,
        "relative_improvement": 0.35406847611151687,
        "lower": 0.030629065425961693,
        "upper": 0.033264256631433856,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 75822,
        "baseline_mean": 0.1216114071268348,
        "new_mean": 0.16134133433039324,
        "absolute_improvement": 0.03972992720355843,
        "relative_improvement": 0.32669572815749137,
        "lower": 0.03823055470137151,
        "upper": 0.04116418278964196,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cosine": {
      "ap@12": {
        "users": 75822,
        "baseline_mean": 0.009890737234275788,
        "new_mean": 0.021969836629669906,
        "absolute_improvement": 0.01207909939539412,
        "relative_improvement": 1.2212536951780184,
        "lower": 0.01132695998072243,
        "upper": 0.01283240102576571,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 75822,
        "baseline_mean": 0.07148675596211891,
        "new_mean": 0.1219721533379543,
        "absolute_improvement": 0.05048539737583537,
        "relative_improvement": 0.7062202878892387,
        "lower": 0.04912702543442185,
        "upper": 0.05179915264218685,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 75822,
        "baseline_mean": 0.10668294025760877,
        "new_mean": 0.16134133433039324,
        "absolute_improvement": 0.05465839407278445,
        "relative_improvement": 0.512344278670986,
        "lower": 0.05314170436995266,
        "upper": 0.05606197944666187,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cooccurrence": {
      "ap@12": {
        "users": 75822,
        "baseline_mean": 0.012583444621666317,
        "new_mean": 0.021969836629669906,
        "absolute_improvement": 0.00938639200800359,
        "relative_improvement": 0.7459318406219227,
        "lower": 0.008599680944080257,
        "upper": 0.010185674884668438,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 75822,
        "baseline_mean": 0.09864744425468995,
        "new_mean": 0.1219721533379543,
        "absolute_improvement": 0.023324709083264335,
        "relative_improvement": 0.23644514320152213,
        "lower": 0.022017658628836916,
        "upper": 0.024577800930099272,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 75822,
        "baseline_mean": 0.13457192710684399,
        "new_mean": 0.16134133433039324,
        "absolute_improvement": 0.026769407223549244,
        "relative_improvement": 0.1989226713109009,
        "lower": 0.025510250080337103,
        "upper": 0.028120481519310164,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    }
  },
  "elapsed_seconds": 262.65806758299004,
  "process_peak_rss_bytes": 1646673920
}
```

Decision: Development result only; no W12 outcomes accessed.

## R3 verification — 2026-12-10T01:59:05+05:30

Command: `python scripts/run_baselines.py --config configs/baselines.toml --verify-only`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "dependencies": {
    "command": "python -m pip --no-cache-dir check",
    "exit_status": 0,
    "stdout": "No broken requirements found.",
    "stderr": ""
  },
  "pytest": {
    "command": "python -m pytest -q",
    "exit_status": 0,
    "stdout": "........................................................................ [ 39%]\n........................................................................ [ 79%]\n.....................................                                    [100%]\n181 passed in 2.26s",
    "stderr": ""
  }
}
```

Decision: Full R1/R2/R3 test suite and dependencies pass; no W12 data read.

## R3 full profile A W11 — 2026-12-10T01:59:35+05:30

Command: `python scripts/run_baselines.py --config configs/baselines.toml --mode full --profile A`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "profile": "A",
  "label_week": 11,
  "subset": false,
  "artifact_key": "8d503e744a73a1810042ebd24b4de130f9026dacfd8bd5071c8d0e5ac1ab587a",
  "fit_identity": {
    "cutoff": "2020-09-09",
    "subset": false,
    "profile": {
      "recent_days": 7,
      "decay_half_life": 7.0,
      "repeat_strategy": "recency",
      "cosine_days": 56,
      "cooccurrence_days": 28,
      "cooccurrence_half_life": 7.0,
      "neighbours": 30,
      "block_size": 32,
      "max_block_nnz": 3000000,
      "priority": [
        "repeat",
        "cosine",
        "cooccurrence",
        "decayed",
        "recent"
      ],
      "quotas_12": [
        2,
        4,
        2,
        3,
        1
      ],
      "quotas_100": [
        10,
        40,
        25,
        20,
        5
      ],
      "quotas_200": [
        20,
        80,
        50,
        40,
        10
      ]
    },
    "history_sha256": "2b1f785267c01fc277af46d3f89860ef50edffac729c46d9f0cbcfed3e280825",
    "code_sha256": "c3e412817ddefb53cfb2c3c0f76a52b4eed01c8ab5de17662041efd4b23eca1b"
  },
  "history_records": 2891411,
  "evaluation_users": 72019,
  "eligible_articles": 38603,
  "cold_start_users": 23512,
  "fit_seconds": 23.36683075001929,
  "graphs": {
    "cosine": {
      "shape": [
        38603,
        38603
      ],
      "nnz": 896350,
      "payload_bytes": 10910616,
      "max_product_block_nnz": 61632,
      "worst_case_block_entries": 1235296,
      "interaction_nnz": 2009890,
      "interaction_shape": [
        444431,
        38603
      ]
    },
    "cooccurrence": {
      "shape": [
        38603,
        38603
      ],
      "nnz": 658098,
      "payload_bytes": 8051592,
      "max_product_block_nnz": 32038,
      "worst_case_block_entries": 1235296,
      "interaction_nnz": 949748,
      "interaction_shape": [
        444431,
        38603
      ]
    }
  },
  "models": {
    "recent": {
      "aggregate": {
        "precision@12": 0.0049327260861717044,
        "recall@12": 0.02090514425911659,
        "dcg@12": 0.02611229491068835,
        "idcg@12": 2.006818144678601,
        "ndcg@12": 0.012604619891802515,
        "eligibility_recall_ceiling@12": 0.9504571966697397,
        "candidate_recall@100": 0.09892932564536591,
        "candidate_recall_ceiling@12|100": 0.09892932564536591,
        "candidate_recall@200": 0.1675792021498753,
        "candidate_recall_ceiling@12|200": 0.1675792021498753,
        "long_tail_recall@12": 0.0,
        "map@12": 0.006604104344810876,
        "coverage@12": 0.00031085666917078983,
        "evaluated_users": 72019,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 47432
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.005231371214698876,
          "recall@12": 0.022306198659157925,
          "dcg@12": 0.027673608641850568,
          "idcg@12": 2.0272627990318357,
          "ndcg@12": 0.013299770458471218,
          "eligibility_recall_ceiling@12": 0.955329583263724,
          "candidate_recall@100": 0.1002751088748569,
          "candidate_recall_ceiling@12|100": 0.1002751088748569,
          "candidate_recall@200": 0.1725845719259521,
          "candidate_recall_ceiling@12|200": 0.1725845719259521,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006869292720490193,
          "users": 23512,
          "long_tail_users": 15226
        },
        "returning": {
          "precision@12": 0.004787968746778815,
          "recall@12": 0.020226034212035306,
          "dcg@12": 0.025355504994859997,
          "idcg@12": 1.9969083437601105,
          "ndcg@12": 0.012267670995282127,
          "eligibility_recall_ceiling@12": 0.948095484883858,
          "candidate_recall@100": 0.09827700628338124,
          "candidate_recall_ceiling@12|100": 0.09827700628338124,
          "candidate_recall@200": 0.16515303161417696,
          "candidate_recall_ceiling@12|200": 0.16515303161417696,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006475563946745194,
          "users": 48507,
          "long_tail_users": 32206
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 38603,
        "tail_articles": 34742,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 18.84254883392714,
      "evaluate_seconds": 10.272124040988274,
      "shuffle_map@12": 0.006604104344810876,
      "shuffle_delta": 0.0,
      "process_peak_rss_bytes": 2436366336
    },
    "decayed": {
      "aggregate": {
        "precision@12": 0.005071578333495327,
        "recall@12": 0.022938893304865194,
        "dcg@12": 0.027689752719585157,
        "idcg@12": 2.006818144678601,
        "ndcg@12": 0.013276756202991255,
        "eligibility_recall_ceiling@12": 0.9504571966697397,
        "candidate_recall@100": 0.10287431255098593,
        "candidate_recall_ceiling@12|100": 0.10287431255098593,
        "candidate_recall@200": 0.16170268984956115,
        "candidate_recall_ceiling@12|200": 0.16170268984956115,
        "long_tail_recall@12": 0.0,
        "map@12": 0.006617032388932694,
        "coverage@12": 0.00031085666917078983,
        "evaluated_users": 72019,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 47432
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.005206561188612907,
          "recall@12": 0.02327115722924758,
          "dcg@12": 0.029339291223691968,
          "idcg@12": 2.0272627990318357,
          "ndcg@12": 0.013869927856411435,
          "eligibility_recall_ceiling@12": 0.955329583263724,
          "candidate_recall@100": 0.10399934438393262,
          "candidate_recall_ceiling@12|100": 0.10399934438393262,
          "candidate_recall@200": 0.16585632070191378,
          "candidate_recall_ceiling@12|200": 0.16585632070191378,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006995798593744019,
          "users": 23512,
          "long_tail_users": 15226
        },
        "returning": {
          "precision@12": 0.0050061503150748,
          "recall@12": 0.02277784047970431,
          "dcg@12": 0.02689019906117381,
          "idcg@12": 1.9969083437601105,
          "ndcg@12": 0.01298923786717961,
          "eligibility_recall_ceiling@12": 0.948095484883858,
          "candidate_recall@100": 0.10232899438131471,
          "candidate_recall_ceiling@12|100": 0.10232899438131471,
          "candidate_recall@200": 0.15968936870827194,
          "candidate_recall_ceiling@12|200": 0.15968936870827194,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006433439278504842,
          "users": 48507,
          "long_tail_users": 32206
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 38603,
        "tail_articles": 34742,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 19.94412729202304,
      "evaluate_seconds": 10.138105334015563,
      "shuffle_map@12": 0.006617032388932694,
      "shuffle_delta": 0.0,
      "process_peak_rss_bytes": 2436366336
    },
    "repeat": {
      "aggregate": {
        "precision@12": 0.008818274807111086,
        "recall@12": 0.043618257402505196,
        "dcg@12": 0.061174656816515884,
        "idcg@12": 2.006818144678601,
        "ndcg@12": 0.033619882505083305,
        "eligibility_recall_ceiling@12": 0.9504571966697397,
        "candidate_recall@100": 0.0937465379679695,
        "candidate_recall_ceiling@12|100": 0.0937465379679695,
        "candidate_recall@200": 0.1267727369061715,
        "candidate_recall_ceiling@12|200": 0.1267727369061715,
        "long_tail_recall@12": 0.023320233224659873,
        "map@12": 0.0239588388706441,
        "coverage@12": 0.641141880164754,
        "evaluated_users": 72019,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 47432
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0038951740954973344,
          "recall@12": 0.014464882906719967,
          "dcg@12": 0.022911232901644075,
          "idcg@12": 2.0272627990318357,
          "ndcg@12": 0.009782035348441642,
          "eligibility_recall_ceiling@12": 0.955329583263724,
          "candidate_recall@100": 0.06744523764123425,
          "candidate_recall_ceiling@12|100": 0.06744523764123425,
          "candidate_recall@200": 0.10383865150735119,
          "candidate_recall_ceiling@12|200": 0.10383865150735119,
          "long_tail_recall@12": 0.0,
          "map@12": 0.004967797171486288,
          "users": 23512,
          "long_tail_users": 15226
        },
        "returning": {
          "precision@12": 0.011204568412806398,
          "recall@12": 0.05774929294675452,
          "dcg@12": 0.07972145672346675,
          "idcg@12": 1.9969083437601105,
          "ndcg@12": 0.045174409941266924,
          "eligibility_recall_ceiling@12": 0.948095484883858,
          "candidate_recall@100": 0.106495134526862,
          "candidate_recall_ceiling@12|100": 0.106495134526862,
          "candidate_recall@200": 0.13788919877553182,
          "candidate_recall_ceiling@12|200": 0.13788919877553182,
          "long_tail_recall@12": 0.03434531771446522,
          "map@12": 0.033164054044342715,
          "users": 48507,
          "long_tail_users": 32206
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 38603,
        "tail_articles": 34742,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 22.094924542005174,
      "evaluate_seconds": 10.784696709015407,
      "shuffle_map@12": 0.00227865712168969,
      "shuffle_delta": -0.021680181748954412,
      "process_peak_rss_bytes": 2436366336
    },
    "cosine": {
      "aggregate": {
        "precision@12": 0.005335397603410211,
        "recall@12": 0.024439106468836885,
        "dcg@12": 0.03174944021912785,
        "idcg@12": 2.006818144678601,
        "ndcg@12": 0.015932239170662856,
        "eligibility_recall_ceiling@12": 0.9504571966697397,
        "candidate_recall@100": 0.07366122095543202,
        "candidate_recall_ceiling@12|100": 0.07366122095543202,
        "candidate_recall@200": 0.11057535936210842,
        "candidate_recall_ceiling@12|200": 0.11057535936210842,
        "long_tail_recall@12": 0.009932777467787339,
        "map@12": 0.00953680046476927,
        "coverage@12": 0.8312048286402611,
        "evaluated_users": 72019,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 47432
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0038951740954973344,
          "recall@12": 0.014464882906719967,
          "dcg@12": 0.022911232901644075,
          "idcg@12": 2.0272627990318357,
          "ndcg@12": 0.009782035348441642,
          "eligibility_recall_ceiling@12": 0.955329583263724,
          "candidate_recall@100": 0.06744523764123425,
          "candidate_recall_ceiling@12|100": 0.06744523764123425,
          "candidate_recall@200": 0.10383865150735119,
          "candidate_recall_ceiling@12|200": 0.10383865150735119,
          "long_tail_recall@12": 0.0,
          "map@12": 0.004967797171486288,
          "users": 23512,
          "long_tail_users": 15226
        },
        "returning": {
          "precision@12": 0.00603349344768109,
          "recall@12": 0.029273747745198916,
          "dcg@12": 0.036033439032673906,
          "idcg@12": 1.9969083437601105,
          "ndcg@12": 0.01891332627701998,
          "eligibility_recall_ceiling@12": 0.948095484883858,
          "candidate_recall@100": 0.07667419227263196,
          "candidate_recall_ceiling@12|100": 0.07667419227263196,
          "candidate_recall@200": 0.11384073291811173,
          "candidate_recall_ceiling@12|200": 0.11384073291811173,
          "long_tail_recall@12": 0.014628687227600107,
          "map@12": 0.011751458255019531,
          "users": 48507,
          "long_tail_users": 32206
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 38603,
        "tail_articles": 34742,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 26.231729625025764,
      "evaluate_seconds": 11.382811167044565,
      "shuffle_map@12": 0.0018034972224148659,
      "shuffle_delta": -0.007733303242354404,
      "process_peak_rss_bytes": 2436366336
    },
    "cooccurrence": {
      "aggregate": {
        "precision@12": 0.006937983957937026,
        "recall@12": 0.03124941335401324,
        "dcg@12": 0.04168354018965425,
        "idcg@12": 2.006818144678601,
        "ndcg@12": 0.02075279068426277,
        "eligibility_recall_ceiling@12": 0.9504571966697397,
        "candidate_recall@100": 0.10234431880196662,
        "candidate_recall_ceiling@12|100": 0.10234431880196662,
        "candidate_recall@200": 0.13973991887515635,
        "candidate_recall_ceiling@12|200": 0.1397382095198389,
        "long_tail_recall@12": 0.00576334940933053,
        "map@12": 0.01242249881105517,
        "coverage@12": 0.27127425329637594,
        "evaluated_users": 72019,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 47432
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.0038951740954973344,
          "recall@12": 0.014464882906719967,
          "dcg@12": 0.022911232901644075,
          "idcg@12": 2.0272627990318357,
          "ndcg@12": 0.009782035348441642,
          "eligibility_recall_ceiling@12": 0.955329583263724,
          "candidate_recall@100": 0.06744523764123425,
          "candidate_recall_ceiling@12|100": 0.06744523764123425,
          "candidate_recall@200": 0.10383865150735119,
          "candidate_recall_ceiling@12|200": 0.10383865150735119,
          "long_tail_recall@12": 0.0,
          "map@12": 0.004967797171486288,
          "users": 23512,
          "long_tail_users": 15226
        },
        "returning": {
          "precision@12": 0.008412875117680609,
          "recall@12": 0.03938510263343187,
          "dcg@12": 0.050782731831184244,
          "idcg@12": 1.9969083437601105,
          "ndcg@12": 0.026070464410855348,
          "eligibility_recall_ceiling@12": 0.948095484883858,
          "candidate_recall@100": 0.11926037620092222,
          "candidate_recall_ceiling@12|100": 0.11926037620092222,
          "candidate_recall@200": 0.15714174950479404,
          "candidate_recall_ceiling@12|200": 0.15713921160179847,
          "long_tail_recall@12": 0.008488082630049236,
          "map@12": 0.016035893680858365,
          "users": 48507,
          "long_tail_users": 32206
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 38603,
        "tail_articles": 34742,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 24.01347533299122,
      "evaluate_seconds": 10.508305542054586,
      "shuffle_map@12": 0.003267993024740793,
      "shuffle_delta": -0.009154505786314377,
      "process_peak_rss_bytes": 2436366336
    },
    "hybrid": {
      "aggregate": {
        "precision@12": 0.008753477091693395,
        "recall@12": 0.045787091055591644,
        "dcg@12": 0.06025446394424166,
        "idcg@12": 2.006818144678601,
        "ndcg@12": 0.03401310269087124,
        "eligibility_recall_ceiling@12": 0.9504571966697397,
        "candidate_recall@100": 0.12034492294706133,
        "candidate_recall_ceiling@12|100": 0.12034492294706133,
        "candidate_recall@200": 0.1630997996218331,
        "candidate_recall_ceiling@12|200": 0.1630989317952873,
        "long_tail_recall@12": 0.017769544592494847,
        "map@12": 0.023943384303590286,
        "coverage@12": 0.773696344843665,
        "evaluated_users": 72019,
        "excluded_empty_truth_users": 0,
        "long_tail_users": 47432
      },
      "segments": {
        "cold_start": {
          "precision@12": 0.004600487694227061,
          "recall@12": 0.018620549507259603,
          "dcg@12": 0.026444665851754572,
          "idcg@12": 2.0272627990318357,
          "ndcg@12": 0.011963650895482528,
          "eligibility_recall_ceiling@12": 0.955329583263724,
          "candidate_recall@100": 0.07426730765726422,
          "candidate_recall_ceiling@12|100": 0.07426730765726422,
          "candidate_recall@200": 0.11439851864622581,
          "candidate_recall_ceiling@12|200": 0.11439851864622581,
          "long_tail_recall@12": 0.0,
          "map@12": 0.006192404979592056,
          "users": 23512,
          "long_tail_users": 15226
        },
        "returning": {
          "precision@12": 0.010766487311109737,
          "recall@12": 0.05895508175558098,
          "dcg@12": 0.07664253108404738,
          "idcg@12": 1.9969083437601105,
          "ndcg@12": 0.044700770668960575,
          "eligibility_recall_ceiling@12": 0.948095484883858,
          "candidate_recall@100": 0.14267936726836983,
          "candidate_recall_ceiling@12|100": 0.14267936726836983,
          "candidate_recall@200": 0.18670597024253688,
          "candidate_recall_ceiling@12|200": 0.18670468176870836,
          "long_tail_recall@12": 0.026170435295013835,
          "map@12": 0.03254752444554601,
          "users": 48507,
          "long_tail_users": 32206
        }
      },
      "validity": {
        "recommendations": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "candidates": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        },
        "eligible_articles": 38603,
        "tail_articles": 34742,
        "candidate_100": {
          "ineligible_positions": 0,
          "ineligible_users": 0,
          "ineligible_article_ids": []
        }
      },
      "recommend_seconds": 47.71791441703681,
      "evaluate_seconds": 11.104859290993772,
      "shuffle_map@12": 0.002893317862978309,
      "shuffle_delta": -0.021050066440611977,
      "process_peak_rss_bytes": 2436366336
    }
  },
  "oracle_candidate_union_recall": {
    "recent+decayed": 0.1873042414102883,
    "recent+repeat": 0.2185500917270799,
    "recent+cosine": 0.21882937923838688,
    "recent+cooccurrence": 0.22759636668629743,
    "decayed+repeat": 0.20709497629770288,
    "decayed+cosine": 0.20856848002521775,
    "decayed+cooccurrence": 0.21549536160868216,
    "repeat+cosine": 0.1544765033337472,
    "repeat+cooccurrence": 0.16250283502458188,
    "cosine+cooccurrence": 0.1505153329287918,
    "all_five_sources_union": 0.2637812957787298
  },
  "paired_hybrid_minus_source": {
    "recent": {
      "ap@12": {
        "users": 72019,
        "baseline_mean": 0.006604104344810876,
        "new_mean": 0.023943384303590286,
        "absolute_improvement": 0.01733927995877941,
        "relative_improvement": 2.6255308901052743,
        "lower": 0.016422329340367997,
        "upper": 0.01822266717882232,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 72019,
        "baseline_mean": 0.09892932564536591,
        "new_mean": 0.12034492294706133,
        "absolute_improvement": 0.02141559730169541,
        "relative_improvement": 0.21647370142261319,
        "lower": 0.019392100365799376,
        "upper": 0.023400572169725607,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 72019,
        "baseline_mean": 0.1675792021498753,
        "new_mean": 0.1630997996218331,
        "absolute_improvement": -0.004479402528042202,
        "relative_improvement": -0.02673006238588024,
        "lower": -0.006715124216355201,
        "upper": -0.002319889244746223,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "decayed": {
      "ap@12": {
        "users": 72019,
        "baseline_mean": 0.006617032388932694,
        "new_mean": 0.023943384303590286,
        "absolute_improvement": 0.017326351914657593,
        "relative_improvement": 2.618447499763905,
        "lower": 0.016444293702549333,
        "upper": 0.01820914949845978,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 72019,
        "baseline_mean": 0.10287431255098593,
        "new_mean": 0.12034492294706133,
        "absolute_improvement": 0.01747061039607541,
        "relative_improvement": 0.16982480818442147,
        "lower": 0.015512357431369332,
        "upper": 0.019285673379771506,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 72019,
        "baseline_mean": 0.16170268984956115,
        "new_mean": 0.1630997996218331,
        "absolute_improvement": 0.0013971097722719366,
        "relative_improvement": 0.008639990921435673,
        "lower": -0.0006980838508090434,
        "upper": 0.0035026483230033182,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "repeat": {
      "ap@12": {
        "users": 72019,
        "baseline_mean": 0.0239588388706441,
        "new_mean": 0.023943384303590286,
        "absolute_improvement": -1.545456705381282e-05,
        "relative_improvement": -0.000645046579145734,
        "lower": -0.00031550913803859147,
        "upper": 0.0002959050701682999,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 72019,
        "baseline_mean": 0.0937465379679695,
        "new_mean": 0.12034492294706133,
        "absolute_improvement": 0.026598384979091838,
        "relative_improvement": 0.2837265839958777,
        "lower": 0.02534926410042811,
        "upper": 0.02788074797435773,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 72019,
        "baseline_mean": 0.1267727369061715,
        "new_mean": 0.1630997996218331,
        "absolute_improvement": 0.036327062715661614,
        "relative_improvement": 0.2865526421705987,
        "lower": 0.034902611199610814,
        "upper": 0.03776059454852756,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cosine": {
      "ap@12": {
        "users": 72019,
        "baseline_mean": 0.00953680046476927,
        "new_mean": 0.023943384303590286,
        "absolute_improvement": 0.01440658383882102,
        "relative_improvement": 1.5106307290418464,
        "lower": 0.013563570066240909,
        "upper": 0.015258241849561675,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 72019,
        "baseline_mean": 0.07366122095543202,
        "new_mean": 0.12034492294706133,
        "absolute_improvement": 0.046683701991629314,
        "relative_improvement": 0.6337622616909216,
        "lower": 0.04532369333309238,
        "upper": 0.048020041813508975,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 72019,
        "baseline_mean": 0.11057535936210842,
        "new_mean": 0.1630997996218331,
        "absolute_improvement": 0.05252444025972466,
        "relative_improvement": 0.4750103509744825,
        "lower": 0.05101155017962706,
        "upper": 0.053993184664101995,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    },
    "cooccurrence": {
      "ap@12": {
        "users": 72019,
        "baseline_mean": 0.01242249881105517,
        "new_mean": 0.023943384303590286,
        "absolute_improvement": 0.011520885492535117,
        "relative_improvement": 0.9274209374270433,
        "lower": 0.01064621552868092,
        "upper": 0.012423598474596056,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@100": {
        "users": 72019,
        "baseline_mean": 0.10234431880196662,
        "new_mean": 0.12034492294706133,
        "absolute_improvement": 0.018000604145094714,
        "relative_improvement": 0.17588278817826103,
        "lower": 0.0167207165245549,
        "upper": 0.019288605599722904,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      },
      "candidate_recall@200": {
        "users": 72019,
        "baseline_mean": 0.13973991887515635,
        "new_mean": 0.1630997996218331,
        "absolute_improvement": 0.02335988074667672,
        "relative_improvement": 0.16716684061872425,
        "lower": 0.022017458052544063,
        "upper": 0.024679043460745786,
        "confidence": 0.95,
        "iterations": 2000,
        "seed": 42
      }
    }
  },
  "elapsed_seconds": 260.3377051249845,
  "process_peak_rss_bytes": 2436366336
}
```

Decision: Development result only; no W12 outcomes accessed.

## R3 results summary and selection — 2026-12-10T02:00:17+05:30

Command: `python scripts/summarize_baselines.py --subset-run outputs/r3/20261210-014303-665715/results.json --full-run outputs/r3/20261210-014610-412180/results.json`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "selected_profile": "A",
  "subset_means": {
    "A": {
      "recent": {
        "map@12": 0.00655617907903015,
        "precision@12": 0.004901342367253032,
        "recall@12": 0.021073941626947913,
        "ndcg@12": 0.012677363755916807,
        "candidate_recall@100": 0.10366459237469466,
        "candidate_recall@200": 0.16692101424226066,
        "coverage@12": 0.0005392674448399045,
        "long_tail_recall@12": 0.0
      },
      "decayed": {
        "map@12": 0.006635542956538485,
        "precision@12": 0.0048475638869801205,
        "recall@12": 0.021149831038210432,
        "ndcg@12": 0.01275057039808606,
        "candidate_recall@100": 0.1035612196337855,
        "candidate_recall@200": 0.1604339259465294,
        "coverage@12": 0.0005392674448399045,
        "long_tail_recall@12": 0.0
      },
      "repeat": {
        "map@12": 0.021296145577645264,
        "precision@12": 0.008035122465263153,
        "recall@12": 0.03952134944011534,
        "ndcg@12": 0.030209375084965573,
        "candidate_recall@100": 0.08743835905744395,
        "candidate_recall@200": 0.11670540068165218,
        "coverage@12": 0.4870235899245256,
        "long_tail_recall@12": 0.024513924252540408
      },
      "cosine": {
        "map@12": 0.007146070188998036,
        "precision@12": 0.00391513512797723,
        "recall@12": 0.018313274204480732,
        "ndcg@12": 0.01196420571335507,
        "candidate_recall@100": 0.06230541312188518,
        "candidate_recall@200": 0.09561913393730596,
        "coverage@12": 0.7143147953320494,
        "long_tail_recall@12": 0.014091329693685548
      },
      "cooccurrence": {
        "map@12": 0.01109226604887712,
        "precision@12": 0.006534925778004866,
        "recall@12": 0.02846423859190551,
        "ndcg@12": 0.018945063879561557,
        "candidate_recall@100": 0.08781524346763826,
        "candidate_recall@200": 0.12044403761701737,
        "coverage@12": 0.2823120139713016,
        "long_tail_recall@12": 0.00990523615498983
      },
      "hybrid": {
        "map@12": 0.02037666992653595,
        "precision@12": 0.007560596460082965,
        "recall@12": 0.03910535296328502,
        "ndcg@12": 0.02909016333983562,
        "candidate_recall@100": 0.10330125733886476,
        "candidate_recall@200": 0.1436795693277301,
        "coverage@12": 0.5846182394406185,
        "long_tail_recall@12": 0.019959051805525343
      }
    },
    "B": {
      "recent": {
        "map@12": 0.006456746075697212,
        "precision@12": 0.0046585743057190356,
        "recall@12": 0.020936892131269726,
        "ndcg@12": 0.012430455427511838,
        "candidate_recall@100": 0.10089067109626632,
        "candidate_recall@200": 0.1593511956319366,
        "coverage@12": 0.0005392674448399045,
        "long_tail_recall@12": 0.0
      },
      "decayed": {
        "map@12": 0.006102960917514721,
        "precision@12": 0.004633298642706323,
        "recall@12": 0.01947459183144731,
        "ndcg@12": 0.011907544838489485,
        "candidate_recall@100": 0.09179051131061633,
        "candidate_recall@200": 0.14407273998143266,
        "coverage@12": 0.0005392674448399045,
        "long_tail_recall@12": 0.0
      },
      "repeat": {
        "map@12": 0.019568467947643206,
        "precision@12": 0.007893200299622762,
        "recall@12": 0.03914502854980397,
        "ndcg@12": 0.02856462629898324,
        "candidate_recall@100": 0.08743835905744395,
        "candidate_recall@200": 0.11670540068165218,
        "coverage@12": 0.4856818368650499,
        "long_tail_recall@12": 0.02386236576437885
      },
      "cosine": {
        "map@12": 0.007208260433611668,
        "precision@12": 0.004082895415705619,
        "recall@12": 0.019231292758255285,
        "ndcg@12": 0.012262714276421395,
        "candidate_recall@100": 0.059946269906555404,
        "candidate_recall@200": 0.08865954288475845,
        "coverage@12": 0.7697231016347669,
        "long_tail_recall@12": 0.015772826087385543
      },
      "cooccurrence": {
        "map@12": 0.011116316207557314,
        "precision@12": 0.006553783764652501,
        "recall@12": 0.028986460090659655,
        "ndcg@12": 0.01899442135210268,
        "candidate_recall@100": 0.08814721099797183,
        "candidate_recall@200": 0.12168353463831427,
        "coverage@12": 0.3231726485648189,
        "long_tail_recall@12": 0.01047160320281868
      },
      "hybrid": {
        "map@12": 0.009359442072659664,
        "precision@12": 0.006847193660852009,
        "recall@12": 0.034485877445619546,
        "ndcg@12": 0.018162679079832735,
        "candidate_recall@100": 0.09863113692682855,
        "candidate_recall@200": 0.13671104503572454,
        "coverage@12": 0.6375291932838966,
        "long_tail_recall@12": 0.017574942269372933
      }
    }
  },
  "reports": {
    "Subset": 3,
    "Full": 3
  }
}
```

Decision: Development comparisons reported honestly; W12 remains sealed; no R4 implemented.

## R3 results summary and selection — 2026-12-10T02:00:51+05:30

Command: `python scripts/summarize_baselines.py --subset-run outputs/r3/20261210-014303-665715/results.json --full-run outputs/r3/20261210-014610-412180/results.json`

Python 3.12.15 / Darwin arm64

Configuration and versions:

```json
{
  "config": {
    "prepared_dir": "data/processed/r1",
    "output_dir": "outputs/r3",
    "label_weeks": [
      9,
      10,
      11
    ],
    "ranking_k": 12,
    "candidate_ks": [
      100,
      200
    ],
    "head_fraction": 0.1,
    "bootstrap_iterations": 2000,
    "bootstrap_seed": 42,
    "confidence": 0.95,
    "shuffle_seed": 42,
    "full_pilot_max_seconds": 1800,
    "full_pilot_max_rss_gib": 8.0,
    "profiles": {
      "A": {
        "recent_days": 7,
        "decay_half_life": 7.0,
        "repeat_strategy": "recency",
        "cosine_days": 56,
        "cooccurrence_days": 28,
        "cooccurrence_half_life": 7.0,
        "neighbours": 30,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "repeat",
          "cosine",
          "cooccurrence",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          2,
          4,
          2,
          3,
          1
        ],
        "quotas_100": [
          10,
          40,
          25,
          20,
          5
        ],
        "quotas_200": [
          20,
          80,
          50,
          40,
          10
        ]
      },
      "B": {
        "recent_days": 14,
        "decay_half_life": 14.0,
        "repeat_strategy": "frequency",
        "cosine_days": 77,
        "cooccurrence_days": 42,
        "cooccurrence_half_life": 14.0,
        "neighbours": 60,
        "block_size": 32,
        "max_block_nnz": 3000000,
        "priority": [
          "cosine",
          "cooccurrence",
          "repeat",
          "decayed",
          "recent"
        ],
        "quotas_12": [
          5,
          3,
          1,
          2,
          1
        ],
        "quotas_100": [
          45,
          30,
          5,
          15,
          5
        ],
        "quotas_200": [
          90,
          60,
          10,
          30,
          10
        ]
      }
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
  "selected_profile": "A",
  "subset_means": {
    "A": {
      "recent": {
        "map@12": 0.00655617907903015,
        "precision@12": 0.004901342367253032,
        "recall@12": 0.021073941626947913,
        "ndcg@12": 0.012677363755916807,
        "candidate_recall@100": 0.10366459237469466,
        "candidate_recall@200": 0.16692101424226066,
        "coverage@12": 0.0005392674448399045,
        "long_tail_recall@12": 0.0
      },
      "decayed": {
        "map@12": 0.006635542956538485,
        "precision@12": 0.0048475638869801205,
        "recall@12": 0.021149831038210432,
        "ndcg@12": 0.01275057039808606,
        "candidate_recall@100": 0.1035612196337855,
        "candidate_recall@200": 0.1604339259465294,
        "coverage@12": 0.0005392674448399045,
        "long_tail_recall@12": 0.0
      },
      "repeat": {
        "map@12": 0.021296145577645264,
        "precision@12": 0.008035122465263153,
        "recall@12": 0.03952134944011534,
        "ndcg@12": 0.030209375084965573,
        "candidate_recall@100": 0.08743835905744395,
        "candidate_recall@200": 0.11670540068165218,
        "coverage@12": 0.4870235899245256,
        "long_tail_recall@12": 0.024513924252540408
      },
      "cosine": {
        "map@12": 0.007146070188998036,
        "precision@12": 0.00391513512797723,
        "recall@12": 0.018313274204480732,
        "ndcg@12": 0.01196420571335507,
        "candidate_recall@100": 0.06230541312188518,
        "candidate_recall@200": 0.09561913393730596,
        "coverage@12": 0.7143147953320494,
        "long_tail_recall@12": 0.014091329693685548
      },
      "cooccurrence": {
        "map@12": 0.01109226604887712,
        "precision@12": 0.006534925778004866,
        "recall@12": 0.02846423859190551,
        "ndcg@12": 0.018945063879561557,
        "candidate_recall@100": 0.08781524346763826,
        "candidate_recall@200": 0.12044403761701737,
        "coverage@12": 0.2823120139713016,
        "long_tail_recall@12": 0.00990523615498983
      },
      "hybrid": {
        "map@12": 0.02037666992653595,
        "precision@12": 0.007560596460082965,
        "recall@12": 0.03910535296328502,
        "ndcg@12": 0.02909016333983562,
        "candidate_recall@100": 0.10330125733886476,
        "candidate_recall@200": 0.1436795693277301,
        "coverage@12": 0.5846182394406185,
        "long_tail_recall@12": 0.019959051805525343
      }
    },
    "B": {
      "recent": {
        "map@12": 0.006456746075697212,
        "precision@12": 0.0046585743057190356,
        "recall@12": 0.020936892131269726,
        "ndcg@12": 0.012430455427511838,
        "candidate_recall@100": 0.10089067109626632,
        "candidate_recall@200": 0.1593511956319366,
        "coverage@12": 0.0005392674448399045,
        "long_tail_recall@12": 0.0
      },
      "decayed": {
        "map@12": 0.006102960917514721,
        "precision@12": 0.004633298642706323,
        "recall@12": 0.01947459183144731,
        "ndcg@12": 0.011907544838489485,
        "candidate_recall@100": 0.09179051131061633,
        "candidate_recall@200": 0.14407273998143266,
        "coverage@12": 0.0005392674448399045,
        "long_tail_recall@12": 0.0
      },
      "repeat": {
        "map@12": 0.019568467947643206,
        "precision@12": 0.007893200299622762,
        "recall@12": 0.03914502854980397,
        "ndcg@12": 0.02856462629898324,
        "candidate_recall@100": 0.08743835905744395,
        "candidate_recall@200": 0.11670540068165218,
        "coverage@12": 0.4856818368650499,
        "long_tail_recall@12": 0.02386236576437885
      },
      "cosine": {
        "map@12": 0.007208260433611668,
        "precision@12": 0.004082895415705619,
        "recall@12": 0.019231292758255285,
        "ndcg@12": 0.012262714276421395,
        "candidate_recall@100": 0.059946269906555404,
        "candidate_recall@200": 0.08865954288475845,
        "coverage@12": 0.7697231016347669,
        "long_tail_recall@12": 0.015772826087385543
      },
      "cooccurrence": {
        "map@12": 0.011116316207557314,
        "precision@12": 0.006553783764652501,
        "recall@12": 0.028986460090659655,
        "ndcg@12": 0.01899442135210268,
        "candidate_recall@100": 0.08814721099797183,
        "candidate_recall@200": 0.12168353463831427,
        "coverage@12": 0.3231726485648189,
        "long_tail_recall@12": 0.01047160320281868
      },
      "hybrid": {
        "map@12": 0.009359442072659664,
        "precision@12": 0.006847193660852009,
        "recall@12": 0.034485877445619546,
        "ndcg@12": 0.018162679079832735,
        "candidate_recall@100": 0.09863113692682855,
        "candidate_recall@200": 0.13671104503572454,
        "coverage@12": 0.6375291932838966,
        "long_tail_recall@12": 0.017574942269372933
      }
    }
  },
  "reports": {
    "Subset": 3,
    "Full": 3
  }
}
```

Decision: Development comparisons reported honestly; W12 remains sealed; no R4 implemented.

## R3 implementation decisions and completion notes — 2026-12-10 (Asia/Kolkata)

- Existing suite before implementation: 153 passed in 1.99s; dependency metadata
  had no broken requirements. Final verification entries above record 181 passing
  tests and a clean dependency check after the R3 additions.
- No R1/R2 correctness defect was found; their implementation and metric definitions
  remain unchanged. Recommendation-level canaries extend all six actual sources.
- Validated synthetic algorithms before two declared subset bundles, then selected
  bundle A by mean development hybrid MAP@12. Full W9 passed the pilot budget and
  full W10/W11 completed without additional parameter selection.
- Cooccurrence is raw distinct-customer pair counts in a lookback, weighted by
  last-purchase decay on query seeds; it does not infer baskets or sessions.
- Fitted graphs are bounded sparse blocks with per-row top-neighbour pruning.
  Vectorised item mapping precedes customer grouping. The source-list LRU is
  bounded to 128 users and tied to one exact fitted cutoff/population/config.
- Hybrid K-specific quotas mean candidate@100 must use the actual K=100 pool,
  rather than the K=200 prefix. A controlled runner regression test verifies this.
- Full runs add oracle source-union recall diagnostics; their candidate budgets
  exceed 200 and are explicitly not reported as equal-budget retrieval gains.
- Negative/inconclusive hybrid comparisons remain in the results. No W12 outcomes
  were read, no final.yaml was created, and no R4 model was implemented.
- Arrow emitted sandbox CPU-cache sysctl warnings; every data/model/evaluation
  assertion completed. Outputs and per-user scores remain Git-ignored.
