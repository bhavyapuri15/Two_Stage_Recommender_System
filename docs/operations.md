# Serving and operational notes

## What runs

The API serves the R7 development-selected repeat-recency/popularity predictor.
It expands each saved personal prefix with the shared historical-popularity list,
removes overlap and returns the first K (1..200). It calls the same
`final_system.expand_predictions` used by offline final inference. Source ordering
already resolves recency/count ties by original article ID; serving preserves it.
It does not reinterpret mixed classical ranks as purchase probabilities.

The full-feature two-tower/FAISS/LightGBM implementation remains a development
alternative through `TwoStageRecommender`, not a second production model chosen
using W12. The final model uses no embedding dimension, learned feature schema or
booster. Scores are JSON null. Existing users can also use popularity completion;
`fallback_used` means any returned slot required completion, while `personalized`
means a historical prefix exists. A syntactically valid unseen customer gets the
shared fallback rather than an error or a random embedding.

## Artifacts and startup

`python scripts/export_serving.py` verifies the saved R7 config, prediction and
verification hashes. It reads only W1-W11 to certify historical eligibility and
writes a standalone ignored bundle. Runtime requires no raw data, outcome tree,
Git checkout or full customer registry. The bundle contains:

| File | Purpose |
| --- | --- |
| manifest.json | Model role/version, cutoff, empty learned schema and checksums |
| config.json | Exact frozen configuration bytes and development rationale |
| personal.parquet | Ordered original article-ID prefixes for history customers |
| fallback.json | Historical popularity completion order |
| eligible.parquet | Complete pre-cutoff eligible catalogue |

Checksums detect accidental corruption; they are not digital signatures against
a malicious bundle publisher. Trust the producer and protect artifact storage.
Load once per worker during FastAPI lifespan; incompatible files fail startup.
`HM_ARTIFACT_DIR` overrides `configs/serving.toml`. Multiple workers replicate
artifact memory; the measured reference uses one worker.

Export refuses to overwrite a destination. For a refresh, prepare a new versioned
bundle from newly permitted data, validate it separately and deploy atomically.
Keep the prior version for rollback. R7's consumed final ledger and artifacts
are never overwritten by a refresh or a deployment test. Refreshes require new
forward-looking evaluation data; do not reopen W12.

## HTTP contract

| Endpoint | Contract |
| --- | --- |
| GET /health | Ready model version/role and artifact load duration;503 if not ready |
| GET /model-info | Architecture, budget, exclusive cutoff, schema version, null embedding dimension |
| GET /recommend/{customer_id}?k=12 |64 lowercase hex ID; K1..200; ordered fixed-width article IDs, null scores, flags and processing milliseconds |
| POST /recommend/batch | JSON customer_ids:1..100 distinct IDs, optional integer k; same service and input order |
| GET /docs and /openapi.json | Generated Swagger documentation and request/response schemas |

Successful recommendation responses are200; invalid IDs/bodies/K are422;
not-ready responses503; unexpected internal failures return a generic500.
Request processing time excludes client/network effects. Batch time covers the
whole handler, not a promise of per-customer latency. Unknown *valid* IDs are a
normal200 fallback path. No HTTP request triggers artifact loading or training.

## Logs and monitoring

Structured application logs include route template, HTTP status, duration, model
version, number of returned articles and fallback-query count. They exclude raw
customer IDs and request bodies. Run Uvicorn with `--no-access-log`, because its
default URL log would contain IDs. Do not expose the demo API directly to the
internet; authentication, authorization, TLS, abuse controls and a privacy review
would be required for a real customer-facing deployment. Responses intentionally
return the caller's requested customer ID; this demo is not an identity service.

For production, monitor error rate and latency percentiles by version; readiness
failures; fallback rate by historical-activity segment; output coverage and
popularity drift; artifact age and feature freshness. Set alerts from a measured
baseline, not thresholds invented from this short local benchmark. Keep logs
bounded and apply an appropriate retention policy. Store aggregate monitoring,
not raw recommendation histories, unless there is a defined business need.

The snapshot is historical, not a live catalogue. Inventory/availability and
privacy-safe online features would need their own point-in-time contract. Batch
refreshes must record the effective cutoff. Refresh popularity more frequently
only after defining a reproducible evaluation/update policy.

Horizontal replicas can share the same immutable bundle; they do not share in-
process memory. Profile memory and CPU before increasing worker count. A bounded
cache keyed by model version, customer and K may help repeated requests but is
not implemented because current inference is small; invalidate it on refresh.
Health checks and graceful lifecycle cleanup are implemented; distributed
orchestration, cloud deployment and business SLAs are not claimed.

## Docker verification

The Python3.12 CPU image pins the base digest and serving-only dependency closure.
The build context is deny-by-default and excludes datasets, credentials, outputs,
Git history and personal documents. A non-root UID10001 reads a mounted bundle;
use a read-only root filesystem and temporary /tmp. Docker healthcheck calls
/health. No Compose or Kubernetes is required. The R8 report records actual build,
container and workload verification; do not infer a production capacity guarantee.

Official references: [FastAPI lifespan](https://fastapi.tiangolo.com/advanced/events/),
[response models](https://fastapi.tiangolo.com/tutorial/response-model/),
[Pydantic fields](https://docs.pydantic.dev/latest/concepts/fields/),
[Docker bind mounts](https://docs.docker.com/engine/storage/bind-mounts/).
