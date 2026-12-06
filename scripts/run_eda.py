"""Run development-only R1 EDA, comparable I/O timing and labelled figures."""
import argparse
from datetime import datetime
import json
import os
from pathlib import Path
import resource
import sys
import time
import tomllib
from zoneinfo import ZoneInfo

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT / 'outputs/.matplotlib'))
os.environ.setdefault('XDG_CACHE_HOME', str(ROOT / 'outputs/.cache'))

import pandas as pd

from recsys.analysis import benchmark_loads, popularity, repeat_purchases, sparsity, weekly_analysis
from recsys.data import development_files, load_development, read_manifest
from recsys.plots import make_figures
from recsys.runlog import log_run


def percent(value):
    return 'undefined' if value is None else f'{value:.2%}'


def write_summary(report: dict, path: Path) -> None:
    overview, sparse, bench = report['overview'], report['sparsity'], report['benchmark']
    sample = report['sampling']
    lines = ['# R1 measured results', '', f'Generated: {report["timestamp"]}. Full W1–W11 unless explicitly labelled subset.', '',
             '## Data and preparation', '',
             f'- Full development shape: **{overview["shape"]}**; subset shape: **{sample["subset_shape"]}**.',
             f'- Distinct development customers: **{sparse["observed_users"]:,}**; articles: **{sparse["observed_articles"]:,}**.',
             f'- Development dates: **{overview["first_date"]} through {overview["last_date"]}** (inclusive).',
             f'- Selected customers: **{sample["selected_customers"]:,} / {sample["observed_customers"]:,} ({percent(sample["selected_customer_fraction"])})**.',
             f'- Selected transaction share: **{percent(sample["selected_transaction_fraction"])}**; all allowed selected-customer histories retained.',
             '- Preparation retains all five original fields and adds `week`; no deduplication or imputation.',
             '- Full ingestion row accounting is sealed with W12. Public counts intentionally exclude W12.',
             '', '| Metadata | Input rows | Output shape | String-frame MiB | Compact-frame MiB |',
             '| --- | ---: | --- | ---: | ---: |']
    for name, metadata in report['metadata'].items():
        lines.append(f'| {name} | {metadata["rows_before"]:,} | {metadata["shape"]} | {metadata["bytes_before"] / 2**20:.2f} | {metadata["bytes_after"] / 2**20:.2f} |')
    lines += ['', '## Memory and comparable loading', '',
              f'- Development DataFrame deep memory: **{overview["dataframe_bytes"] / 2**20:.2f} MiB**.',
              f'- Maximum ingestion Arrow transaction block: **{report["preparation_max_batch_bytes"] / 2**20:.2f} MiB** (not total process RAM).',
              f'- EDA process peak RSS: **{report["process_peak_rss_bytes"] / 2**20:.2f} MiB**.',
              f'- Same-row development CSV: **{bench["csv_bytes"] / 2**20:.2f} MiB**; Parquet: **{bench["parquet_bytes"] / 2**20:.2f} MiB**.',
              f'- Median CSV load: **{bench["median_seconds"]["csv"]:.4f} s**; Parquet: **{bench["median_seconds"]["parquet"]:.4f} s**; ratio: **{bench["csv_over_parquet_median_ratio"]:.2f}×**.',
              f'- Benchmark: {bench["conditions"]}; {bench["repeats"]} timed repeats per format. Not a cold-disk throughput claim.',
              '', '## Interaction patterns', '',
              f'- Distinct customer–article pairs: **{sparse["distinct_pairs"]:,}**; denominator: **{sparse["possible_pairs"]:,}** possible pairs.',
              f'- Unobserved-pair fraction: **{percent(sparse["unobserved_pair_fraction"])}**. Duplicate purchases do not increase distinct-pair density.']
    for fraction in (1, 10):
        concentration = report['popularity'][f'top_{fraction}_percent']
        lines.append(f'- Top {fraction}% ({concentration["article_count"]:,} articles, rounded up) account for **{percent(concentration["transaction_share"])}** of purchases.')
    lines += ['', '| Label week | Purchase records | Repeat records | Record repeat share | Distinct pairs | Repeated pairs | Pair repeat share |',
              '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for row in report['repeats']:
        lines.append(f'| W{row["week"]} | {row["transactions"]:,} | {row["repeat_transactions"]:,} | {percent(row["transaction_repeat_share"])} | {row["distinct_pairs"]:,} | {row["repeat_pairs"]:,} | {percent(row["distinct_pair_repeat_share"])} |')
    lines += ['', '## Weekly novelty and shift', '',
              '“New” means unseen since W1 in the available slice, not necessarily new to H&M.', '',
              f'| Week | Transactions | Distinct users | Distinct articles | New users (share) | New articles (share) | Top-{report["top_k"]} Jaccard with previous week |',
              '| --- | ---: | ---: | ---: | --- | --- | ---: |']
    for row in report['weekly']:
        novelty = row['novelty']
        new_users = f'{novelty["new_customers"]:,} ({percent(novelty["new_customer_share"])})' if novelty else 'No prior history'
        new_items = f'{novelty["new_articles"]:,} ({percent(novelty["new_article_share"])})' if novelty else 'No prior history'
        jaccard = row['previous_week_top_k_jaccard']
        lines.append(f'| W{row["week"]} | {row["transactions"]:,} | {row["customers"]:,} | {row["articles"]:,} | {new_users} | {new_items} | {jaccard:.3f} |' if jaccard is not None else
                     f'| W{row["week"]} | {row["transactions"]:,} | {row["customers"]:,} | {row["articles"]:,} | {new_users} | {new_items} | — |')
    lines += ['', '## Figures', '', '![Weekly volume and top-100 turnover](figures/r1/weekly-shift.png)', '',
              '![Article concentration and customer/article purchase frequencies](figures/r1/popularity.png)', '',
              '![Novelty and repeated purchases](figures/r1/novelty-repeats.png)', '',
              'Exact per-column dtypes/missingness, frequency quantiles, weekly top-five IDs, raw file sizes, individual benchmark trials and configuration are in `docs/log.md` and the ignored `outputs/r1/eda.json`.', '',
              'These are descriptive statistics, not model performance. No W12 outcomes or R2 evaluation tests were used.', '']
    path.write_text('\n'.join(lines))


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=ROOT / 'configs/data.toml')
    args = parser.parse_args()
    config = tomllib.loads(args.config.read_text())
    root = ROOT / config['output_dir']
    output = ROOT / config['eda']['output_dir']
    output.mkdir(parents=True, exist_ok=True)
    started = time.perf_counter()
    try:
        manifest = read_manifest(root)
        frame = load_development(root)
        print(f'Loaded development shape {frame.shape}', flush=True)
        overview = {'shape': list(frame.shape), 'first_date': str(frame['t_dat'].min()) if len(frame) else None,
                    'last_date': str(frame['t_dat'].max()) if len(frame) else None,
                    'dtypes': {name: str(dtype) for name, dtype in frame.dtypes.items()},
                    'missing': {name: int(count) for name, count in frame.isna().sum().items()},
                    'dataframe_bytes': int(frame.memory_usage(index=True, deep=True).sum()),
                    'raw_csv_file_bytes': {name: data['bytes'] for name, data in manifest['sources'].items()}}
        sparse = sparsity(frame)
        repeats = repeat_purchases(frame)
        concentration, article_counts, customer_counts = popularity(frame)
        weekly = weekly_analysis(frame, config['eda']['top_k'])
        print('Development aggregates computed', flush=True)
        benchmark = benchmark_loads(frame, [p for _, p in development_files(root)], output,
                                    config['eda']['benchmark_repeats'])
        figures = make_figures(weekly, article_counts, customer_counts, repeats, ROOT / config['eda']['figure_dir'], config['eda']['top_k'])
        peak_rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
        report = {'timestamp': datetime.now(ZoneInfo('Asia/Kolkata')).isoformat(timespec='seconds'),
                  'population': 'Full W1–W11; no W12 access', 'top_k': config['eda']['top_k'],
                  'overview': overview, 'metadata': manifest['metadata'], 'sampling': manifest['development'],
                  'preparation_max_batch_bytes': manifest['max_transaction_batch_arrow_bytes'],
                  'sparsity': sparse, 'repeats': repeats, 'popularity': concentration,
                  'weekly': weekly, 'benchmark': benchmark, 'figures': figures,
                  'elapsed_seconds': time.perf_counter() - started,
                  'process_peak_rss_bytes': int(peak_rss if sys.platform == 'darwin' else peak_rss * 1024)}
        (output / 'eda.json').write_text(json.dumps(report, indent=2, allow_nan=False))
        write_summary(report, ROOT / 'docs/R1-results.md')
        log_run(ROOT, 'R1 development EDA', config, report,
                'Descriptive R1 analysis complete; no models trained or R2 evaluation claimed.')
        print('EDA complete: docs/R1-results.md; outputs/r1/eda.json', flush=True)
    except Exception as exc:
        log_run(ROOT, 'R1 EDA failed', config, {'error_type': type(exc).__name__},
                'EDA execution failed; no successful result claimed.')
        raise


if __name__ == '__main__':
    main()
