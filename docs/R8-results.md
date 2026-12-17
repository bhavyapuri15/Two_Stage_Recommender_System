# R8 measured serving and deployment results

The served model is the R7 development-selected repeat-recency/popularity predictor. Neural retrieval, FAISS and LightGBM remain measured development alternatives. Their latency is not represented by these API benchmarks. No W12 outcomes were reopened; the original config, completed ledger and saved result hashes remain unchanged.

## Verified artifacts and API

- Model version: `frozen_final-repeat-v1-0bba5fe8937de719`, role `frozen_final`; candidate budget200, default ranking K12.
- The standalone serving bundle contains original config bytes,467,943 personal prefixes, historical popularity completion and39,828 eligible IDs. It is approximately33MiB on disk; raw transactions, outcomes and registry attributes are absent.
- Runtime verifies checksums, original frozen provenance, schema, dates, ID widths, uniqueness and eligibility; lifespan loads once per process. Null scores avoid implying calibrated purchase probabilities.
- Health, model-info, single and bounded batch endpoints use Pydantic validation and generated Swagger/OpenAPI. Application logs contain route templates and counts, not raw IDs. Uvicorn access logs are disabled.
- Full R0-R8 verification: **273 tests passed**, pip check passed and all3 CSV headers passed strict setup checks. New API cases cover lifecycle, known/cold users, K bounds, invalid bodies/IDs, batches, corrupt/incompatible artifacts, safe errors, logging and no dataset/outcome IO.
- Actual frozen-prediction/API integration: **63 parity checks** over21 queries at K12/100/200, including a cold query. Saved source predictions are the reference, not label outcomes.
- A separate historical_rebuild command reproduces the frozen algorithm from the exact recorded W1-W11 hash, without private prediction files or W12 labels. On this dataset all four config/prefix/fallback/catalogue files match the original serving bundle byte-for-byte. Synthetic demo artifacts are explicitly labelled and never silently substituted for missing trained data.

## Fixed benchmark workload

Actual runs: `outputs/r8/benchmarks/20261217-180001-764027/results.json` and `outputs/r8/benchmarks/20261217-180133-999290/results.json`. Seed42, warmups50, 10,000 single requests at concurrency8, 1,000 batch requests at concurrency4, batch size32, K12. Query mix75% historical-prefix and25% deterministic cold IDs; known query sample256. Same frozen snapshot, one Uvicorn worker. A prior1,000-request pilot verified the harness; the fixed expanded workload below is the reported comparison, not the fastest run chosen retrospectively.

Client/host hardware: `{'platform': 'macOS-15.5-arm64-arm-64bit', 'machine': 'arm64', 'cpu': 'Apple M4', 'logical_cpus': 10}`. Docker server: `Linux-6.12.65-linuxkit-aarch64-with-glibc2.36` under Docker Desktop. The benchmark source hashes, dependency versions, configuration and Git version are saved with each run. Both reported runs measured API source at commit `8dc49da7dc47bdb7b87937ae807d8b2a50378ac0`; later historical-rebuild support changes artifact-role acceptance, not the selected predictor's ordering.

| Environment | Route | Requests | Concurrency | Batch | p50 ms | p95 ms | p99 ms | Requests/s | Errors |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| macOS localhost | single | 10,000 | 8 | 1 | 2.123 | 2.295 | 2.589 | 3515.4 | 0 |
| macOS localhost | batch | 1,000 | 4 | 32 | 2.158 | 2.815 | 3.402 | 1634.2 | 0 |
| Docker Desktop localhost | single | 10,000 | 8 | 1 | 2.716 | 4.392 | 6.597 | 2661.2 | 0 |
| Docker Desktop localhost | batch | 1,000 | 4 | 32 | 2.830 | 9.090 | 17.945 | 1008.9 | 0 |

Host process spawn-to-ready: **2.220s**. Server artifact loading: host **1.756s**, container **1.783s**. Container process spawn-to-ready was not measured by the existing-server workload. Host process RSS after workload: **396.56MiB**, a point-in-time reading rather than peak memory. Container RSS was not separately measured.

HTTP time includes response transfer and client JSON decoding; time waiting for a client concurrency slot is excluded. This is a closed-loop local workload with warm connections. Request rate counts HTTP requests; batch customer recommendation rate is a different quantity and is not presented as individual-request throughput. The measured workloads last seconds, so tail estimates and rates can vary with scheduling and host load.

Direct-model timing separates lookup from candidate completion/topK. Feature generation and learned ranking are zero because the chosen runtime does not execute those stages. Native direct lookup/completion means are 0.000137/0.004094ms. These direct timings omit Pydantic, scheduling and serialization; exact serialization cost is not isolated by subtracting timers.

**These are small local measurements, not production-scale capacity, an SLA or business impact.** Docker and native runs occurred separately; differences are observations rather than an isolated estimate of virtualization overhead.

## Docker verification

- Build and startup completed on Linux/ARM64; base Python3.12 image is digest-pinned. Verified image ID `sha256:0ce79dd58ac64307f4fc32b7095f0f52582c549382d597219d66ddd7c3340075`.
- Container health `healthy`, UID10001, read-only root filesystem and read-only artifact mount.
- No raw data, Torch, FAISS or LightGBM in the image. Deny-by-default build context excludes outputs, data, credentials, Git history and personal documents.
- The localhost-published container served the same frozen version and all benchmark responses matched the offline reference. No sampled customer IDs appeared in server logs.
- Docker verified locally; no cloud deployment, autoscaling, authentication/TLS gateway or online experiment is claimed.

## Reproduce and inspect

```bash
python scripts/export_serving.py
# Fresh authorized data, no private R7 predictions and no W12 evaluation:
python scripts/export_serving.py --rebuild-history --output outputs/r8/rebuilt-bundle
python scripts/benchmark_api.py --config configs/benchmark.toml
python scripts/benchmark_api.py --config configs/benchmark.toml --base-url http://127.0.0.1:8001
python scripts/check_serving.py --docker-container hm-recsys-r8-verify
python scripts/summarize_serving.py --host-run outputs/r8/benchmarks/20261217-180001-764027/results.json --docker-run outputs/r8/benchmarks/20261217-180133-999290/results.json
```

Exports refuse overwrite; choose a new output path. Detailed measurements and raw query/response artifacts remain ignored. The protected final ledger is not reset or consumed again. See the README for exact startup/Docker commands and operations.md for refresh, monitoring and limitations.

![Measured local API latency](figures/r8/latency.png)
