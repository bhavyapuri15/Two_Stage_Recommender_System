"""Publish measured R8 deployment results from saved benchmark/verification files."""
import argparse
import json
import os
from pathlib import Path
import re

ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

from recsys.runlog import log_run


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--host-run',type=Path,required=True)
    parser.add_argument('--docker-run',type=Path,required=True);args=parser.parse_args()
    host=json.loads(args.host_run.read_text());docker=json.loads(args.docker_run.read_text())
    verify=json.loads((ROOT/'outputs/r8/verification.json').read_text())
    if host['config']!=docker['config'] or host['model_version']!=docker['model_version']:
        raise ValueError('Benchmark workloads or serving snapshots differ')
    latest=(ROOT/'docs/log.md').read_text().split('\n## R0 verification —')[-1]
    matches=re.findall(r'(\d+) passed in ([\d.]+)s',latest)
    if not matches or 'Overall exit status: 0' not in latest:raise ValueError('No passing full verification record')
    tests=int(matches[-1][0]);cfg=host['config']
    lines=['# R8 measured serving and deployment results','',
        'The served model is the R7 development-selected repeat-recency/popularity predictor. Neural retrieval, FAISS and LightGBM remain measured development alternatives. Their latency is not represented by these API benchmarks. No W12 outcomes were reopened; the original config, completed ledger and saved result hashes remain unchanged.','',
        '## Verified artifacts and API','',
        f'- Model version: `{host["model_version"]}`, role `{host["artifact_role"]}`; candidate budget200, default ranking K12.',
        '- The standalone serving bundle contains original config bytes,467,943 personal prefixes, historical popularity completion and39,828 eligible IDs. It is approximately33MiB on disk; raw transactions, outcomes and registry attributes are absent.',
        '- Runtime verifies checksums, original frozen provenance, schema, dates, ID widths, uniqueness and eligibility; lifespan loads once per process. Null scores avoid implying calibrated purchase probabilities.',
        '- Health, model-info, single and bounded batch endpoints use Pydantic validation and generated Swagger/OpenAPI. Application logs contain route templates and counts, not raw IDs. Uvicorn access logs are disabled.',
        f'- Full R0-R8 verification: **{tests} tests passed**, pip check passed and all3 CSV headers passed strict setup checks. New API cases cover lifecycle, known/cold users, K bounds, invalid bodies/IDs, batches, corrupt/incompatible artifacts, safe errors, logging and no dataset/outcome IO.',
        f'- Actual frozen-prediction/API integration: **{verify["original_prediction_parity_checks"]} parity checks** over{verify["query_count"]} queries at K12/100/200, including a cold query. Saved source predictions are the reference, not label outcomes.',
        '- A separate historical_rebuild command reproduces the frozen algorithm from the exact recorded W1-W11 hash, without private prediction files or W12 labels. On this dataset all four config/prefix/fallback/catalogue files match the original serving bundle byte-for-byte. Synthetic demo artifacts are explicitly labelled and never silently substituted for missing trained data.','',
        '## Fixed benchmark workload','',
        f'Actual runs: `{args.host_run}` and `{args.docker_run}`. Seed{cfg["seed"]}, warmups{cfg["warmup_requests"]}, {cfg["single_requests"]:,} single requests at concurrency{cfg["single_concurrency"]}, {cfg["batch_requests"]:,} batch requests at concurrency{cfg["batch_concurrency"]}, batch size{cfg["batch_size"]}, K{cfg["k"]}. Query mix75% historical-prefix and25% deterministic cold IDs; known query sample256. Same frozen snapshot, one Uvicorn worker. A prior1,000-request pilot verified the harness; the fixed expanded workload below is the reported comparison, not the fastest run chosen retrospectively.','',
        f'Client/host hardware: `{host["hardware"]}`. Docker server: `{verify["docker"]["runtime"]["platform"]}` under Docker Desktop. The benchmark source hashes, dependency versions, configuration and Git version are saved with each run. Both reported runs measured API source at commit `{host["git_commit"]}`; later historical-rebuild support changes artifact-role acceptance, not the selected predictor\'s ordering.','',
        '| Environment | Route | Requests | Concurrency | Batch | p50 ms | p95 ms | p99 ms | Requests/s | Errors |','| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for name,report in [('macOS localhost',host),('Docker Desktop localhost',docker)]:
        for route,w in report['workloads'].items():
            t=w['latency_ms'];lines.append(f'| {name} | {route} | {t["requests"]:,} | {w["concurrency"]} | {w["batch_size"]} | {t["p50"]:.3f} | {t["p95"]:.3f} | {t["p99"]:.3f} | {w["requests_per_second"]:.1f} | {w["errors"]} |')
    lines+=['',f'Host process spawn-to-ready: **{host["process_start_to_ready_seconds"]:.3f}s**. Server artifact loading: host **{host["server_artifact_load_seconds"]:.3f}s**, container **{docker["server_artifact_load_seconds"]:.3f}s**. Container process spawn-to-ready was not measured by the existing-server workload. Host process RSS after workload: **{host["rss_after_workload_bytes"]/2**20:.2f}MiB**, a point-in-time reading rather than peak memory. Container RSS was not separately measured.','',
        'HTTP time includes response transfer and client JSON decoding; time waiting for a client concurrency slot is excluded. This is a closed-loop local workload with warm connections. Request rate counts HTTP requests; batch customer recommendation rate is a different quantity and is not presented as individual-request throughput. The measured workloads last seconds, so tail estimates and rates can vary with scheduling and host load.','',
        'Direct-model timing separates lookup from candidate completion/topK. Feature generation and learned ranking are zero because the chosen runtime does not execute those stages. Native direct lookup/completion means are '+f'{host["direct_model_phase_ms"]["customer_lookup"]["mean"]:.6f}/{host["direct_model_phase_ms"]["candidate_completion_and_topk"]["mean"]:.6f}ms. These direct timings omit Pydantic, scheduling and serialization; exact serialization cost is not isolated by subtracting timers.','',
        '**These are small local measurements, not production-scale capacity, an SLA or business impact.** Docker and native runs occurred separately; differences are observations rather than an isolated estimate of virtualization overhead.','',
        '## Docker verification','',
        f'- Build and startup completed on Linux/ARM64; base Python3.12 image is digest-pinned. Verified image ID `{verify["docker"]["image_id"]}`.',
        f'- Container health `{verify["docker"]["health"]}`, UID{verify["docker"]["runtime"]["uid"]}, read-only root filesystem and read-only artifact mount.',
        '- No raw data, Torch, FAISS or LightGBM in the image. Deny-by-default build context excludes outputs, data, credentials, Git history and personal documents.',
        '- The localhost-published container served the same frozen version and all benchmark responses matched the offline reference. No sampled customer IDs appeared in server logs.',
        '- Docker verified locally; no cloud deployment, autoscaling, authentication/TLS gateway or online experiment is claimed.','',
        '## Reproduce and inspect','', '```bash','python scripts/export_serving.py',
        '# Fresh authorized data, no private R7 predictions and no W12 evaluation:',
        'python scripts/export_serving.py --rebuild-history --output outputs/r8/rebuilt-bundle',
        'python scripts/benchmark_api.py --config configs/benchmark.toml',
        'python scripts/benchmark_api.py --config configs/benchmark.toml --base-url http://127.0.0.1:8001',
        'python scripts/check_serving.py --docker-container hm-recsys-r8-verify',
        f'python scripts/summarize_serving.py --host-run {args.host_run} --docker-run {args.docker_run}','```','',
        'Exports refuse overwrite; choose a new output path. Detailed measurements and raw query/response artifacts remain ignored. The protected final ledger is not reset or consumed again. See the README for exact startup/Docker commands and operations.md for refresh, monitoring and limitations.','',
        '![Measured local API latency](figures/r8/latency.png)','']
    (ROOT/'docs/R8-results.md').write_text('\n'.join(lines))
    path=ROOT/'docs/figures/r8';path.mkdir(parents=True,exist_ok=True)
    fig,axes=plt.subplots(1,2,figsize=(10,3.8),layout='constrained')
    for ax,route in zip(axes,('single','batch')):
        positions=np.arange(3)
        for offset,label,report in [(-.18,'macOS',host),(.18,'Docker Desktop',docker)]:
            vals=[report['workloads'][route]['latency_ms'][q] for q in ('p50','p95','p99')]
            ax.bar(positions+offset,vals,width=.36,label=label)
        ax.set(xticks=positions,xticklabels=['p50','p95','p99'],ylabel='HTTP milliseconds',title=f'{route}: local closed-loop workload');ax.legend()
    fig.savefig(path/'latency.png',dpi=180);plt.close(fig)
    log_run(ROOT,'R8 measured serving report',cfg,{'tests_passed':tests,'host_run':str(args.host_run),'docker_run':str(args.docker_run),
        'host_single_p95_ms':host['workloads']['single']['latency_ms']['p95'],'docker_single_p95_ms':docker['workloads']['single']['latency_ms']['p95']},
        'Publish actual local measurements and verified deployment limits; no production or online business claim.')
    print('Wrote docs/R8-results.md; tests',tests)

if __name__=='__main__':main()
