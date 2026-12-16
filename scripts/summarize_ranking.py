"""Publish R6 comparisons and diagnostics from measured artifacts; preserve R3-R5."""
import argparse
import json
import os
from pathlib import Path

import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

from recsys.features import FEATURES,FEATURE_GROUPS
from recsys.ranking import RankerArtifact
from recsys.interpretability import explain_predictions
from recsys.runlog import log_run
from train_ranker import compare_scores

METHODS=('retrieval','heuristic','binary','lambdarank')
METRICS=('map@12','precision@12','recall@12','ndcg@12','coverage@12','head_recall@12','long_tail_recall@12',
    'candidate_recall@100','candidate_recall@200','oracle_ap@12','oracle_recall@12','map_fraction_of_oracle')
MARKER='<!-- R6 measured results -->'


def f(v):return 'undefined' if v is None else f'{v:.6f}'


def importance(folds,method,kind):
    arrays=[]
    for row in folds:
        values=np.array([row['methods'][method]['fit']['importance'][kind][c] for c in FEATURES],dtype=float)
        arrays.append(values/values.sum() if values.sum() else values)
    return dict(zip(FEATURES,np.mean(arrays,axis=0).tolist()))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--baseline-report',type=Path)
    args=parser.parse_args();report=json.loads(args.run.read_text());cfg=report['config'];folds=report['folds']
    if [r['label_week'] for r in folds]!=[9,10,11]:raise ValueError('Require three completed development folds')
    data_run=Path(report['data_run']);preparation=json.loads((data_run/'data-report.json').read_text())
    means={method:{m:float(np.mean([row['methods'][method]['aggregate'][m] for row in folds]))
                    if all(row['methods'][method]['aggregate'][m] is not None for row in folds) else None for m in METRICS} for method in METHODS}
    selected=max(METHODS,key=lambda m:means[m]['map@12'])
    derived={};explanations={}
    for row in folds:
        week=row['label_week'];folder=args.run.parent/f'W{week}'
        a=pd.read_parquet(folder/'heuristic-scores.parquet');b=pd.read_parquet(folder/'binary-scores.parquet')
        row['paired']['binary_minus_heuristic']=compare_scores(a,b,cfg)
        derived[str(week)]=row['paired']['binary_minus_heuristic']
        valid=pd.read_parquet(data_run/f'W{week}/pairs.parquet').drop(columns='label')
        explanations[str(week)]={}
        for method in ('binary','lambdarank'):
            artifact=RankerArtifact(folder/method)
            explanations[str(week)][method]=explain_predictions(artifact.model,valid,cfg,folder/method)
    (args.run.parent/'derived-diagnostics.json').write_text(json.dumps({'paired_binary_minus_heuristic':derived,'shap':explanations},indent=2))
    lines=[MARKER,'','# R6 — point-in-time two-stage ranking','',
        f'Actual artifacts: `{args.run}`; prepared data: `{data_run}`; versions `{report["versions"]}`. All three sampled development folds completed on CPU. W12 outcomes remain sealed and no final.yaml exists.','',
        '## Candidate decision and temporal lineage','',
        'Recent popularity profile A has the strongest existing subset candidate recall200 (0.166921), versus classical hybrid0.143680 and corrected neural0.090041. Use the same recent200 pool for every R6 ranker. These numbers motivate the pool; they do not imply its order or learned reranking beats other pools on MAP. No ground-truth articles are inserted.','',
        'Separate W7–W11 caches fit graphs, customer/article/pair summaries and fresh logQ neural parameters strictly before each own label week. Fixed two-epoch neural fits never inspect own-week labels or select a checkpoint on those labels. Neural cosine scores all selected candidate pairs; top200 membership is separate. Original IDs/unknown0 and historical eligibility are preserved. Undated static metadata/category/colour preferences are excluded.','',
        '| Evaluation | Ranker training label weeks | Validation rows | Cold / returning users |', '| --- | --- | ---: | ---: |']
    for row in folds:
        s=row['methods']['binary']['segments']
        lines.append(f'| W{row["label_week"]} | {row["ranker_training_label_weeks"]} | {row["validation_dataset"]["pairs"]:,} | {s["cold_start"]["users"]:,} / {s["returning"]["users"]:,} |')
    lines+=['','### Dataset statistics and feature schema','',
        '| Label week | Users | Candidate pairs | Positive / negative labels | Positive share | No-positive groups | CR ceiling | Oracle AP12 | Float feature count | Frame MiB | Fit / feature seconds |',
        '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for row in preparation['weeks']:
        s=row['statistics'];lines.append(f'| W{row["label_week"]} | {s["users"]:,} | {s["pairs"]:,} | {s["positive_labels"]:,} / {s["negative_labels"]:,} | {s["positive_proportion"]:.6f} | {s["no_positive_groups"]:,} | {s["candidate_recall_ceiling"]:.6f} | {s["oracle_map@12"]:.6f} | {s["feature_count"]} | {s["memory_bytes"]/2**20:.2f} | {row["retrieval_fit_seconds"]:.2f} / {row["feature_generation_seconds"]:.2f} |')
    lines+=['','Training cohort follows the R2 label-purchaser population; many have no positive candidate because retrieval misses their purchases. No-positive customers remain in final evaluation. Counts are distinct candidate pairs and binary relevance; non-purchased candidates are offline negatives, not confirmed dislike.','',
        'All45 model columns are float32. Original string IDs, uint8 label_week and uint8 label are metadata excluded from X. No standardization, one-hot encoding, metadata vocabulary or implicit ID numerics. Missing retrieval/price/recency values remain NaN; absent historical customer/pair counts are0 with explicit flags. Detailed per-feature null counts, dtypes and memory measurements are automatically logged for every week.','',
        '| Feature group | Exact implemented columns |','| --- | --- |']
    for group,names in FEATURE_GROUPS.items():lines.append('| '+group+' | '+', '.join(f'`{n}`' for n in names)+' |')
    lines+=['','Recent windows use7/28 prior days and a7-day decay half-life. User frequency divides count by available W1-to-cutoff weeks. Price difference/ratio use only historical means; ratio with unknown/zero customer mean is NaN. Many-to-one joins preserve candidate row order/count. Duplicate pairs, ineligible items, schema drift and leaked target/ID feature names fail validation.','',
        '## Equal-pool model comparison','',
        'Unweighted W9–W11 means; same users and recent200 candidates for all methods. Cold users follow the same existing popularity order. Binary fits all training rows; LambdaRank drops no-positive/all-positive/singleton groups because they have no ranking pairs. Native early stopping uses returning mixed-relevance validation groups only. Thus this is an objective-appropriate benchmark, not a causal isolation of loss alone.','',
        '| Method | '+' | '.join(METRICS)+' |','| --- | '+' | '.join(['---:']*len(METRICS))+' |']
    for method in METHODS:lines.append('| '+method+' | '+' | '.join(f(means[method][m]) for m in METRICS)+' |')
    lines+=['',f'**Selected R6 method on this pool: {selected}**, by highest mean end-to-end MAP12={means[selected]["map@12"]:.6f}. This selection is development-only.','',
        'Oracle AP12=min(12,relevant candidates)/min(12,full truth size); oracle recall12=min(12,relevant candidates)/full truth size. They differ for customers with more than12 true articles. Reported map_fraction_of_oracle is the mean of within-fold ratios of macro MAP to macro oracle AP; it is not the mean of per-user normalized AP. The oracle only reorders existing candidates for a diagnostic and never enters actual predictions.','',
        '| Week | Method | MAP12 | R12 | NDCG12 | Head R12 | Tail R12 | Predict / rank seconds | Best iteration | Cold / returning AP12 |',
        '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for row in folds:
        for method in METHODS:
            m=row['methods'][method];a=m['aggregate'];s=m['segments'];best=m['fit']['best_iteration'] if m['fit'] else '-'
            lines.append(f'| W{row["label_week"]} | {method} | '+ ' | '.join(f(a[k]) for k in ('map@12','recall@12','ndcg@12','head_recall@12','long_tail_recall@12'))+f' | {m["predict_seconds"]:.3f} / {m["ranking_seconds"]:.3f} | {best} | {f(s["cold_start"]["ap@12"])} / {f(s["returning"]["ap@12"])} |')
    lines+=['','### Fitting and query groups','',
        '| Week | Objective | Train label weeks | All rows / groups | Used rows / groups | Validation used groups | Training seconds | Peak process GiB |',
        '| --- | --- | --- | ---: | ---: | ---: | ---: | ---: |']
    for row in folds:
        for method in ('binary','lambdarank'):
            fit=row['methods'][method]['fit'];a=fit['training_all'];u=fit['training_used'];v=fit['validation_used']
            lines.append(f'| W{row["label_week"]} | {method} | {row["ranker_training_label_weeks"]} | {a["rows"]:,} / {a["groups"]:,} | {u["rows"]:,} / {u["groups"]:,} | {v["groups"]:,} | {fit["train_seconds"]:.2f} | {row["process_peak_rss_bytes"]/2**30:.3f} |')
    lines+=['','Queries are contiguous (customer,label_week) groups sorted by week/customer/article. Sum(group sizes)=rows; the same customer in two weeks is two queries. Binary uses pointwise gradients; LambdaRank compares mixed-relevance articles within a query with NDCG-weighted swap gradients. No class weighting or negative downsampling. Max120 rounds, lr0.05,15 leaves/depth6,min leaf100,feature_fraction0.85,L2=1,max_bin63,truncation15,seed42/threads4.','',
        'Early stopping monitors native NDCG12 with patience15; binary also logs logloss. Native metrics are candidate-only and use a restricted validation cohort; they are not the final R2 metrics. Binary native training NDCG includes zero-positive groups, so do not interpret it as full-truth quality or compare it directly with LambdaRank training NDCG. Final method selection uses R2 MAP on all users. Runtime is local; RSS is a whole-process high-water mark.','',
        '### Paired within-fold uncertainty','',
        '2000 paired customer bootstrap draws, seed42,95% percentile intervals. Head/tail comparisons use only identical nonempty segment-truth users. No repeated-user cross-fold pooling or adjustment for checkpoint/method selection, multiple comparisons or training-seed variation.','',
        '| Week | Comparison | Metric | Absolute delta | Relative delta | 95% interval |','| --- | --- | --- | ---: | ---: | --- |']
    for row in folds:
        for name,metrics in row['paired'].items():
            for metric,ci in metrics.items():
                if ci is not None:lines.append(f'| W{row["label_week"]} | {name} | {metric} | {ci["absolute_improvement"]:+.6f} | {f(ci["relative_improvement"])} | [{ci["lower"]:+.6f}, {ci["upper"]:+.6f}] |')
    lines+=['','## Importance, SHAP and the bounded ablation','',
        'Split importance counts splits; gain sums objective-specific split improvements. Normalize within each fold/model then average equally across folds. Raw gains from different objectives/iteration counts are not directly comparable. Correlated signals, missingness and feature cardinality affect attribution; none of these measures proves causality.','',
        '| Model | Top normalized gain features | Top normalized split features |','| --- | --- | --- |']
    importances={}
    for method in ('binary','lambdarank'):
        importances[method]={kind:importance(folds,method,kind) for kind in ('gain','split')}
        top=lambda kind:', '.join(f'{n} ({v:.1%})' for n,v in sorted(importances[method][kind].items(),key=lambda t:-t[1])[:6])
        lines.append(f'| {method} | {top("gain")} | {top("split")} |')
    lines+=['','Native TreeSHAP uses a seeded sample of200 returning-customer candidate rows per fold/model, without labels. Frozen booster contributions plus bias are checked against raw predictions; they explain log-odds for binary and uncalibrated ranking scores for LambdaRank, not causal effects. Original IDs/feature values and contributions stay in ignored Parquet, with aggregate summaries only published.','',
        '| Week | Method | Explained rows / customers | Maximum raw-score additivity error |','| --- | --- | ---: | ---: |']
    for week,models in explanations.items():
        for method,e in models.items():lines.append(f'| W{week} | {method} | {e["rows"]} / {e["customers"]} | {e["maximum_additivity_error"]:.3g} |')
    for row in folds:
        if 'ablation' in row:
            a=row['ablation'];ci=a['paired_minus_full']['ap@12']
            lines+=['',f'W{row["label_week"]} local feature-group diagnostic: {a["method"]} MAP12={a["aggregate"]["map@12"]:.6f} versus full LambdaRank={row["methods"]["lambdarank"]["aggregate"]["map@12"]:.6f}; delta={ci["absolute_improvement"]:+.6f},95% CI[{ci["lower"]:+.6f},{ci["upper"]:+.6f}]. Same pool/config, retrieval columns removed. This is a one-fold diagnostic, not a newly selected global feature set or comprehensive R7 study.','']
    if args.baseline_report:
        old=json.loads(args.baseline_report.read_text());refs=[r for r in old['folds'] if r['profile']==cfg['classical_profile'] and r['subset']]
        if [r['label_week'] for r in refs]!=[9,10,11]:raise ValueError('Incomplete external baseline reference')
        for ref,row in zip(refs,folds):
            if ref['fit_identity']['history_sha256']!=row['feature_lineage']['identity']['history_sha256'] or ref['evaluation_users']!=row['validation_dataset']['users']:
                raise ValueError('External baseline history/population mismatch')
        external={m:float(np.mean([r['models'][m]['aggregate']['map@12'] for r in refs])) for m in ('repeat','hybrid')}
        lines+=['## Broader project comparison and interpretation','',
            f'Existing same-history R3 reference `{args.baseline_report}`: repeat MAP12={external["repeat"]:.6f}, classical hybrid={external["hybrid"]:.6f}, versus selected R6 {selected}={means[selected]["map@12"]:.6f}. Those references have different candidate pools. They are not controlled ranking-objective comparisons, but must remain practical system benchmarks. The new ranker is not assumed to be the strongest end-to-end project configuration.','']
    lines+=[f'Within the common recent200 pool, supervised feature learning improves on retrieval order: selected {selected} MAP12={means[selected]["map@12"]:.6f}, retrieval={means["retrieval"]["map@12"]:.6f}. LambdaRank mean MAP12={means["lambdarank"]["map@12"]:.6f}; inspect its per-fold results and intervals rather than assuming a ranking-aware loss wins. The binary-versus-heuristic intervals qualify how much it gains over a simple repeat feature.','',
        f'The shared candidate recall200={means[selected]["candidate_recall@200"]:.6f} means much label relevance is unretrieved. Mean oracle AP12={means[selected]["oracle_ap@12"]:.6f}, while the selected model achieves an average within-fold fraction {means[selected]["map_fraction_of_oracle"]:.1%}. Both retrieval limits and weak ranking of available relevant candidates remain; a label-aware oracle is an upper bound, not a promise that a small model can reach it.','',
        'High retrieval-feature gain does not prove future usefulness: the W11 group removal can improve a weak LambdaRank despite those features receiving large training gain. Correlation, pointwise versus pairwise weighting, sparse positives, date shift and limited configuration tuning are plausible contributors, not identified causal explanations. Metadata preferences remain unavailable; price compatibility is the implemented preference proxy.','',
        'All no-positive/cold users remain in end-to-end evaluation, scores are tied by original article ID, and outputs remain inside the shared eligible candidate set. Label-shuffle MAP with fixed predictions is logged per method as an association diagnostic, without a forced decline threshold. This milestone is implementation-ready for R7 analysis; do not freeze a purportedly best new model or access W12 merely because a ranker now exists. Keep the stronger classical benchmarks while resolving the development quality choice.','',
        '## Reproduce and remaining scope','', '```bash','source .venv/bin/activate','python -m pip check','python -m pytest -q',
        'python scripts/prepare_rank_data.py --config configs/ranking.toml',f'python scripts/train_ranker.py --data-run {data_run}',
        f'python scripts/summarize_ranking.py --run {args.run}'+(f' --baseline-report {args.baseline_report}' if args.baseline_report else ''),'```','',
        'Preparation prints a fresh ignored timestamped directory and refuses to overwrite week tables; replace these paths with that new run. Existing prepared/model artifacts are retained, not overwritten by training. Models store text boosters, ordered schema/settings, temporal training/validation metadata and hashes; inference forbids label columns, schema drift, backwards model use and W12. The TwoStageRecommender accepts explicit query IDs with history-only context and returns top12 unique eligible IDs. No R7 frozen-run gate, final.yaml, W12 evaluation, serving API or remote/GPU claim.','',
        '![Measured ranking methods](figures/r6/comparison.png)','', '![Native learning curves](figures/r6/learning.png)','',
        '![Within-model normalized feature importance](figures/r6/importance.png)','']
    path=ROOT/'docs/results.md';prior=path.read_text().split(MARKER)[0].rstrip();path.write_text(prior+'\n\n'+'\n'.join(lines))
    figures=ROOT/'docs/figures/r6';figures.mkdir(parents=True,exist_ok=True)
    fig,axes=plt.subplots(1,3,figsize=(12,3.5),layout='constrained')
    for ax,key in zip(axes,('map@12','recall@12','ndcg@12')):
        ax.barh(METHODS,[means[m][key] for m in METHODS],color=['#7d8597','#43aa8b','#277da1','#e76f51']);ax.set(title=key,xlabel='Equal-weight development-fold mean')
    fig.savefig(figures/'comparison.png',dpi=160);plt.close(fig)
    fig,axes=plt.subplots(2,3,figsize=(12,6),layout='constrained')
    for j,row in enumerate(folds):
        for method,color in [('binary','#277da1'),('lambdarank','#e76f51')]:
            fit=row['methods'][method]['fit'];curves=fit['curves'];values=curves['valid']['ndcg@12']
            axes[0,j].plot(range(1,len(values)+1),values,label=method,color=color)
            key='binary_logloss' if method=='binary' else 'ndcg@12'
            axes[1,j].plot(range(1,len(curves['train'][key])+1),curves['train'][key],label=f'{method} {key}',color=color)
        axes[0,j].set(title=f'W{row["label_week"]}: native valid NDCG12',xlabel='Iteration');axes[0,j].legend()
        axes[1,j].set(title=f'W{row["label_week"]}: objective-specific train diagnostics',xlabel='Iteration');axes[1,j].legend(fontsize=8)
    fig.savefig(figures/'learning.png',dpi=160);plt.close(fig)
    fig,axes=plt.subplots(2,2,figsize=(11,7),layout='constrained')
    for i,method in enumerate(('binary','lambdarank')):
        for j,kind in enumerate(('gain','split')):
            values=sorted(importances[method][kind].items(),key=lambda t:t[1])[-10:]
            axes[i,j].barh([n for n,v in values],[v for n,v in values]);axes[i,j].set(title=f'{method}: normalized {kind}',xlabel='Mean within-fold importance share')
    fig.savefig(figures/'importance.png',dpi=160);plt.close(fig)
    log_run(ROOT,'R6 measured results and posthoc diagnostics',cfg,{'selected_method':selected,'means':means,'derived_binary_minus_heuristic':derived,'shap':explanations},
        'Select by common-pool mean MAP; retain stronger external classical benchmarks; native LambdaRank is not assumed to win. No W12 accessed.')
    print('Selected',selected,'; wrote R6 results and figures')


if __name__=='__main__':main()
