# H&M Two-Stage Recommendation System

Predict the 12 articles a customer is most likely to purchase in the following
week using the Kaggle H&M Personalized Fashion Recommendations dataset.
This internship portfolio project prioritises mathematical correctness,
reproducibility, evaluation integrity and explainable engineering.

**Current milestone: R3.** Six classical baselines, development-fold comparisons,
paired bootstrap intervals and recommendation-level leakage tests are implemented.
W12 remains sealed. Neural retrieval and learned ranking (R4–R8) are not implemented.
See [measured results](docs/R1-results.md), [the implementation guide](docs/R1-guide.md),
[the design](docs/design/R1.md) and [the run log](docs/log.md).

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

| Dependency | Purpose |
| --- | --- |
| NumPy | Vectorized week assignment, range checks and analysis |
| pandas | Compact metadata and development-only analysis |
| PyArrow | Streaming CSV parsing, typed columns and compressed Parquet |
| SciPy | Sparse array compatibility check |
| pytest | Automated setup and safety checks |
| Kaggle | Official competition file download CLI |
| six | Explicit workaround for Kaggle 2.2.5's undeclared runtime import |
| pip / setuptools | Pinned installation and editable package build tools |
| Matplotlib | Labelled static EDA figures |
| nbformat / nbclient / ipykernel | Reproducible notebook creation and execution |

PyTorch, FAISS, LightGBM and FastAPI will be added when their milestones require
them. The educational notebook adds schema checks, missingness/duplicate diagnostics,
outlier inspection, category charts, an article-level correlation heatmap and
lossless type comparisons, with explanations before each code cell. No diagnostic
flag removes or imputes observations.

Notebook execution uses the project interpreter and a temporary local
kernel specification; no notebook server is required.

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
notebooks. R1 now isolates W12; use `load_development` for analysis.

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

## Reproduce R1

From the repository root with `.venv` activated:

```bash
python -m pip check
python -m pytest -q
python scripts/prepare_data.py --config configs/data.toml
python scripts/run_eda.py --config configs/data.toml
python scripts/execute_notebook.py
```

Preparation refuses to overwrite an existing result. On this prepared checkout,
start with `run_eda.py`; to rebuild, copy `configs/data.toml`, choose a fresh
`output_dir`, and pass that config to preparation and EDA. Keep the original
prepared data until the new run is verified. The included notebook uses the
default paths; update its setup cell for a nondefault run. Preparation/EDA/notebook
commands append real results or failures to `docs/log.md`.

```python
from pathlib import Path
from recsys.data import load_development

root = Path("data/processed/r1")
full = load_development(root)                  # W1–W11 only
subset = load_development(root, subset=True)   # Complete allowed sampled histories
week_nine = load_development(root, subset=True, weeks=[9])
```

`iter_development` yields one Parquet part at a time when materialization is too
large. Week 12 requests fail. Metadata is stored for inspection, not certified
as historically safe features. No globally fitted model ID mapping exists.

## R2 evaluation framework

Read [R2 design](docs/design/R2.md) for exact metric definitions and conventions,
and [development fold checks](docs/R2-results.md) for measured populations.

```bash
python -m pytest -q
python scripts/check_evaluation.py --config configs/evaluation.toml
```

The checker runs dependency/tests and audits W9–W11 in subset and full mode,
including historical ranker cutoffs. It logs counts, not model performance.
`configs/evaluation.toml` records ranking K=12, candidate Ks=100/200, head
fraction=0.10 and paired-bootstrap settings for future experiments.

```python
from recsys.folds import build_dataset, load_ground_truth, evaluation_population

prediction_inputs = build_dataset(9, subset=True)  # Loads W1–W8 only
labels = load_ground_truth(9, subset=True)          # Evaluation-side W9 purchases
population = evaluation_population(prediction_inputs, labels)
# Fit future models using prediction_inputs alone; labels remain evaluator-only.
```

`ranker_training_inputs(9)` returns separate W7 and W8 input objects with their
own cutoffs. Maps reserve 0 for unknowns, fit only history and preserve original
IDs. Unknown customers are marked for R3's future popularity fallback. Static
metadata attributes are excluded until historical availability is established.

`recsys.metrics.evaluate_rankings` returns per-user and macro metrics, coverage,
tail segment size and eligibility diagnostics. Missing predictions are empty;
duplicate predictions retain their original positions. Ineligible recommendations
or candidates fail by default. `paired_bootstrap_ci` aligns ID-keyed per-user
scores within a single fold. Do not pool repeated customer-week rows as if they
were independent. No real recommender performance is claimed by R2 tests.

The final fold can be described with `get_fold(12)`. All dataset/outcome access
for W12 raises `FinalTestAccessError` before reading the source; R7 must supply
an explicit frozen-run workflow. No `configs/final.yaml` exists yet.

## R3 classical baselines

Read [the baseline design](docs/design/R3.md) and [measured development results](docs/results.md).
`BaselineSuite` fits recent popularity, time-decayed popularity, repeat purchase,
item-cosine CF, recency-weighted cooccurrence and an ordered-quota hybrid using
only R2 `PredictionInputs`. No label purchases are used during fitting.

```python
from recsys.folds import build_dataset
from recsys.baselines import BaselineSuite
import tomllib

config = tomllib.loads(open("configs/baselines.toml").read())
inputs = build_dataset(9, subset=True)
models = BaselineSuite(inputs, config["profiles"]["A"])
# customer_ids is an explicit batch of original customer IDs to score.
ranked = models.recommend("hybrid", customer_ids, k=200)
# Each Candidate preserves article_id, score and source/rank/score provenance.
```

```bash
python -m pytest -q
python scripts/run_baselines.py --config configs/baselines.toml --mode subset
# Select the bundle using mean development hybrid MAP, then run full data:
python scripts/run_baselines.py --config configs/baselines.toml --mode full --profile A
python scripts/summarize_baselines.py --subset-run outputs/r3/RUN/results.json --full-run outputs/r3/FULL_RUN/results.json
```

Replace the result paths with the paths printed by each run. Results are macro
averages over each fold's full label-purchaser population, including cold-start
customers. Subset and full tasks have different eligible catalogues. The hybrid
uses separate K=12/100/200 quotas; actual candidate pools at each K are evaluated.
Sparse item graphs are built in bounded blocks and pruned per source item.
Cold personalised users and short source lists use historical popularity fallback.
No raw similarity scores from unlike sources are added in the hybrid.

Per-user scores and exact artifact/config/hash reports stay in ignored `outputs/r3/`.
Each completed fold appends actual metrics and paired intervals to `docs/log.md`.
Bootstrap intervals are within-fold; development search results are not an unbiased
final-test estimate. The full W9 pilot gates later full folds by runtime and RSS.
The results report identifies the strongest methods without assuming the hybrid wins.

## Repository layout

| Path | Role |
| --- | --- |
| `configs/data.toml` | Paths, bounded CSV block size, storage and sampling settings, EDA parameters |
| `scripts/prepare_data.py` / `src/recsys/prepare.py` | Validated streaming preparation and run logging |
| `src/recsys/data.py` | Calendar, stable hash membership, safe development loaders and checked metadata joins |
| `scripts/run_eda.py` / `src/recsys/analysis.py` / `src/recsys/plots.py` | Descriptive calculations, fair I/O benchmark, report and figures |
| `notebooks/eda.ipynb` / `scripts/execute_notebook.py` | Executed teaching notebook and local execution runner |
| `src/recsys/runlog.py` | Commands, configurations, versions, measured results and decisions |
| `tests/test_data.py` / `tests/test_analysis.py` | Synthetic R1 correctness tests |
| `src/recsys/folds.py` / `src/recsys/metrics.py` | Point-in-time inputs, separate labels, metrics and paired uncertainty |
| `tests/test_folds.py` / `tests/test_metrics.py` / `tests/test_leakage.py` | Synthetic R2 correctness and canary tests |
| `scripts/check_evaluation.py` / `configs/evaluation.toml` | Logged development-fold verification and evaluation defaults |
| `src/recsys/baselines.py` / `configs/baselines.toml` | Six fitted classical sources and small development parameter search |
| `scripts/run_baselines.py` / `scripts/summarize_baselines.py` | Logged experiments, paired comparisons, figures and measured result tables |
| `tests/test_baselines.py` / `tests/test_leakage.py` | Hand-computed sparse/score examples and recommendation invariance canaries |
| `scripts/check_setup.py` / `tests/test_setup.py` | R0 environment/header checks retained |
| `data/raw/` | Original CSVs, ignored |
| `data/processed/r1/` | Metadata, development, subset and isolated heldout Parquet, ignored |
| `outputs/r1/` | Detailed EDA JSON and development-only benchmark CSV, ignored |
| `docs/design/`, `docs/R1-results.md`, `docs/R1-guide.md`, `docs/figures/r1/` | Architecture, measured report, teaching guide and small figures |
| `docs/log.md` | Actual verification and run history, including resolved failures |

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
