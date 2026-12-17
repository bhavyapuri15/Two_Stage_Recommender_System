# H&M Recommendation System: Retrieval, Ranking and Serving

A reproducible recommendation project that predicts 12 fashion articles a customer
may purchase next week. It implements classical retrieval, a PyTorch two-tower
model, LogQ sampling correction, point-in-time features and LightGBM ranking,
then serves the architecture selected by development experiments through FastAPI.

**R0–R8 complete locally.** The final selected predictor is **repeat-purchase
recency with historical-popularity fallback**. The learned alternatives did not
beat it on development MAP, so the API serves the simpler measured winner.
The one-time W12 evaluation is complete; deployment does not reopen its outcomes.
No cloud deployment, production capacity or online business uplift is claimed.

## Architecture and scope

A bounded candidate pool makes expensive ranking practical for a large catalogue.
Popularity alone lacks personalization; classical history and neural similarity
provide alternative retrieval signals. The implemented learned development path is:

```mermaid
flowchart LR
    A[Authorized CSVs] --> P[Validated Parquet / temporal history]
    P --> C[Classical retrieval]
    P --> N[Two-tower / optional LogQ / exact search]
    C --> K[200 eligible candidates]
    N --> K
    K --> F[45 point-in-time features]
    F --> R[Binary LightGBM / LambdaRank]
    R --> E[Rolling development evaluation]
    C --> E
```

The frozen serving path follows the development selection:

```mermaid
flowchart LR
    H[W1-W11 history] --> B[Ordered repeat prefixes + popularity]
    B --> V[Versioned / checksum-validated bundle]
    V --> S[FastAPI lifespan: load once]
    S --> Q[Validated single / batch request]
    Q --> T[Shared offline ordering / top-K / fallback]
    T --> J[Ranked original article IDs]
```

The API loads only the selected classical artifacts. It does not load unused
Torch, FAISS or LightGBM weights or claim their inference latency.

## Data and evaluation

Uses the [Kaggle H&M competition dataset](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/data)
under its applicable access/redistribution terms. Data and derived customer-level
artifacts are generated privately and excluded from Git and the Docker image.

- Final 12 transaction weeks: W1–W12. W9/W10/W11 are rolling development label
  weeks; W12 is the frozen final holdout.
- W1–W11 contain **3,146,652 purchase records**, **467,943 active customers** and
  **39,828 historically eligible articles**. The full customer registry has
  **1,371,980 IDs**. The stable customer-hash development sample is approximately 10%.
- Each candidate, feature, ID map and retrieval checkpoint uses strictly earlier
  history. Historical ranker examples have their own cutoffs; labels are separate.
- Preserve purchase multiplicity and fixed-width article IDs. Do not fit undated
  metadata vocabularies, silently impute values or insert ground-truth candidates.
- Full truth includes cold customers and historically ineligible purchased items.
  MAP@12 is primary. Recall, NDCG, precision, coverage, head/tail and candidate
  recall complement it. Paired customer bootstrap intervals are within each fold.

The two-tower uses 64-dimensional normalized outputs and in-batch cross-entropy,
masking duplicate target columns. LogQ subtracts historical log sampling probability
from training logits; inference retains normalized inner products. Exact matrix
search and FAISS IndexFlatIP are tested for agreement. On macOS, conflicting Torch
and FAISS OpenMP runtimes are isolated through a FAISS subprocess.

The 45 numeric tree features cover retrieval scores/ranks/provenance, historical
customer/article statistics, prior interactions and price compatibility. Missing
scores/prices remain NaN. LambdaRank groups contiguous `(customer, label_week)`
queries and uses NDCG-based early stopping; final system selection uses full-truth
MAP. See [methodology and measured results](docs/R7-report.md).

## Measured results

Subset W9–W11 means; identical populations and eligibility within each fold.
Different retrieval systems legitimately change candidate pools. R6 ranking
comparisons share the same recent-popularity200 pool.

| System | MAP@12 | Candidate recall@200 |
| --- | ---: | ---: |
| Recent popularity | 0.006556 | 0.166921 |
| Decayed popularity | 0.006636 | 0.160434 |
| **Repeat purchase** | **0.021296** | 0.116705 |
| Item cosine CF | 0.007146 | 0.095619 |
| Weighted co-occurrence | 0.011092 | 0.120444 |
| Classical hybrid | 0.020377 | 0.143680 |
| Two-tower without LogQ | 0.003302 | 0.047596 |
| Two-tower with LogQ | 0.004082 | 0.090041 |
| Classical + corrected neural | 0.019542 | 0.125894 |
| Pointwise LightGBM on recent200 | 0.012997 | 0.166921 |
| LambdaRank on recent200 | 0.007965 | 0.166921 |

R7 reconstructed 13 systems and retrained **24 feature removals**. Removing
popularity/recency raises LambdaRank mean MAP to **0.011627**, still below repeat.
Removing repeat evidence lowers pointwise MAP to **0.009764**. LogQ improves neural
candidate recall but has weak tail recall. Full-history repeat/hybrid development
means are **0.021767 / 0.021566**; their gap is uncertain in two folds. Simplicity
supports the repeat choice without claiming universal statistical dominance.

One-time **full-history W12** evaluation: **68,984 purchasing customers**. Predictions
were saved for every registry ID before reading outcomes; the ledger is completed.

| Metric | Result | 95% customer-bootstrap interval |
| --- | ---: | --- |
| MAP@12 | **0.024010** | [0.023141, 0.024877] |
| Recall@12 | 0.045130 | [0.043853, 0.046400] |
| Precision@12 | 0.008898 | [0.008663, 0.009134] |
| NDCG@12 | 0.033801 | [0.032807, 0.034795] |
| Candidate recall@200 | 0.134222 | [0.132175, 0.136134] |
| Long-tail recall@12 | 0.023628 | [0.022359, 0.024984] |

Coverage@12 is **0.628251**; all outputs passed eligibility checks. W12 and subset
development have different weeks/populations/catalogues. Read the
[experimental report](docs/R7-report.md) for oracle ceilings, segments, anonymous
error cases, confidence intervals and negative results.

Serving the frozen classical bundle on Apple M4, one Uvicorn worker, 10,000 warmed
single requests at concurrency 8 and 1,000 batches of 32 at concurrency 4:

| Environment | Single p50 / p95 / p99 ms | Single requests/s | Batch p95 ms |
| --- | --- | ---: | ---: |
| macOS localhost | 2.123 / 2.295 / 2.589 | 3515.4 | 2.815 |
| Docker Desktop localhost | 2.716 / 4.392 / 6.597 | 2661.2 | 9.090 |

Zero request errors; every response matched the offline reference. Host process
spawn-to-ready was **2.220 s**, artifact load **1.756 s**, and post-workload RSS
**396.56 MiB**. These short local closed-loop workloads are not production capacity
or latency guarantees. [Serving measurements](docs/R8-results.md) include workload,
versions, container verification and limitations.

## Setup and reproduce

Full ML environment validated on macOS/ARM64 with Python 3.12. The resolved full
lock is a platform snapshot; the smaller serving image is tested on Linux/ARM64.
CUDA training is supported by the earlier notebook workflow but no GPU run is claimed.

```bash
python3.12 -m venv .venv
source .venv/bin/activate
python -m pip install --no-cache-dir -r requirements.txt -c requirements.lock.txt
python -m pip install --no-cache-dir --no-build-isolation --no-deps -e .
python -m pip check
python -m pytest -q
```

**273 tests pass**, covering synthetic metrics, learnability, temporal leakage,
checkpoint cutoffs, query groups, holdout protection, serving/API parity and errors.

Obtain data using your authorized account after accepting the
[competition rules](https://www.kaggle.com/competitions/h-and-m-personalized-fashion-recommendations/rules).
Do not publish or share credentials, datasets or derived customer artifacts.

```bash
kaggle auth login
for file in articles.csv customers.csv transactions_train.csv; do
  kaggle competitions download h-and-m-personalized-fashion-recommendations \
    -f "$file" -p data/raw --unzip || break
done
python scripts/check_setup.py --log
python scripts/prepare_data.py --config configs/data.toml
python scripts/run_eda.py --config configs/data.toml
python scripts/execute_notebook.py
```

Preparation refuses overwrites. On an existing prepared checkout, reuse verified
data or choose a new output directory in a copied config. Core development commands:

```bash
python scripts/check_evaluation.py --config configs/evaluation.toml
python scripts/run_baselines.py --config configs/baselines.toml --mode subset
python scripts/train_two_tower.py --config configs/two_tower.toml
python scripts/run_logq_ablation.py --config configs/logq.toml
python scripts/prepare_rank_data.py --config configs/ranking.toml
python scripts/train_ranker.py --data-run outputs/r6/RUN
python scripts/run_experiments.py --config configs/experiments.toml
```

Replace `RUN` with the preparation output. R7 consolidation references the specific
verified prior runs in `configs/experiments.toml`; update those paths to your own
completed comparable runs. [Detailed reproduction](docs/reproduction.md) preserves
milestone commands, notebook/GPU instructions and artifact contracts.

`configs/final.yaml` is the committed frozen choice (JSON syntax valid as YAML1.2).
**Do not rerun final evaluation or delete/reset its consumed ledger.** R8 uses
saved predictions/results or reconstructs history-only serving artifacts.

## Run the API

With this checkout's private R7 artifacts available:

```bash
python scripts/export_serving.py
python -m uvicorn recsys.api:app --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
```

For a fresh clone with authorized prepared data but no private R7 predictions:

```bash
python scripts/export_serving.py --rebuild-history --output outputs/r8/rebuilt-bundle
HM_ARTIFACT_DIR=outputs/r8/rebuilt-bundle \
  python -m uvicorn recsys.api:app --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
```

Rebuild requires the recorded W1–W11 transaction-history hash and reads no W12
labels. The artifact role is `historical_rebuild`; no new test result is claimed.
Exports refuse overwrite; choose a new destination when needed.

A data-free API quickstart is explicitly synthetic:

```bash
python scripts/export_serving.py --demo --output outputs/r8/demo-bundle
HM_ARTIFACT_DIR=outputs/r8/demo-bundle \
  python -m uvicorn recsys.api:app --host 127.0.0.1 --port 8000 --workers 1 --no-access-log
```

In another terminal (the ID below is a known **synthetic demo** customer):

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/model-info
curl 'http://127.0.0.1:8000/recommend/0000000000000000000000000000000000000000000000000000000000000001?k=12'
curl -X POST http://127.0.0.1:8000/recommend/batch \
  -H 'Content-Type: application/json' \
  -d '{"customer_ids":["0000000000000000000000000000000000000000000000000000000000000001"],"k":12}'
```

Swagger: http://127.0.0.1:8000/docs. Valid unseen IDs receive popularity fallback.
K is 1–200; batches contain 1–100 distinct IDs. Article IDs retain leading zeros;
responses include model version, ordered IDs, null scores, fallback/personalization
flags and processing time. [API and operations](docs/operations.md) describe errors,
loading, refreshes and monitoring. This localhost demo has no authentication layer.

## Docker and benchmarks

```bash
docker build -t hm-recsys:r8 .
docker run --rm --name hm-recsys-demo -p 127.0.0.1:8000:8000 \
  --read-only --tmpfs /tmp:rw,noexec,nosuid,size=64m \
  --mount "type=bind,src=$PWD/outputs/r8/serving-bundle,dst=/artifacts,readonly" \
  hm-recsys:r8
```

Use the rebuilt/demo bundle path instead if needed. The image is CPU-only,
non-root, digest-pinned and contains no dataset or model artifacts. Its dependency
closure excludes Torch/FAISS/LightGBM because the selected predictor needs none.

Benchmark the real or rebuilt bundle (the two-user synthetic demo is too small
for the default workload):

```bash
python scripts/benchmark_api.py --config configs/benchmark.toml
# Existing container on localhost port 8000:
python scripts/benchmark_api.py --config configs/benchmark.toml --base-url http://127.0.0.1:8000
```

The default benchmark reference is `outputs/r8/serving-bundle`; pass `--artifact-dir`
for a rebuilt bundle and start the matching server. Model-version mismatch fails.

## Repository map and limitations

| Location | Purpose |
| --- | --- |
| src/recsys/data.py, prepare.py | Validated streaming ingestion, Parquet and safe development loaders |
| folds.py, metrics.py | Temporal interfaces, separate truth and user-level metrics/uncertainty |
| baselines.py | Six classical sources, bounded sparse item graphs and quotas |
| two_tower.py, training.py, retrieval.py, sampling.py | Neural objective, LogQ, checkpoints and exact matrix/FAISS search |
| features.py, point_in_time.py, ranking.py | Historical 45-feature pipeline, contiguous queries and tree inference |
| experiments.py, final_system.py | Segments, ablations, selected predictor and one-time holdout guard |
| serving.py, serving_artifacts.py, api.py | Standalone artifact validation, shared inference and HTTP transport |
| scripts/, configs/, tests/ | Reproducible entry points, pinned experiment settings and synthetic checks |
| notebooks/, docs/design/, docs/log.md | Educational EDA, GPU template, decisions and automatically logged runs |

Implicit purchases are not explicit dislike labels. Cold users fall back to
popularity; unseen articles are ineligible until a historical sale. The final
predictor is a static historical snapshot, with no live inventory integration.
Undated metadata is excluded. Sparse positives, short histories, one seed and
repeated development selection limit generalization. Local timings do not cover
internet traffic, fleet scale or online business impact. Authentication/TLS,
production monitoring, fresh-data evaluation and controlled rollout are future
production work.

See the [proposed A/B experiment](docs/online-experiment-proposal.md) and
[portfolio/interview material](docs/portfolio.md). No online experiment was conducted.
