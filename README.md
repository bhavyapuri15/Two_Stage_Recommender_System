# H&M Two-Stage Recommendation System

Predict the 12 articles a customer is most likely to purchase in the following
week using the Kaggle H&M Personalized Fashion Recommendations dataset.
This internship portfolio project prioritises mathematical correctness,
reproducibility, evaluation integrity and explainable engineering.

**Current milestone: R7.** Audited development comparisons and retrained
feature ablations select repeat-purchase retrieval with historical-popularity
fallback. The learned two-stage alternatives remain measured project components.
The one-time full-history W12 evaluation is complete: MAP@12=0.024010
(95% customer-bootstrap interval0.023141-0.024877), recall@12=0.045130.
See [the experimental report](docs/R7-report.md) for the frozen configuration,
limitations and completed final-run status. Serving remains R8 work.
See [measured milestone results](docs/results.md), [the public R1 guide](docs/R1-guide.md),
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

PyTorch 2.9.1 and FAISS CPU 1.13.2 support neural retrieval; LightGBM 4.6.0
supports R6 ranking. FastAPI remains deferred to R8. The educational notebook adds schema checks, missingness/duplicate diagnostics,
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
the separate R7 frozen-run workflow. Ordinary development access remains sealed;
`configs/final.yaml` records the committed final choice.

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

## R4 neural retrieval

Read [the R4 design](docs/design/R4.md) and the R4 section of
[measured results](docs/results.md). Two independent ID towers use a 64-dimensional
lookup, Linear/ReLU/Linear and L2-normalized output. The reference uses no static
metadata or behavioural aggregates: historical availability is unverified, and
cutoff aggregates would include targets when misused as event-time features.
Optional categorical/numerical tower interfaces and training-only preprocessing
are tested but not enabled in the reference CLI or retriever.

```bash
source .venv/bin/activate
python -m pytest -q
python scripts/train_two_tower.py --config configs/two_tower.toml
# One bounded schedule extension, documented after the five-epoch diagnostic:
python scripts/train_two_tower.py --config configs/two_tower_extended.toml
python scripts/summarize_two_tower.py --run outputs/r4/EXTENDED_RUN/results.json \
  --reference-run outputs/r4/REFERENCE_RUN/results.json
```

Replace run paths with the paths printed by training. Each fold starts from a new
model; checkpoint selection uses development Candidate Recall@200. The runner
first verifies synthetic eight-pair learnability, then recomputes R3 recent,
repeat and hybrid on the same subset. The combined pool has a fixed total budget
at each K=12/100/200. Neither decreasing loss nor toy overfitting establishes a
real-data improvement. See actual results before selecting a retriever.

`PurchaseDataset` supplies only pre-cutoff ID pairs, preserving record multiplicity.
In-batch cross-entropy masks off-diagonal copies of the target item; other known
positives may still be false negatives. All-same-item batches skip the optimizer.
No logQ correction exists. Unknown customers use R3 historical popularity and
unknown article index 0 is excluded. Exact retrieval scores bounded query chunks;
checkpoints and vector files validate fold/history/maps and model identity.

Local CPU defaults to matrix multiplication. On this Mac the pinned Torch and
FAISS wheels load conflicting OpenMP runtimes; the FAISS backend therefore runs
IndexFlatIP in a subprocess that does not import Torch. This is tested against
matrix search and adds startup/I/O overhead. Linux uses direct IndexFlatIP.
Do not suppress the conflict with `KMP_DUPLICATE_LIB_OK`.

For remote GPU training, open [the GPU notebook](notebooks/two_tower_gpu.ipynb).
Run `python scripts/export_r4_development.py` locally and upload the resulting
ignored `outputs/r4-development.zip` privately. It contains only subset W1–W11
and minimal calendar/loader metadata, never the heldout tree. In a Python 3.12
CUDA runtime, set notebook repository/data paths, install and verify dependencies,
then run all training cells. The macOS lock is not a CUDA lock; the notebook saves
the actual resolved remote environment. No GPU run is claimed by the template.

Download run artifacts privately to ignored `outputs/r4-gpu/` for CPU inference:

```python
from pathlib import Path
from recsys.folds import build_dataset
from recsys.two_tower import load_checkpoint
from recsys.retrieval import NeuralRetriever, load_vectors

inputs = build_dataset(9, subset=True)
folder = Path("outputs/r4/RUN/W9")
model, record = load_checkpoint(folder / "best.pt", inputs)  # CPU state
checked = load_vectors(folder / "article-vectors.npz", inputs, model)
retriever = NeuralRetriever(model, inputs, backend="matrix")
ranked = retriever.recommend(customer_ids, 200)
```

Checkpoints contain optimizer state for inspection; exact interrupted-training
resume and RNG restoration are not implemented. Keep data, model weights,
original-ID maps and remote environment bundles out of Git. Run the R4 summarizer
after any R3 summarizer, which rebuilds its historical report.

## R5 sampling correction

Read [the R5 design](docs/design/R5.md) and the R5 section of
[measured results](docs/results.md). The sampler shuffles purchase rows uniformly,
so `ArticleSampling` estimates `Q(article)=training_count/number_of_pairs` from
that fold's actual encoded pair column. Duplicates remain rows. Unknown and
zero-count articles cannot be looked up for correction; no smoothing or clipping
is applied to valid empirical probabilities.

The loss optionally subtracts `batch_log_q[None, :]` from the already temperature-
scaled `(B,B)` logits, including positive columns, before the existing duplicate
mask and cross-entropy. A `(B,)` vector broadcasts as `(1,B)` without allocating
another full correction matrix. Inference still uses unit-vector similarity;
there is no inference-time popularity adjustment. Marginal-Q sampled softmax is
an approximation for finite, masked batches sampled without replacement.

```bash
source .venv/bin/activate
python scripts/run_logq_ablation.py --verify-only
python scripts/run_logq_ablation.py --config configs/logq.toml
python scripts/summarize_logq.py --run outputs/r5/RUN/results.json
```

The runner trains both arms freshly for W9/W10/W11. It verifies equal initial
weights, training-pair/Q identities, every epoch's pair order and classical
comparator metrics. Architecture, optimizer, seed, batch size, temperature, epoch
budget, eligible catalogue, query population and best-CR200 selection policy stay
fixed. Each arm may select a different epoch under the same policy. These remain
development-selected estimates; a positive metric or interval is not a final-test
claim.

Head/tail definitions match R2: historical top10% of eligible articles by count
is head, with ID ties; the rest is tail. Segment recall excludes customers with
no relevant segment items and reports their counts. Overall recall keeps unseen
and ineligible truth; their prevalence is reported separately. Paired intervals
align customer IDs within each fold. Output popularity measures repeated item
occurrences across user lists; coverage instead counts distinct returned items.

The fixed-budget combined pool keeps 200 unique eligible items and preserves
source evidence, including scores from overlapping sources. Ignored batched
Parquet exports contain neural cosine (null for popularity fallback), source
membership/rank/score fields and a cutoff/model identity sidecar. R6 must rebuild
candidates and features for each training label week's own cutoff; these later
evaluation artifacts cannot be reused backwards. No LightGBM model is implemented.

The existing CPU/CUDA core supports the same ablation on a validated GPU runtime
by copying `configs/logq.toml`, changing device/output paths, and calling the R5
runner. The R4 notebook remains its separately labelled R4 template. No remote
GPU result is implied by either workflow. Run the R5 summarizer last if rebuilding
historical R3/R4 reports.

## R6 historical features and ranking

Read [the R6 design](docs/design/R6.md) and the R6 section of
[measured results](docs/results.md). Stage1 uses recent-popularity200, the strongest
existing candidate-recall source. Stage2 compares its original order, a repeat
heuristic, a LightGBM binary classifier and LambdaRank on exactly those candidates.
Do not assume the newest model wins: R3 hybrid/repeat use different pools and
remain stronger external end-to-end benchmarks in the measured run.

```bash
source .venv/bin/activate
python -m pip check
python -m pytest -q
python scripts/prepare_rank_data.py --config configs/ranking.toml
python scripts/train_ranker.py --data-run outputs/r6/RUN
python scripts/summarize_ranking.py --run outputs/r6/RUN/ranking/results.json \
  --baseline-report outputs/r3/R3_SUBSET_RUN/results.json
```

Replace RUN with the new timestamp printed by preparation and the R3 report path
with your selected-profile subset run. Training refuses existing model folders;
prepare a fresh run to reproduce the whole experiment. All datasets/checkpoints,
feature tables, boosters and detailed predictions stay under ignored outputs/.

W7–W11 each get their own pre-label-week history, source graphs, fixed-two-epoch
logQ neural model and45 numeric features. No own-label checkpoint selection is
used when generating training examples. W9 ranker fits W7/W8 labels; W10 fits
W8/W9; W11 fits W9/W10. Relevance labels are attached only after prediction-side
candidates/features exist. No ground-truth item is inserted into a pool.

Features comprise retrieval ranks/scores/presence and neural cosine; historical
customer counts/recency/mean price; item counts/buyers/decay/mean price; prior pair
counts/recency; and historical price compatibility. Missing scores/prices/recencies
remain NaN. Identifiers, label week and labels are not model features. Static
category/colour/customer snapshots remain excluded because historical availability
is unverified. Trees need no standardization or one-hot encoding here.

Queries are contiguous (customer,label_week) groups. Binary fits all candidate
rows; LambdaRank skips groups with no relevance contrast. Native early stopping
uses returning mixed-relevance validation groups, while final R2 metrics retain
all users and full truth. Cold customers share the existing popularity order.
Oracle MAP/recall ceilings reorder only retrieved items diagnostically; they never
enter inference. Original article IDs break score ties deterministically.

Prediction-only use, with the matching run/config and pre-cutoff inputs:

```python
from pathlib import Path
import json, tomllib
from recsys.folds import build_dataset
from recsys.point_in_time import RetrievalContext
from recsys.ranking import RankerArtifact, TwoStageRecommender

run = Path("outputs/r6/RUN")
config = json.loads((run / "config.json").read_text())
profile = tomllib.loads(Path(config["classical_config"]).read_text())["profiles"][config["classical_profile"]]
inputs = build_dataset(9, subset=True)
context = RetrievalContext(inputs, config, profile, run / "W9/retrieval")
ranker = RankerArtifact(run / "ranking/W9/binary")
# Explicit query IDs; the pipeline never reads outcome purchases.
predictions = TwoStageRecommender(context, ranker).recommend(customer_ids, k=12)
```

Artifacts validate model hashes, ordered feature schema/settings and temporal
use. Model loading alone does not enable W12. Gain/split importance and native
TreeSHAP diagnostics are descriptive, not causal evidence. The one-fold feature
ablation is deliberately limited; comprehensive system analysis and a frozen
final-test workflow are documented in R7. No serving API exists.

## R7 experiments and frozen final workflow

Read [the R7 design](docs/design/R7.md) and [experimental report](docs/R7-report.md).
The report distinguishes subset comparisons, full-history corroboration and final
holdout results. Thirteen systems are reconstructed with history/population and
metric checks. Twenty-four retrained removals cover retrieval, popularity/recency,
repeat and price compatibility for both tree objectives on W9-W11. Paired customer
intervals are computed within each fold. Error cases use anonymous public aliases.

```bash
python scripts/run_experiments.py --config configs/experiments.toml
python scripts/report_experiments.py --run outputs/r7/RUN/results.json
```

Development mean MAP selects the simpler repeat-first system. The final full-history
predictor preserves R3 recency/count/article-ID ordering and historical-popularity
fallback. Unused neural/ranker components are explicitly disabled in final.yaml.
The W10/W11 point-in-time label contract still applies if a learned ranker is used;
the chosen identity ordering needs no learned-ranker fit.

The final workflow requires committed code/configuration and a clean tree:

```bash
python scripts/final_evaluation.py verify
python scripts/final_evaluation.py prepare
python scripts/final_evaluation.py evaluate  # one-time access, never repeat/reset
python scripts/final_evaluation.py status    # safe read-only ledger inspection
```

Verification binds passing checks to the exact commit/configuration. Preparation
reads W1-W11 only and predicts all R1 customer registry IDs (attributes unused).
Compact repeat prefixes plus a shared fallback losslessly define each customer's
200-list. Predictions, query registry and hashes are saved before outcome access.
W12 purchasers identify the evaluation population only after predictions exist.

An exclusive durable ledger is claimed before any heldout partition read. Existing
claims, including failures after access, cannot be overwritten by the CLI. Do not
delete the ledger or repeat the test. The final ledger is **completed**. Read completed scores from the saved JSON;
the ordinary R1/R2/R6 W12 development guards continue to reject access. Only the
frozen system is scored in this final run. Deployment remains R8 work.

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
| `src/recsys/two_tower.py` / `training.py` / `retrieval.py` | R4 ID towers, masked objective, optimization and exact search |
| `scripts/train_two_tower.py` / `summarize_two_tower.py` | Independent development training, measured comparisons and curves |
| `notebooks/two_tower_gpu.ipynb` / `scripts/export_r4_development.py` | Remote template and private subset-only transfer |
| `tests/test_two_tower.py` / `test_retrieval.py` / `test_training.py` / `test_r4_delivery.py` | Learnability, vector equivalence, artifacts and leakage checks |
| `src/recsys/sampling.py` / `retrieval_analysis.py` / `candidate_export.py` | R5 historical Q, head/tail/exposure analysis and source-preserving candidate exports |
| `configs/logq.toml` / `scripts/run_logq_ablation.py` / `summarize_logq.py` | Controlled correction ablation, audited pairing and measured report |
| `tests/test_logq.py` | Independent arithmetic, objective parity, canaries, segments and CPU ablation |
| `src/recsys/features.py` / `point_in_time.py` | R6 historical statistics, fixed-cutoff retrieval and labelled-pair preparation |
| `src/recsys/ranking.py` / `interpretability.py` | Groups, LightGBM artifacts, Stage2 inference and native TreeSHAP diagnostics |
| `scripts/prepare_rank_data.py` / `train_ranker.py` / `summarize_ranking.py` | R6 data lineage, controlled experiments and measured reports |
| `configs/ranking.toml` / `tests/test_ranking.py` | R6 configuration, manual feature/group checks and leakage/integration tests |
| `src/recsys/experiments.py` / `scripts/run_experiments.py` / `report_experiments.py` | R7 audited comparisons, retrained removals, error analysis and public report |
| `src/recsys/final_system.py` / `scripts/final_evaluation.py` / `configs/final.yaml` | Frozen inference, commit-bound checks, compact predictions and durable once-only outcome evaluation |
| `tests/test_experiments.py` / `test_final_evaluation.py` | R7 hand diagnostics, freeze/tamper/ledger checks and synthetic end-to-end final workflow |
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
