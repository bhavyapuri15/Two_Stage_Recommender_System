"""Publish R7 measured development/final report, with no raw customer identifiers."""
import argparse
import json
import os
from pathlib import Path
import tomllib

import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from recsys.experiments import compare, feature_removals
from recsys.runlog import log_run


def fmt(v):return 'undefined' if v is None else f'{v:.6f}'


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--final',type=Path);args=parser.parse_args()
    report=json.loads(args.run.read_text());cfg=report['config'];folds=report['folds']
    if [r['label_week'] for r in folds]!=[9,10,11]:raise ValueError('Require complete development folds')
    models=list(folds[0]['models']);means={m:float(np.mean([r['models'][m]['aggregate']['map@12'] for r in folds])) for m in models}
    all_means={**means,**{m:float(np.mean([r['ablations'][m]['aggregate']['map@12'] for r in folds])) for m in folds[0]['ablations']}}
    selected=max(all_means,key=all_means.get)
    full=json.loads((ROOT/cfg['full_classical_report']).read_text())
    full_rows=[r for r in full['folds'] if r['profile']=='A' and not r['subset']]
    if [r['label_week'] for r in full_rows]!=[9,10,11]:raise ValueError('Missing full classical corroboration')
    full_paired={}
    for r in full_rows:
        folder=(ROOT/cfg['full_classical_report']).parent/f'full-A-W{r["label_week"]}'
        a=pd.read_parquet(folder/'hybrid-scores.parquet');b=pd.read_parquet(folder/'repeat-scores.parquet')
        full_paired[str(r['label_week'])]=compare(a,b,cfg,('ap@12',))
    lines=['# H&M recommendation experiments and final evaluation','',
        '## Problem and experimental contract','',
        'Predict 12 articles per customer for the next week. Retrieval constructs an eligible pool; ranking orders it. All histories use only the final 12-week slice. W9/W10/W11 are development label weeks; W12 is a sealed final test until the committed freeze and one-time workflow. Ground truth retains all distinct purchased articles, including historically unseen items. The development subset is the fixed approximately 10% customer hash sample. Full and subset catalogues are different tasks.','',
        '```mermaid','flowchart LR','  H[Strictly historical transactions] --> C[Eligible retrieval candidates]','  C --> R[Identity, heuristic or learned ranking]','  R --> P[12 unique article IDs]','  G[Separate label-week truth] --> E[R2 evaluation]','  P --> E','```','',
        f'Audited development artifacts: `{args.run}`. Actual R7 code/source hashes and prior artifact references are retained there. All 13 systems were reconstructed; historical hashes, users and key metrics matched the prior R3/R5/R6 runs. R4 exact matrix/FAISS tests and original neural learnability tests remain in the regression suite. No remote GPU result is claimed.','',
        '## Comparable development systems','',
        'Same subset users, historical eligibility and 200-candidate budget within each fold. CR100 below means the first 100 of that 200-list. R3/R5 hybrids retain their original K-specific top12 quotas, so their final 12 need not be a prefix or subset of their 200 pool. Their candidate-pool oracle describes that pool and is not an upper bound for a different K-specific final list. Ranking-only comparisons (R6) share exactly recent200 and never leave it. Different retrieval systems legitimately change the pool.','',
        '| System | MAP12 | R12 | P12 | NDCG12 | CR100 | CR200 | Coverage12 | Head R12 | Tail R12 | Pool oracle AP12 | Pool oracle R12 |',
        '| --- | '+ ' | '.join(['---:']*11)+' |']
    metrics=('map@12','recall@12','precision@12','ndcg@12','candidate_recall@100','candidate_recall@200','coverage@12',
             'head_recall@12','long_tail_recall@12','oracle_ap@12','oracle_recall@12')
    for m in models:
        vals=[float(np.mean([r['models'][m]['aggregate'][k] for r in folds])) for k in metrics]
        lines.append('| '+m+' | '+' | '.join(fmt(v) for v in vals)+' |')
    lines+=['','Equal-weight means across folds. Full-truth macro MAP is the primary selection criterion; the oracle reorders retrieved relevant articles diagnostically and is never a prediction input. AP oracle=min(12,retrieved relevant)/min(12,all relevant); recall oracle=min(12,retrieved relevant)/all relevant.','',
        '| System | W9 MAP12 | W10 MAP12 | W11 MAP12 | Mean MAP12 |','| --- | ---: | ---: | ---: | ---: |']
    for m in models:lines.append('| '+m+' | '+' | '.join(fmt(r['models'][m]['aggregate']['map@12']) for r in folds)+f' | {means[m]:.6f} |')
    lines+=['','## Controlled comparisons and uncertainty','',
        'Paired bootstrap uses aligned customer scores, 2000 draws, seed 42 and 95% percentile intervals separately within each fold. Do not pool repeated customer-week observations as independent samples. Intervals condition on selected trained models and do not cover seed variation, temporal shift or development model selection/multiple testing. Relative delta divides by the baseline mean and is undefined at zero.','',
        '| Week | Comparison | Metric | Absolute delta | Relative delta | 95% interval |','| --- | --- | --- | ---: | ---: | --- |']
    for r in folds:
        for name,comparison in r['comparisons'].items():
            selected_metrics=('ap@12','candidate_recall@200') if 'logq' in name else ('ap@12',)
            for metric in selected_metrics:
                c=comparison[metric]
                lines.append(f'| W{r["label_week"]} | {name} | {metric} | {c["absolute_improvement"]:+.6f} | {fmt(c["relative_improvement"])} | [{c["lower"]:+.6f}, {c["upper"]:+.6f}] |')
    lines+=['','R5 correction comparison holds architecture, initialization, pair order, optimizer, temperature, seed, maximum 10 epochs and best-CR200 selection policy constant. Selected epochs differ: uncorrected10/10/10, corrected2/1/2. This estimates correction plus its response under that common selection policy, not a fixed-epoch-only contrast. LogQ improves measured neural retrieval, but neural/combined systems remain below the strongest classical end-to-end MAP.','',
        '## Retrained feature ablations','',
        'Both binary and LambdaRank are retrained for every removal on W9-W11, holding the R6 recent200 rows, feature values, capacity, seed and early-stopping rule constant. Each uses the same own-cutoff W7/W8, W8/W9 or W9/W10 training tables. Binary retains no-positive groups; LambdaRank excludes groups without relevance contrast. This objective-appropriate comparison does not isolate loss alone. The four semantic removal views overlap; correlated surviving features can proxy removed information.','',
        '| Removal view | Exact removed columns |','| --- | --- |']
    for name,columns in feature_removals().items():lines.append('| '+name+' | '+', '.join(f'`{c}`' for c in columns)+' |')
    lines+=['','| Ablation | W9 MAP | W10 MAP | W11 MAP | Mean MAP |','| --- | ---: | ---: | ---: | ---: |']
    for name in folds[0]['ablations']:
        lines.append('| '+name+' | '+' | '.join(fmt(r['ablations'][name]['aggregate']['map@12']) for r in folds)+f' | {all_means[name]:.6f} |')
    lines+=['','| Week | Removed model | AP delta versus full model | 95% interval |','| --- | --- | ---: | --- |']
    for r in folds:
        for name,a in r['ablations'].items():
            c=a['paired_minus_full']['ap@12'];lines.append(f'| W{r["label_week"]} | {name} | {c["absolute_improvement"]:+.6f} | [{c["lower"]:+.6f}, {c["upper"]:+.6f}] |')
    lines+=['','Inspect per-fold removals rather than attributing causality to gain/split importance. A high-gain feature can fail out of time. No removed feature is zeroed at inference as a substitute for retraining. Static metadata/category/colour preferences remain unavailable; price compatibility is the implemented compatibility proxy.','',
        '## Error and segment analysis','',
        'Activity bins use historical transaction counts only: cold=0, low=1-5, medium=6-20, high>20. Existing means all non-cold users. Repeat-majority means at least half of actual distinct label-week articles appeared in that customer\'s permitted history; this purchase-mix segment is evaluation-only. Head=ceil(10% of eligible catalogue), historical count descending with article-ID ties. Tail recall excludes users with no eligible tail truth; ineligible targets stay in overall denominators.','',
        '| Week | Repeat-system segment | Users | MAP12 | MAP 95% interval | R12 | CR200 | Oracle AP12 |','| --- | --- | ---: | ---: | --- | ---: | ---: | ---: |']
    for r in folds:
        for name,s in r['models']['repeat']['segments'].items():
            c=s['ap_ci95'];interval=f'[{c["lower"]:.6f}, {c["upper"]:.6f}]' if c else 'undefined'
            lines.append(f'| W{r["label_week"]} | {name} | {s["users"]:,} | {fmt(s["ap@12"])} | {interval} | {fmt(s["recall@12"])} | {fmt(s["candidate_recall@200"])} | {fmt(s["oracle_ap@12"])} |')
    lines+=['','All system segment means are logged automatically; interval-bearing segments are additionally calculated for repeat, hybrid and binary.','',
        '| Week | System | Distinct targets | Ineligible | Eligible absent from200 | Retrieved outside12 | Top12 hits | Top12 items outside200 |','| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |']
    for r in folds:
        for m in ('repeat','hybrid','neural_logq','combined_logq','binary','lambdarank'):
            s=r['models'][m];d=s['target_partition'];lines.append(f'| W{r["label_week"]} | {m} | {s["targets"]:,} | {d["ineligible"]:,} | {d["not_retrieved"]:,} | {d["ranked_below 12"]:,} | {d["top12_hit"]:,} | {s["top12_pool_violations"]:,} |')
    lines+=['','Counts partition distinct customer-article truth pairs, not macro recall. K-specific hybrid top12 hits outside200 are credited as hits and excluded from absent-pool misses; the last column counts all output items outside200 and explains this exception. Repeat and all R6 controlled rankings are closed-pool.','',
        '| Week | Anonymous repeat case | History activity | Targets | Repeat share | Ineligible / absent200 / below 12 / hits | Interpretation |',
        '| --- | --- | --- | ---: | ---: | --- | --- |']
    reasons={'ineligible':'No recorded pre-cutoff sale: historical eligibility prevents recommendation.',
        'not_retrieved':'Eligible purchases outside the pool: repeat-first/fallback retrieval limits discovery.',
        'ranked_below 12':'Relevant candidates available but ordered below 12: recency/count ordering is imperfect.',
        'top12_hit':'History supports some correct repeats; remaining misses still require separate diagnosis.'}
    for r in folds:
        for c in r['models']['repeat']['representative_cases']:
            counts=' / '.join(str(c[k]) for k in ('ineligible','not_retrieved','ranked_below 12','top12_hit'))
            lines.append(f'| W{r["label_week"]} | {c["case"]} ({c["selected_for"]}) | {c["activity"]} | {c["target_articles"]} | {c["repeat_target_share"]:.2f} | {counts} | {reasons[c["selected_for"]]} |')
    lines+=['','Cases are deterministic examples selected for a failure count, not a representative random sample. No raw customer identifiers or reversible hashes are published. Likely explanations are descriptive, not identified causes.','',
        '## Costs and final development selection','',
        '| Week | R7 reconstruction +8 retrains seconds | Whole-process peak GiB | Shared classical fit seconds |','| --- | ---: | ---: | ---: |']
    for r in folds:lines.append(f'| W{r["label_week"]} | {r["elapsed_seconds"]:.2f} | {r["process_peak_rss_bytes"]/2**30:.3f} | {r["classical_fit_seconds"]:.2f} |')
    lines+=['','Per-system original training, recomputed retrieval/scoring and cached feature times are logged in each model runtime record. These are local CPU timings; shared fits and historical runs must not be summed as independent costs. Exact search is used; no approximate-index recall loss or GPU timing is claimed.','',
        f'Highest mean MAP across all audited systems and retrained removals: **{selected}={all_means[selected]:.6f}**. Choose by development only, considering simplicity and stability. The selected classical repeat order uses last-purchase recency, count and original article-ID ties, with historical total-popularity completion. No learned embedding or ranker is needed in the final selected system; the two-stage learned implementation remains a measured alternative, not a required deployment cost.','',
        '| Full-history corroboration | Repeat MAP12 | Hybrid MAP12 | Repeat-minus-hybrid delta | 95% interval |','| --- | ---: | ---: | ---: | --- |']
    for r in full_rows:
        c=full_paired[str(r['label_week'])]['ap@12'];lines.append(f'| W{r["label_week"]} | {r["models"]["repeat"]["aggregate"]["map@12"]:.6f} | {r["models"]["hybrid"]["aggregate"]["map@12"]:.6f} | {c["absolute_improvement"]:+.6f} | [{c["lower"]:+.6f}, {c["upper"]:+.6f}] |')
    lines+=['','Full-history reference is a separate task from subset comparisons. The repeat/hybrid gap may be uncertain; simpler repeat is selected without claiming statistical dominance in every full fold. Its catalogue tail and novel-item weaknesses remain explicit.','',
        '## Freeze and final evaluation','',
        'The final configuration is a JSON document valid as YAML1.2 in configs/final.yaml. It records the development choice,200/12 budgets, ordering/fallback, inactive neural/ranker schedules, empty learned feature schema, population, seeds, metric definitions and commands. Configuration and evaluator code must be committed and the tree clean. verify binds passing dependency/regression checks to that exact commit/hash; prepare uses only W1-W11 and registry IDs.','',
        'All original R1 customer registry IDs are prediction queries before W12 is opened. Metadata attributes are unused. A lossless prefix-plus-common-fallback artifact defines 200 unique eligible predictions per query, including cold users, without duplicating millions of fallback lists. W12 labels only identify evaluation purchasers and truth after predictions are saved. Original R2 developer access guards remain sealed. The separate final evaluator claims an exclusive durable ledger before any heldout file read; completed or failed-after-access runs cannot be repeated or reset. No baseline comparison is admitted in the final run.','']
    if args.final:
        final=json.loads(args.final.read_text());a=final['metrics']['aggregate']
        lines+=['**Completed one-time full-history W12 evaluation.** This is separate from all development tables.','',
            f'Frozen code `{final["commit"]}`, configuration SHA256 `{final["config_sha256"]}`, prediction manifest SHA256 `{final["prediction_manifest_sha256"]}`. Evaluation timestamp `{final["timestamp"]}`, users {final["evaluation_users"]:,}. No post-holdout model or feature selection.','',
            '| W12 metric | Value | Customer-bootstrap95% interval |','| --- | ---: | --- |']
        for metric,key in [('map@12','ap@12'),('recall@12','recall@12'),('precision@12','precision@12'),('ndcg@12','ndcg@12'),
                           ('candidate_recall@100','candidate_recall@100'),('candidate_recall@200','candidate_recall@200'),
                           ('head_recall@12','head_recall@12'),('long_tail_recall@12','long_tail_recall@12')]:
            c=final['confidence_intervals'][key];ci=f'[{c["lower"]:.6f}, {c["upper"]:.6f}]' if c else 'undefined'
            lines.append(f'| {metric} | {fmt(a[metric])} | {ci} |')
        for metric in ('coverage@12','oracle_ap@12','oracle_recall@12'):
            lines.append(f'| {metric} | {fmt(a[metric])} | Descriptive; no interval claimed |')
        lines+=['',f'W12 distinct-target error partition: `{final["metrics"]["target_partition"]}`. Final segment summaries and their within-week AP intervals are retained in the actual final result/log. Confidence intervals resample users with the frozen model; they do not cover training variation or future business performance.','']
    else:lines+=['W12 has not been evaluated by this report. Development selection and readiness must be committed before the final workflow.','']
    lines+=['## Reproduction and limitations','', '```bash','source .venv/bin/activate','python scripts/run_experiments.py --config configs/experiments.toml',
        f'python scripts/report_experiments.py --run {args.run}',
        '# After committing final.yaml and evaluator changes; clean working tree:',
        'python scripts/final_evaluation.py verify','python scripts/final_evaluation.py prepare',
        'python scripts/final_evaluation.py evaluate  # once only','python scripts/final_evaluation.py status',
        '# After completion, rebuild report from saved results without reading W12:',
        f'python scripts/report_experiments.py --run {args.run} --final outputs/final-W12/results.json','```','',
        'Preparation is intentionally non-overwriting. The once-only ledger is never deleted for reproduction. Historical predictions may be regenerated in a separate experiment without reopening the sealed final labels; the completed W12 score is read from its saved report. Dataset/model/prediction artifacts and raw IDs remain ignored.','',
        'Limits: only12 weeks, static metadata availability unverified, sparse positives, purchase frequency/recency bias, unknown and novel-article restrictions, candidate recall ceilings, finite development selection, one seed and CPU-oriented scale. Repeat-first has no semantic generalization to entirely new items. Offline non-purchases are not proven dislike. Serving, latency SLAs, online experiments and deployment remain R8 work.','',
        '![Development MAP comparison](figures/r7/comparison.png)','', '![Retrained feature removals](figures/r7/ablations.png)','',
        '![Repeat target failure partition](figures/r7/failures.png)','']
    (ROOT/'docs/R7-report.md').write_text('\n'.join(lines))
    figures=ROOT/'docs/figures/r7';figures.mkdir(parents=True,exist_ok=True)
    fig,ax=plt.subplots(figsize=(9,5),layout='constrained');order=sorted(means,key=means.get)
    ax.barh(order,[means[m] for m in order],color=['#287f8e' if m=='repeat' else '#7b98ab' for m in order]);ax.set(xlabel='Mean W9-W11 MAP@12',title='Audited subset development systems')
    fig.savefig(figures/'comparison.png',dpi=160);plt.close(fig)
    fig,axes=plt.subplots(1,2,figsize=(11,4),layout='constrained')
    for ax,method in zip(axes,('binary','lambdarank')):
        names=['full',*feature_removals()];values=[means[method],*[all_means[f'{method}_without_{g}'] for g in feature_removals()]]
        ax.barh(names,values);ax.set(title=method,xlabel='Mean development MAP@12')
    fig.savefig(figures/'ablations.png',dpi=160);plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,3.5),layout='constrained');bottom=np.zeros(3)
    for key in ('ineligible','not_retrieved','ranked_below 12','top12_hit'):
        vals=np.array([r['models']['repeat']['target_partition'][key]/r['models']['repeat']['targets'] for r in folds])
        ax.bar(['W9','W10','W11'],vals,bottom=bottom,label=key);bottom+=vals
    ax.set(ylabel='Share of distinct target pairs',title='Repeat system: exhaustive failure partition');ax.legend(bbox_to_anchor=(1.01,1))
    fig.savefig(figures/'failures.png',dpi=160);plt.close(fig)
    derived={'selected_method':selected,'mean_map':all_means,'full_repeat_minus_hybrid':full_paired,'final_included':bool(args.final)}
    (args.run.parent/'selection.json').write_text(json.dumps(derived,indent=2,allow_nan=False))
    log_run(ROOT,'R7 consolidated public report',cfg,derived,'Development-only selection; separate saved final evaluation if included; no raw IDs in public report.')
    print('Selected',selected,all_means[selected]);print('Wrote docs/R7-report.md')

if __name__=='__main__':main()
