# H&M Two-Stage Recommendation System

Predict the 12 articles a customer is most likely to purchase in the following
week using the Kaggle H&M Personalized Fashion Recommendations dataset.
This internship portfolio project prioritises mathematical correctness,
reproducibility, evaluation integrity and explainable engineering.

**Current milestone: R0.** Repository and environment setup are implemented.
All three required CSVs are downloaded locally, and their headers are verified.
Row integrity checks and safe temporal data preparation are deferred to R1.
There are no trained models or recommendation results yet. R1–R8 are not
implemented. See [the measured log](docs/log.md) for verification status.

## Environment

Validated on macOS 15.5 / Apple Silicon with Python 3.12.15. The `.venv` directory
isolates project dependencies from the system Python. The shell's default
`python3` was 3.14.0; use the explicit interpreter when creating the environment.

From this repository root:

```bash
/opt/homebrew/bin/python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --no-cache-dir -r requirements.txt -c requirements.lock.txt
python -m pip install --no-cache-dir --no-build-isolation --no-deps -e .
python scripts/check_setup.py --allow-missing-data --log
```

On another machine, substitute an installed Python 3.12 executable for the
Homebrew path. Do not recreate `.venv` on every session; just activate it.
`deactivate` leaves the environment. Editable installation (`-e .`) makes the
`src/recsys` package importable while edits remain immediately available.

`requirements.txt` pins direct dependencies and installation tools;
`requirements.lock.txt` pins their resolved transitive dependencies. Install
with both files as above. This is a version snapshot validated on this Mac,
not a universal or hash-verified lock. Future GPU environments will be tested
separately. When intentionally changing dependencies, update direct pins, then
regenerate the snapshot using:

```bash
python -m pip freeze --all --exclude-editable > requirements.lock.txt
```

| Dependency | R0 purpose |
| --- | --- |
| NumPy | Numeric arrays and deterministic synthetic smoke checks |
| pandas | Tabular data interface; synthetic checks only in R0 |
| PyArrow | Columnar data and synthetic in-memory Parquet round-trip |
| SciPy | Sparse array compatibility check |
| pytest | Automated setup and safety checks |
| Kaggle | Official competition file download CLI |
| six | Explicit workaround for Kaggle 2.2.5's undeclared runtime import |
| pip / setuptools | Pinned installation and editable package build tools |

PyTorch, FAISS, LightGBM and FastAPI will be added when their milestones require
them. Kaggle itself pulls some notebook-related dependencies; no notebook server
or notebook workflow has been configured.

## Prepare the three CSVs

1. Sign in to Kaggle and review/accept the
   [H&M competition rules](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/rules).
   Rule acceptance must be completed by you in your browser.
2. Activate `.venv`, run `kaggle auth login` in your terminal, and finish the
   browser sign-in. This uses Kaggle's documented OAuth flow; no token needs to
   be pasted into chat or stored in this repository.
3. Download only the three CSVs with the loop below. Do not omit `-f`: an
   all-files download also includes unnecessary image data.

```bash
source .venv/bin/activate
kaggle auth login
for file in articles.csv customers.csv transactions_train.csv; do
  kaggle competitions download h-and-m-personalized-fashion-recommendations \
    -f "$file" -p data/raw --unzip || break
done
python scripts/check_setup.py --log
```

The official CLI's `--unzip` extracts automatically compressed CSV downloads.
The target files must be directly under `data/raw/`:
`articles.csv`, `customers.csv`, `transactions_train.csv`.
If using the [competition data page](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/data)
instead, download those three files individually and extract them there manually.
For an HTTP 401, repeat sign-in; for an HTTP 403, check rule acceptance and account
access. Neither error means the dataset was successfully prepared.

If OAuth cannot be used, Kaggle also supports an API token saved outside the repo
at `~/.kaggle/access_token`, or a legacy key file at `~/.kaggle/kaggle.json`.
Generate these in [Kaggle API settings](https://www.kaggle.com/settings/api),
store them locally, and restrict the file with `chmod 600`. Never paste secrets
into chat, shell commands/history, notebooks or Git.
See the official [authentication documentation](https://github.com/Kaggle/kaggle-cli/blob/main/docs/README.md)
and [download command reference](https://github.com/Kaggle/kaggle-cli/blob/main/docs/competitions.md).

R0 checks only file presence and required headers. It does **not** inspect rows,
count transactions, calculate distributions, identify date ranges or certify
download completeness. Keep raw CSVs untouched. Do not open purchase outcomes in
notebooks: R1 must first isolate W12 and provide safe development loaders.

## Verification and everyday commands

```bash
source .venv/bin/activate
python -m pip check
python -m pytest -q
python scripts/check_setup.py --allow-missing-data --log  # Environment only if CSVs absent
python scripts/check_setup.py --log                     # Requires all three CSV headers
git status --short
```

The checker runs `pip check` and pytest, reports dependency versions, and checks
the CSV headers specified in `configs/setup.toml`. Without `--allow-missing-data`,
absent CSVs cause a nonzero exit. With the flag, missing files are explicitly
reported as pending; malformed headers still fail. `--log` appends actual output
and the configuration to `docs/log.md`. Review and commit that log after relevant
runs; it intentionally makes the working tree dirty.

Tests use synthetic data. One checks a `(2, 3)` matrix multiplied by a `(3,)`
vector, giving a `(2,)` result, and round-trips two string article IDs through
Parquet to verify leading zeros survive. Others check headers without decoding
purchase rows, missing/invalid files, Kaggle CLI startup, and Git ignore rules.
These are environment checks, not the future recommendation leakage tests.

## Repository layout

```text
hm-2stagerecsys/
├── AGENTS.md                 Permanent project and evaluation instructions
├── README.md                 Setup, commands and milestone status
├── .gitignore                Data, credential, environment and artifact exclusions
├── .python-version           Python minor version selection
├── requirements.txt          Direct dependency pins
├── requirements.lock.txt     Resolved environment snapshot
├── pyproject.toml            Package installation and pytest configuration
├── configs/setup.toml        R0 file/header expectations
├── data/raw/                 Original CSVs; ignored except the directory marker
├── data/processed/           Reserved for R1; ignored except the directory marker
├── src/recsys/               Python package; R0 header verification only
├── scripts/check_setup.py    Setup verification and automatic logging
├── tests/test_setup.py       Synthetic environment and setup checks
├── notebooks/               Reserved for safe development EDA in R1
└── docs/
    ├── design/R0-setup.md    Architecture, assumptions, alternatives and checks
    └── log.md                Observed commands, results and decisions
```

The existing checkout is the project root; no nested `hm-recsys` directory is
needed. Raw/processed datasets, credentials, `.venv`, checkpoints and large
generated artifacts must never be committed.

## Evaluation contract and roadmap

[AGENTS.md](AGENTS.md) is the complete permanent contract. Use the final 12
transaction weeks, with W9–W11 for rolling development and W12 held out. Candidates,
features, retrieval artifacts, ID maps and vocabularies must obey each example's
own cutoff; labels are obtained separately. Static metadata is not assumed to be
historically available. A reproducible approximately 10% customer subset must
preserve each selected customer's complete allowed history. Unknown customers
receive a popularity fallback. Never fabricate evaluation numbers.

R1 prepares data and safe EDA; R2 defines temporal evaluation and leakage tests;
R3 implements classical baselines; R4 adds two-tower retrieval; R5 adds logQ
correction; R6 adds LambdaRank; R7 runs the frozen final evaluation and analysis;
R8 adds serving and reproducibility documentation. Do not create `configs/final.yaml`
until it represents the committed, frozen final evaluation configuration.
