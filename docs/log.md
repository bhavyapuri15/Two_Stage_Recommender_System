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
