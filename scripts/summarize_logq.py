"""Publish actual R5 ablation metrics, paired intervals and plots; preserve R3/R4."""
import argparse
import json
import os
from pathlib import Path

import numpy as np
import pyarrow.parquet as pq

from recsys.runlog import log_run

ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

MARKER='<!-- R5 measured results -->'
MODELS={'recent':('uncorrected','recent'),'repeat':('uncorrected','repeat'),'classical hybrid':('uncorrected','hybrid'),
        'uncorrected neural':('uncorrected','neural'),'logQ neural':('logq','neural'),
        'classical + uncorrected':('uncorrected','combined'),'classical + logQ':('logq','combined')}
METRICS=('map@12','recall@12','ndcg@12','candidate_recall@100','candidate_recall@200','head_recall@200',
         'long_tail_recall@200','coverage@200','retrieved_head_fraction@200')


def fmt(value):return 'undefined' if value is None else f'{value:.6f}'


def means(report,arm,model):
    output={}
    for key in METRICS:
        values=[r['models'][model]['aggregate'][key] for r in report['arms'][arm]]
        valid=[v for v in values if v is not None]
        output[key]=float(np.mean(valid)) if valid else None
    return output


def direction(ci):
    if ci is None:return 'undefined segment'
    return 'positive' if ci['lower']>0 else 'negative' if ci['upper']<0 else 'includes zero'


def validate_report(report):
    for arm in ('uncorrected','logq'):
        if [r['label_week'] for r in report['arms'][arm]] != [9,10,11]:
            raise ValueError('Incomplete ablation: require both arms in all three development folds')
    if [r['label_week'] for r in report['paired']] != [9,10,11]:
        raise ValueError('Missing paired control checks')


def plot_popularity_histograms(run_path: Path, figures: Path) -> None:
    """Exact output-occurrence histograms from saved candidates and historical Q counts."""
    edges=np.array([1,2,4,8,16,32,64,128,256,512,1024,np.inf])
    labels=['1','2-3','4-7','8-15','16-31','32-63','64-127','128-255','256-511','512-1023','1024+']
    fig,axes=plt.subplots(1,3,figsize=(13,3.5),layout='constrained')
    histograms={}
    for ax,week in zip(axes,(9,10,11)):
        histograms[str(week)]={}
        for arm,color in [('uncorrected','#277da1'),('logq','#e76f51')]:
            folder=run_path.parent/arm/f'W{week}'
            with np.load(folder/'sampling.npz',allow_pickle=False) as q:
                counts=dict(zip(q['article_ids'].tolist(),q['counts'][1:].tolist()))
            frequencies=np.zeros(len(labels),dtype=np.int64)
            for batch in pq.ParquetFile(folder/'neural-candidates.parquet').iter_batches(columns=['article_id'],batch_size=65536):
                observed=np.fromiter((counts[a] for a in batch.column(0).to_pylist()),dtype=np.int64)
                frequencies+=np.histogram(observed,bins=edges)[0]
            if not frequencies.sum():raise ValueError('Empty candidate export')
            shares=frequencies/frequencies.sum()
            histograms[str(week)][arm]={'bins':labels,'output_occurrences':frequencies.tolist()}
            ax.plot(labels,shares,marker='o',label=arm,color=color)
        ax.set(title=f'W{week}: retrieved historical popularity',ylabel='Fraction of output occurrences',xlabel='Pre-cutoff transaction count (bins)')
        ax.tick_params(axis='x',rotation=65,labelsize=8);ax.grid(alpha=.2);ax.legend()
    fig.savefig(figures/'popularity.png',dpi=160);plt.close(fig)
    (run_path.parent/'retrieved-popularity-histograms.json').write_text(json.dumps(histograms,indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    args=parser.parse_args();report=json.loads(args.run.read_text());validate_report(report)
    cfg=report['config']
    avg={name:means(report,*keys) for name,keys in MODELS.items()}
    qrows=report['arms']['uncorrected']
    lines=[MARKER,'','# R5 — controlled logQ correction','',
        f'Actual run: `{args.run}`; device `{report["device"]}`; versions `{report["versions"]}`. Six complete subset fold/arm runs; W12 remains sealed. No R6 ranker or remote/full-population training is claimed.','',
        '## Implementation and controlled protocol','',
        'Estimate Q(article)=count/N on the actual pre-cutoff purchase-pair column. Uniform row shuffling without replacement preserves this marginal; duplicate purchase records remain rows. No label frequencies, smoothing or clipping. Unknown/zero-count slots have neutral storage and are rejected at training lookup.','',
        'Training logits are `U @ V.T / temperature - batch_log_q[None,:]`. Correct both positive and negative columns, then apply the unchanged duplicate-positive mask and stable diagonal cross-entropy. No other-positive mask or logQ adjustment at inference. The marginal-Q correction is approximate for the finite without-replacement/masked batch, not a claim of unbiased full-catalogue likelihood.','',
        f'Architecture and optimizer match R4: ID{cfg["id_dim"]}, hidden{cfg["hidden_dim"]}, output{cfg["embedding_dim"]}, ReLU and L2; AdamW lr{cfg["learning_rate"]}, weight decay{cfg["weight_decay"]}, batch{cfg["batch_size"]}, temperature{cfg["temperature"]}, seed{cfg["seed"]}, {cfg["epochs"]} epochs. Each fold/arm starts fresh, selecting best dev CR200 with earliest ties. Initial weights, pair population/Q and every epoch order match across arms; classical aggregates are also checked equal.','',
        '| Week | History pairs | Eligible items | Evaluated / cold users | Head / tail truth users | Unseen target users / pairs | Mean unseen truth share | Min Q | Max Q |',
        '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for row in qrows:
        a=row['models']['neural']['aggregate'];p=row['models']['neural']['popularity_analysis'];q=row['sampling']
        lines.append(f'| W{row["label_week"]} | {row["history_records"]:,} | {row["eligible_articles"]:,} | {row["evaluation_users"]:,} / {row["cold_start_users"]:,} | {a["head_users"]:,} / {a["long_tail_users"]:,} | {p["unseen_target_users"]:,} / {p["unseen_target_distinct_customer_article_pairs"]:,} | {a["unseen_target_share"]:.6f} | {q["minimum_positive_q"]:.8f} | {q["maximum_q"]:.6f} |')
    lines+=['','Head is ceil(10% of eligible items), ordered historical count descending/ID ascending; tail is the rest, identical to R2. Head/tail recalls are macro means over users with at least one truth item in that segment; report counts above and exclude empty segments, never fill undefined values with zero. Unseen target counts are distinct customer/article pairs, not raw records. Their recall is zero because they are ineligible; they remain in the primary overall denominator.','',
        '## Equal-budget mean development results','',
        'Unweighted means across W9–W11. Fresh uncorrected/corrected models use identical examples and catalogue. Classical profile A is recomputed on the same population; recent is strongest R3 CR200, repeat strongest MAP. Combined pools use a fixed total200 (half classical-hybrid, half new neural, deduplicate/fill); actual budget-specific12/100 pools are evaluated separately.','',
        '| Model | '+' | '.join(METRICS)+' |','| --- | '+' | '.join(['---:']*len(METRICS))+' |']
    for model,values in avg.items():lines.append('| '+model+' | '+' | '.join(fmt(values[k]) for k in METRICS)+' |')
    lines+=['','Coverage is distinct returned eligible items/catalogue; retrieved head fraction measures output exposure, not relevant hits. A lower exposure count alone is not a relevance gain.','',
        '### Per-fold neural and combined performance','',
        '| Week | Arm / model | Selected epoch | MAP12 | NDCG12 | CR100 | CR200 | Head R100 | Head R200 | Tail R100 | Tail R200 | Cold CR200 | Returning CR200 |',
        '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for arm in ('uncorrected','logq'):
        for row in report['arms'][arm]:
            for model in ('neural','combined'):
                a=row['models'][model]['aggregate'];s=row['models'][model]['segments']
                values=[a[k] for k in ('map@12','ndcg@12','candidate_recall@100','candidate_recall@200','head_recall@100','head_recall@200','long_tail_recall@100','long_tail_recall@200')]
                lines.append(f'| W{row["label_week"]} | {arm} / {model} | {row["selected_epoch"]} | '+' | '.join(fmt(v) for v in values)+f' | {fmt(s["cold_start"]["candidate_recall@200"])} | {fmt(s["returning"]["candidate_recall@200"])} |')
    lines+=['','Cold neural users receive exactly the R3 all-history popularity fallback. Correction cannot change that branch. These are development-selected checkpoints; intervals below do not remove selection bias.','',
        '### Popularity of retrieved occurrences and measured runtime','',
        'Popularity statistics count an item once per appearance across user lists, using training-only transaction counts. Quantiles are within a fold over output occurrences. Coverage instead counts distinct items. Neural inference includes selected CPU checkpoint indexing plus shared200 retrieval; combined also includes classical list construction. Export and per-epoch validation are separate from optimizer time. Peak RSS is the whole process high-water mark, not isolated model or GPU memory.','',
        '| Week | Arm | Final loss | Epoch | Optimizer seconds | Index + neural retrieval seconds | Export seconds | Peak RSS GiB | Head slots@200 | Mean historical count | Count p25 / median / p75 |',
        '| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for arm in ('uncorrected','logq'):
        for row in report['arms'][arm]:
            p=row['models']['neural']['popularity_analysis']['retrieved_popularity']['200'];quant=p['count_quantiles']
            lines.append(f'| W{row["label_week"]} | {arm} | {row["epochs"][-1]["loss"]:.6f} | {row["selected_epoch"]} | {sum(e["train_seconds"] for e in row["epochs"]):.2f} | {row["models"]["neural"]["recommend_seconds"]:.2f} | {row["candidate_export_seconds"]:.2f} | {row["process_peak_rss_bytes"]/2**30:.3f} | {p["head_slot_share"]:.6f} | {p["count_mean"]:.3f} | {quant["p25"]:.0f} / {quant["median"]:.0f} / {quant["p75"]:.0f} |')
    lines+=['','Loss magnitudes across objectives are not directly comparable: logQ changes the choice logits. Compare each curve within its objective and use retrieval metrics for model selection.','',
        '## Paired evaluation uncertainty','',
        f'{cfg["bootstrap_iterations"]} paired customer resamples per fold, {cfg["confidence"]:.0%} percentile intervals, seed{cfg["seed"]}. Customer IDs are explicitly aligned. Segment CIs use the same nonempty-truth segment users. Relative delta is delta/abs(baseline mean), undefined for baseline0. No cross-fold pooling, training-seed variance or multiple-comparison correction.','',
        '| Week | Comparison | Metric | Users | Absolute delta | Relative delta | 95% interval | Direction |',
        '| --- | --- | --- | ---: | ---: | ---: | --- | --- |']
    for paired in report['paired']:
        for comparison,metrics in paired['comparisons'].items():
            for metric,ci in metrics.items():
                if ci is None:continue
                lines.append(f'| W{paired["label_week"]} | {comparison} | {metric} | {ci["users"]} | {ci["absolute_improvement"]:+.6f} | {fmt(ci["relative_improvement"])} | [{ci["lower"]:+.6f}, {ci["upper"]:+.6f}] | {direction(ci)} |')
    lines+=['','## Interpretation','']
    for metric,label in [('candidate_recall@200','Overall CR200'),('long_tail_recall@200','Long-tail R200'),('head_recall@200','Head R200')]:
        old=avg['uncorrected neural'][metric];new=avg['logQ neural'][metric]
        states=[direction(p['comparisons']['logq_minus_uncorrected'][metric]) for p in report['paired']]
        difference=f'{new-old:+.6f}' if old is not None and new is not None else 'undefined'
        lines.append(f'{label}: uncorrected **{fmt(old)}**, corrected **{fmt(new)}**, mean absolute delta **{difference}**. Within-fold interval directions: '+', '.join(f'W{p["label_week"]}={state}' for p,state in zip(report['paired'],states))+'.')
        lines.append('')
    neural=avg['logQ neural']['candidate_recall@200'];recent=avg['recent']['candidate_recall@200']
    combined=avg['classical + logQ']['candidate_recall@200'];hybrid=avg['classical hybrid']['candidate_recall@200']
    lines += [f'Corrected neural versus strongest classical CR200: {neural:.6f} versus recent {recent:.6f}; '+('the neural mean is higher.' if neural>recent else 'recent popularity remains stronger.'), '',
        f'Fixed-budget classical+logQ CR200={combined:.6f}, versus classical hybrid={hybrid:.6f}. '+('The combined mean is higher; inspect the paired combined-minus-hybrid intervals above.' if combined>hybrid else 'The tested allocator does not improve on classical hybrid.'),'',
        'In an idealized independent-negative classifier, uncorrected batch scores can resemble log(P(item|user)/Q(item)); correcting the choice logits lets underlying scores instead model conditional item likelihood. This is intuition, not an exact theorem for this masked without-replacement objective. Subtracting logQ raises rare-item columns in the *training* choice set. The network must adapt its scores under that objective; this is not a rare-item boost applied at serving. Increased head exposure or reduced tail recall is a possible empirical outcome, not a contradiction of the implementation. Report the whole trade-off instead of claiming success from one metric.','',
        'Only one seed, one architecture and one budget are studied. ID-only towers lack event-time behaviour/content and cannot personalize cold users. Slice-relative novelty, catalogue eligibility, masked finite-batch approximation, development checkpoint selection and temporal shift remain limitations. Loss/coverage alone cannot prove recommendation quality. No causal attribution to a particular remaining weakness is established.','',
        '## Candidate interface and reproduction','',
        'Ignored neural/combined Parquet files contain unique eligible original IDs, final rank, pool score, neural cosine (null for fallback), membership/source flags, source ranks/scores and complete overlapping provenance. Sidecars bind cutoff/history and checkpoint weights. Export is batched. R6 must rebuild its historical training label weeks with their own cutoffs; these evaluation-cutoff artifacts must not flow backwards. No ranking model or labels are added to exports.','',
        '```bash','source .venv/bin/activate','python scripts/run_logq_ablation.py --verify-only',
        'python scripts/run_logq_ablation.py --config configs/logq.toml',f'python scripts/summarize_logq.py --run {args.run}','```','',
        'Replace the report path with the new run printed by the runner. Run this summarizer after R3/R4 summarizers to preserve the R5 section. No new dependencies or inference-time logQ adjustment.','',
        '![Actual R5 training curves](figures/r5/training.png)','',
        '![Actual R5 overall/head/tail and exposure comparison](figures/r5/tradeoffs.png)','','![Actual retrieved-popularity distributions](figures/r5/popularity.png)','','Histogram bins count saved candidate occurrences, joined to their training-only Q counts; no validation frequencies enter the x-axis.','']
    path=ROOT/'docs/results.md';prior=path.read_text().split(MARKER)[0].rstrip()
    path.write_text(prior+'\n\n'+'\n'.join(lines))
    figures=ROOT/'docs/figures/r5';figures.mkdir(parents=True,exist_ok=True)
    fig,axes=plt.subplots(2,3,figsize=(12,6),layout='constrained')
    for j,week in enumerate((9,10,11)):
        for arm,color in [('uncorrected','#277da1'),('logq','#e76f51')]:
            row=next(f for f in report['arms'][arm] if f['label_week']==week)
            for i,key in enumerate(('loss','candidate_recall_200')):
                axes[i,j].plot([e['epoch'] for e in row['epochs']],[e[key] for e in row['epochs']],marker='o',label=arm,color=color)
                axes[i,j].set(title=f'W{week}: {key}',xlabel='Epoch');axes[i,j].grid(alpha=.2);axes[i,j].legend()
    fig.savefig(figures/'training.png',dpi=160);plt.close(fig)
    fig,axes=plt.subplots(1,4,figsize=(14,3.7),layout='constrained')
    names=list(avg)
    for ax,key in zip(axes,('candidate_recall@200','head_recall@200','long_tail_recall@200','retrieved_head_fraction@200')):
        ax.barh(names,[avg[n][key] if avg[n][key] is not None else np.nan for n in names],color=['#7d8597']*3+['#277da1','#e76f51','#43aa8b','#f9c74f'])
        ax.set(title=key,xlabel='Equal-weight fold mean')
    fig.savefig(figures/'tradeoffs.png',dpi=160);plt.close(fig)
    plot_popularity_histograms(args.run,figures)
    log_run(ROOT,'R5 measured ablation summary',cfg,{'means':avg,'report':str(args.run)},'Report overall/head/tail trade-offs and paired intervals; no automatic success claim; W12 sealed.')
    print('Wrote R5 section of docs/results.md and docs/figures/r5/')


if __name__=='__main__':main()
