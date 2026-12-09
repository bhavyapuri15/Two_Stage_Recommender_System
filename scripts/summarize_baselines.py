"""Publish measured R3 development tables from logged experiment JSON artifacts."""
import argparse
import json
import os
from pathlib import Path

import numpy as np

from recsys.baselines import MODELS
from recsys.runlog import log_run

ROOT = Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR', str(ROOT/'outputs/.matplotlib'))
os.environ.setdefault('XDG_CACHE_HOME', str(ROOT/'outputs/.cache'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

METRICS = ('map@12', 'precision@12', 'recall@12', 'ndcg@12', 'candidate_recall@100',
           'candidate_recall@200', 'coverage@12', 'long_tail_recall@12')


def mean_scores(folds, model):
    return {metric: float(np.mean([f['models'][model]['aggregate'][metric] for f in folds])) for metric in METRICS}


def f(value):
    return 'undefined' if value is None else f'{value:.6f}'


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--subset-run', type=Path, required=True)
    parser.add_argument('--full-run', type=Path)
    args = parser.parse_args()
    subset = json.loads(args.subset_run.read_text())
    if subset['command_mode'] != 'subset':
        raise ValueError('Expected subset tuning report')
    profiles = sorted({row['profile'] for row in subset['folds']})
    by_profile = {profile: [row for row in subset['folds'] if row['profile'] == profile] for profile in profiles}
    for rows in by_profile.values():
        if sorted(row['label_week'] for row in rows) != [9,10,11]:
            raise ValueError('Incomplete development profile')
    means = {profile: {model: mean_scores(rows, model) for model in MODELS} for profile, rows in by_profile.items()}
    selected = sorted(profiles, key=lambda p: (-means[p]['hybrid']['map@12'],p))[0]
    selection = {'selected_profile': selected, 'rule': 'Highest mean hybrid MAP@12 across W9-W11, lexical tie break',
                 'subset_run': str(args.subset_run), 'means': means}
    (ROOT/'outputs/r3/selection.json').write_text(json.dumps(selection, indent=2))
    runs = {'Subset': by_profile[selected]}
    if args.full_run:
        full = json.loads(args.full_run.read_text())
        if full['command_mode'] != 'full' or any(row['profile'] != selected for row in full['folds']):
            raise ValueError('Full report must use the selected bundle without retuning')
        if full['config'] != subset['config']:
            raise ValueError('Subset/full configurations differ')
        if not full['folds'] or any(row['label_week'] not in (9, 10, 11) for row in full['folds']):
            raise ValueError('Invalid full development folds')
        runs['Full'] = full['folds']
    lines = ['# R3 classical recommendation baselines', '',
        'All numbers below are measured development results. W12 outcomes were not accessed. R4 is not implemented.', '',
        f'Subset artifact: `{args.subset_run}`.', '']
    if args.full_run:
        lines += [f'Full artifact: `{args.full_run}`.', '']
        if full.get('full_run_stopped'):
            lines += [f'**Full-run limitation:** {full["full_run_stopped"]}.', '']
    lines += ['## Selection and search', '',
        f'Two predeclared parameter bundles were compared on W9-W11. Bundle **{selected}** was selected by highest unweighted mean hybrid MAP@12 (ties by name). This selects a coherent source/quota bundle; it does not independently optimise every single source. Full development runs use that selected bundle without further tuning.', '',
        '| Bundle | Model | Mean MAP@12 | Mean Candidate Recall@100 | Mean Candidate Recall@200 |',
        '| --- | --- | ---: | ---: | ---: |']
    for profile in profiles:
        for model in MODELS:
            m = means[profile][model]
            lines.append(f'| {profile} | {model} | {f(m["map@12"])} | {f(m["candidate_recall@100"])} | {f(m["candidate_recall@200"])} |')
    lines += ['', '### Selected configuration', '', '```json', json.dumps(subset['config']['profiles'][selected], indent=2), '```', '',
        'A favours shorter fashion trends and repeat priority. B broadens history/neighbours and moves collaborative sources earlier. This small bundled search does not isolate each parameter’s causal contribution or establish a global optimum. Development selection scores are optimistic estimates, not frozen final-test claims. The exploratory intervals are not adjusted for multiple model/metric comparisons.', '',
        'Hybrid quotas are source-order-specific and differ at K=12/100/200. Duplicates do not consume a new-item quota; global historical popularity fills remaining slots. Scores from unlike sources are not summed. K=100 pools are evaluated separately rather than assumed to be prefixes of K=200.', '']
    lines += ['## Visual comparison', '', '![Measured development comparison](figures/r3/benchmarks.png)', '']
    for mode, folds in runs.items():
        lines += [f'## {mode}: selected bundle {selected}', '',
            '| Week | Model | MAP@12 | P@12 | R@12 | NDCG@12 | CR@100 | CR@200 | Coverage@12 | Tail R@12 |',
            '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
        for row in folds:
            for model in MODELS:
                scores = row['models'][model]['aggregate']
                lines.append(f'| W{row["label_week"]} | {model} | ' + ' | '.join(f(scores[m]) for m in METRICS) + ' |')
        lines += ['', 'Equal-weight mean across the completed development folds:', '',
            '| Model | MAP@12 | P@12 | R@12 | NDCG@12 | CR@100 | CR@200 | Coverage@12 | Tail R@12 |',
            '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
        avg = {model: mean_scores(folds, model) for model in MODELS}
        for model in MODELS:
            lines.append(f'| {model} | ' + ' | '.join(f(avg[model][m]) for m in METRICS) + ' |')
        best_map = max(MODELS, key=lambda model: avg[model]['map@12'])
        best_recall = max(MODELS, key=lambda model: avg[model]['candidate_recall@200'])
        best_recall100 = max(MODELS, key=lambda model: avg[model]['candidate_recall@100'])
        lines += ['', f'Best mean MAP@12: **{best_map} ({f(avg[best_map]["map@12"])})**. Best mean CR@100: **{best_recall100} ({f(avg[best_recall100]["candidate_recall@100"])})**. Best mean CR@200: **{best_recall} ({f(avg[best_recall]["candidate_recall@200"])})**.', '',
            '### Cold-start versus returning customers', '',
            '| Week | Model | Segment | Users | MAP@12 | Recall@12 | NDCG@12 | CR@100 | CR@200 | Tail users |',
            '| --- | --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
        for row in folds:
            for model in MODELS:
                for name, segment in row['models'][model]['segments'].items():
                    lines.append(f'| W{row["label_week"]} | {model} | {name} | {segment["users"]} | ' +
                        ' | '.join(f(segment[m]) for m in ('map@12','recall@12','ndcg@12','candidate_recall@100','candidate_recall@200')) + f' | {segment["long_tail_users"]} |')
        lines += ['', '### Eligibility and retrieval ceilings', '',
            '| Week | Model | Eligibility R@12 ceiling | Candidate R@12 ceiling, C=100 | Candidate R@12 ceiling, C=200 | Tail users |',
            '| --- | --- | ---: | ---: | ---: | ---: |']
        for row in folds:
            for model in MODELS:
                metrics = row['models'][model]['aggregate']
                lines.append(f'| W{row["label_week"]} | {model} | {f(metrics["eligibility_recall_ceiling@12"])} | {f(metrics["candidate_recall_ceiling@12|100"])} | {f(metrics["candidate_recall_ceiling@12|200"])} | {metrics["long_tail_users"]} |')
        lines += ['', '### Paired hybrid-minus-source confidence intervals', '',
            f'Within-fold paired customer bootstrap: {subset["config"]["bootstrap_iterations"]} resamples, seed {subset["config"]["bootstrap_seed"]}, {subset["config"]["confidence"]:.0%} percentile intervals. Delta is hybrid minus baseline; relative delta is a fraction (0.10 means 10%) dividing by the baseline mean, undefined at zero. No repeated-user pooling across folds.', '',
            '| Week | Baseline | Metric | Absolute delta | 95% lower | 95% upper | Relative delta |',
            '| --- | --- | --- | ---: | ---: | ---: | ---: |']
        for row in folds:
            for model, values in row['paired_hybrid_minus_source'].items():
                for metric, ci in values.items():
                    lines.append(f'| W{row["label_week"]} | {model} | {metric} | {f(ci["absolute_improvement"])} | {f(ci["lower"])} | {f(ci["upper"])} | {f(ci["relative_improvement"])} |')
        lines += ['', '### Label-shuffle diagnostics', '',
            'Predictions fixed; label sets permuted among the same customer IDs using seed 42. No minimum decline is imposed. Constant global-popularity predictions should preserve macro scores under label permutation. Personalised methods may lose their user-specific signal.', '',
            '| Week | Model | Original MAP@12 | Shuffled MAP@12 | Change |', '| --- | --- | ---: | ---: | ---: |']
        for row in folds:
            for model, result in row['models'].items():
                lines.append(f'| W{row["label_week"]} | {model} | {f(result["aggregate"]["map@12"])} | {f(result["shuffle_map@12"])} | {f(result["shuffle_delta"])} |')
        lines += ['', '### Runtime and sparse storage', '',
            '| Week | Suite fit s | Whole fold s, incl bootstrap | Process peak RSS GiB | Cosine graph MiB | Cooccurrence graph MiB | Largest sparse product block nnz |',
            '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
        for row in folds:
            g = row['graphs']
            lines.append(f'| W{row["label_week"]} | {row["fit_seconds"]:.2f} | {row["elapsed_seconds"]:.2f} | {row["process_peak_rss_bytes"]/2**30:.3f} | {g["cosine"]["payload_bytes"]/2**20:.2f} | {g["cooccurrence"]["payload_bytes"]/2**20:.2f} | {max(x["max_product_block_nnz"] for x in g.values())} |')
        lines += ['', 'Recommendation generation and evaluation timings by model (means over completed folds):', '',
            '| Model | Recommend s | Evaluate/shuffle s |', '| --- | ---: | ---: |']
        for model in MODELS:
            lines.append(f'| {model} | {np.mean([r["models"][model]["recommend_seconds"] for r in folds]):.2f} | {np.mean([r["models"][model]["evaluate_seconds"] for r in folds]):.2f} |')
        if all('oracle_candidate_union_recall' in row for row in folds):
            union = {key: float(np.mean([row['oracle_candidate_union_recall'][key] for row in folds])) for key in folds[0]['oracle_candidate_union_recall']}
            lines += ['', '### Source complementarity', '',
                'These are oracle recalls of unions of each source’s top-200 candidates. A two-source union can have up to 400 items and the five-source union up to 1,000; these are diagnostics, **not** Recall@200 at an equal candidate budget.', '',
                '| Candidate union | Mean oracle recall |', '| --- | ---: |']
            for name, score in union.items():
                lines.append(f'| {name} | {f(score)} |')
            best_pair = max((key for key in union if '+' in key), key=lambda key: union[key])
            lines += ['', f'The strongest measured pair union is **{best_pair} ({f(union[best_pair])})**, versus strongest single-source CR@200 **{f(avg[best_recall]["candidate_recall@200"])}**. This shows relevant candidate complementarity, without proving the fixed-budget hybrid ranks or allocates it optimally.', '']
    all_configs = [(p, model, means[p][model]) for p in profiles for model in MODELS]
    best_map = max(all_configs, key=lambda entry: entry[2]['map@12'])
    best_recall = max(all_configs, key=lambda entry: entry[2]['candidate_recall@200'])
    lines += ['## Interpretation and limitations', '',
        f'Across the subset search, best MAP@12 is **{best_map[1]}, bundle {best_map[0]}: {f(best_map[2]["map@12"])}**. Best Candidate Recall@200 is **{best_recall[1]}, bundle {best_recall[0]}: {f(best_recall[2]["candidate_recall@200"])}**.', '',
        'The hybrid is not assumed to win. Its MAP, candidate recall and paired intervals above show exactly where it improves or loses. Quota ordering trades precision at early ranks against candidate breadth; raw cosine/cooccurrence scores are not a learned ranker. Repeat purchase is useful for top-12 despite limited aggregate repeat prevalence, while global popularity can retrieve broader demand.', '',
        'Cold-start results rely on popularity sources and historical fallback; no metadata-based cold-start model exists. Sparsity, time-varying demand and ineligible/new label articles remain difficult. Labels retain ineligible articles, so scores are not artificially improved by filtering truth. Tail excludes users with no relevant historical-tail articles; segment sizes are explicit.', '',
        'Runtime is machine/run-specific. Process RSS is the process high-water mark, not an incremental per-model allocation; graph MiB includes CSR payload only, not all Python state. Full W9 gates later full folds on 1,800 seconds / 8 GiB. Small blocks bound the possible product dimensions but are not a hard OS allocator limit. LRU source-list caches are bounded to 128 users per fitted cutoff/config suite; no cross-fold disk reuse.', '',
        'R4 should compare against both best MAP and best Candidate Recall@100/200 on the same population/catalogue, not only against this hybrid. The subset and full catalogue tasks differ; report them separately. Future neural models may need approximate search later, but R4 is not implemented here.', '',
        '### Reproduction', '', '```bash',
        'source .venv/bin/activate', 'python -m pytest -q',
        'python scripts/run_baselines.py --config configs/baselines.toml --mode subset',
        f'python scripts/run_baselines.py --config configs/baselines.toml --mode full --profile {selected}',
        f'python scripts/summarize_baselines.py --subset-run {args.subset_run}' + (f' --full-run {args.full_run}' if args.full_run else ''), '```', '',
        'Each experiment writes a new ignored timestamped directory. Replace the two report paths with the newly printed paths when reproducing. Per-user score Parquet, graph stats, exact config, code/history hashes and per-fold CIs stay in ignored outputs; compact aggregate results and logs are committed. No W12 outcomes or final.yaml are used.', '']
    (ROOT/'docs/results.md').write_text('\n'.join(lines))
    directory = ROOT/'docs/figures/r3'
    directory.mkdir(parents=True, exist_ok=True)
    fig, axes = plt.subplots(len(runs), 2, figsize=(12, 4*len(runs)), squeeze=False, layout='constrained')
    for row, (mode, folds) in enumerate(runs.items()):
        avg = {model: mean_scores(folds, model) for model in MODELS}
        for col, metric in enumerate(('map@12','candidate_recall@200')):
            values = [avg[model][metric] for model in MODELS]
            axes[row,col].barh(MODELS, values, color=['#277da1']*5+['#f3722c'])
            axes[row,col].set(title=f'{mode}: mean {metric} (bundle {selected})', xlabel='Equal-weight development-fold mean')
            for i, value in enumerate(values):
                axes[row,col].text(value, i, f' {value:.4f}', va='center', fontsize=9)
            axes[row,col].set_xlim(0,max(values)*1.2)
    fig.savefig(directory/'benchmarks.png', dpi=150, bbox_inches='tight')
    plt.close(fig)
    log_run(ROOT, 'R3 results summary and selection', subset['config'],
            {'selected_profile': selected, 'subset_means': means,
             'reports': {mode: len(rows) for mode, rows in runs.items()}},
            'Development comparisons reported honestly; W12 remains sealed; no R4 implemented.')
    print('Selected', selected, '; wrote docs/results.md and docs/figures/r3/benchmarks.png')


if __name__ == '__main__':
    main()
