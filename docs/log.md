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
