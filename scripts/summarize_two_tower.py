"""Publish measured R4 tables/figures while preserving the historical R3 report."""
import argparse
import json
import os
from pathlib import Path

import numpy as np

from recsys.runlog import log_run

ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.matplotlib'))
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

MODELS=('recent','repeat','hybrid','neural','combined')
METRICS=('map@12','recall@12','ndcg@12','candidate_recall@100','candidate_recall@200',
    'long_tail_recall@12','long_tail_recall@200','coverage@12','coverage@100','coverage@200')
MARKER='<!-- R4 measured results -->'


def mean(folds,model,metric):
    values=[row['models'][model]['aggregate'].get(metric) for row in folds]
    valid=[v for v in values if v is not None]
    return float(np.mean(valid)) if valid else None


def f(value):
    return 'undefined' if value is None else f'{value:.6f}'


def checked(path):
    report=json.loads(path.read_text())
    if [r['label_week'] for r in report['folds']] != [9,10,11]:
        raise ValueError('Three complete development folds required')
    if report['config']['label_weeks'] != [9,10,11] or not report['config']['subset']:
        raise ValueError('This compact report is for subset W9–W11 only')
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run',type=Path,required=True)
    parser.add_argument('--reference-run',type=Path)
    args=parser.parse_args()
    report=checked(args.run);folds=report['folds'];config=report['config']
    reference=checked(args.reference_run) if args.reference_run else None
    means={m:{metric:mean(folds,m,metric) for metric in METRICS} for m in MODELS}
    neural_wins=means['neural']['candidate_recall@200'] > max(means[m]['candidate_recall@200'] for m in ('recent','repeat','hybrid'))
    combined_wins=means['combined']['candidate_recall@200'] > means['hybrid']['candidate_recall@200']
    neural_conclusion='The neural run improves mean CR200 over these classical comparators; inspect per-fold paired intervals before claiming robust improvement.' if neural_wins else 'The neural run does not outperform the strongest classical retrieval comparator; do not promote it as a performance improvement.'
    combined_conclusion='The measured 50/50 allocator improves mean recall over hybrid at fixed budget; inspect within-fold intervals and the stronger recent source too.' if combined_wins else 'The measured 50/50 allocator loses useful classical slots; complementarity alone does not justify that allocation.'
    lines=[MARKER,'','# R4 — neural retrieval development results','',
        f'Source: `{args.run}`. Exact configuration and source hashes are in that ignored report; dependencies: `{report["versions"]}`. These are actual {config["device"]} subset experiments, not full-population results. W12 outcomes remain sealed.','',
        '## Architecture and selection','',
        f'ID embedding {config["id_dim"]} → Linear {config["hidden_dim"]} → ReLU → Linear {config["embedding_dim"]} → L2 normalization, independently for each tower. No static or behavioural features are enabled. Historical ID maps reserve 0; transaction rows (including duplicates) are shuffled once per epoch without replacement. No dense user-item matrix, dropout, scheduler or logQ correction.','',
        f'AdamW lr={config["learning_rate"]}, weight decay={config["weight_decay"]}, batch={config["batch_size"]}, temperature={config["temperature"]}, seed={config["seed"]}, CPU threads={config["threads"]}, maximum epochs={config["epochs"]}. Select the earliest epoch with maximum development Candidate Recall@200 separately in each fold. Each fold starts from fresh weights. This selection uses W9–W11 labels and the metrics are exploratory, not unbiased final-test estimates.','',
        '| Week | History rows | Historical users | Eligible articles | Label users / cold | Parameters | Selected epoch | Train seconds (all epochs) | Final neural index + retrieval seconds | Peak process GiB |',
        '| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |']
    for row in folds:
        lines.append(f'| W{row["label_week"]} | {row["history_records"]:,} | {row["historical_customers"]:,} | {row["eligible_articles"]:,} | {row["evaluation_users"]:,} / {row["cold_start_users"]:,} | {row["parameters"]:,} | {row["selected_epoch"]} | {sum(e["train_seconds"] for e in row["epochs"]):.2f} | {row["models"]["neural"]["recommend_seconds"]:.2f} | {row["process_peak_rss_bytes"]/2**30:.3f} |')
    toy=report['overfit']
    lines += ['',f'Overfit diagnostic: 8 distinct pairs, {toy["steps"]} steps; loss {toy["initial_loss"]:.6f} → {toy["final_loss"]:.6f}, positive top-1 accuracy {toy["positive_top1_accuracy"]:.1%}; finite gradients, first ID-gradient L1={toy["first_embedding_gradient_l1"]:.6f}, parameter updates verified. This establishes toy learnability, not generalization.','',
        f'Tensor shapes: IDs `(B,)` int64; lookup `(B,{config["id_dim"]})`, output `(B,{config["embedding_dim"]})`; scores/mask `(B,B)`; targets `(B,)`; article vectors `(I,{config["embedding_dim"]})` float32; query scores `({config["query_batch_size"]},I)`. Parameter count is `(U+I+2)*id_dim + 2*((id_dim+1)*hidden_dim+(hidden_dim+1)*embedding_dim)`. Stored vectors require `I*D*4` bytes and bounded query scores `query_batch_size*I*4`; these exclude optimizer/Python memory. RSS above is the process high-water mark, not an incremental per-fold allocation.','',
        '## Equal-population comparison','',
        'Values below are unweighted W9–W11 fold means. Recent is the strongest individual R3 CR200 baseline; repeat is strongest on MAP. Same-run R3 profile A is recomputed on exactly the same subset/catalogue. The combined pool admits half classical-hybrid then half new neural items, deduplicates and fills to a **fixed total K**, independently for K=12/100/200. No unlike scores are added.','',
        '| Model | '+' | '.join(METRICS)+' |','| --- | '+' | '.join(['---:']*len(METRICS))+' |']
    for model in MODELS:
        lines.append('| '+model+' | '+' | '.join(f(means[model][metric]) for metric in METRICS)+' |')
    lines += ['', 'Tail excludes the historical top 10% of eligible articles by transaction count, with ID ties; users with no relevant tail article are excluded from tail means. New/ineligible truth stays in ordinary metric denominators. Coverage is distinct returned eligible articles/catalogue.','',
        '### Per-fold scores and segments','',
        '| Week | Model | MAP12 | CR100 | CR200 | Tail R12 | Tail R200 | Tail users | Cold users | Cold AP12 | Cold CR200 | Returning users | Returning AP12 | Returning CR200 | Shuffled-label MAP12 | Recommend seconds |',
        '| --- | --- | '+' | '.join(['---:']*14)+' |']
    for row in folds:
        for model in MODELS:
            record=row['models'][model];a=record['aggregate'];c=record['segments']['cold_start'];r=record['segments']['returning']
            lines.append(f'| W{row["label_week"]} | {model} | '+ ' | '.join(f(a.get(m)) for m in ('map@12','candidate_recall@100','candidate_recall@200','long_tail_recall@12','long_tail_recall@200')) +f' | {a["long_tail_users"]} | {c["users"]} | {f(c["ap@12"])} | {f(c["candidate_recall@200"])} | {r["users"]} | {f(r["ap@12"])} | {f(r["candidate_recall@200"])} | {f(record["shuffle_map@12"])} | {record["recommend_seconds"]:.3f} |')
    lines += ['', 'Recommendation times exclude classical fitting. Neural includes selected CPU index construction and shared top200 retrieval; classical methods evaluate separate 12/100/200 requests, and combined includes both. These timings are not identical computational workloads. Label shuffle permutes truth among the same customers with predictions fixed. It is an association diagnostic, not a required arbitrary decline threshold. Cold neural users receive all-history R3 popularity, so their output is independent of learned user embeddings.','',
        '### Paired user bootstrap (new minus baseline)','',
        f'{config["bootstrap_iterations"]} resamples, seed {config["seed"]}, {config["confidence"]:.0%} percentile intervals, paired within a fold. Repeated customers across folds are not pooled as independent rows. Selection and multiple comparisons remain limitations.','',
        '| Week | Comparison | Metric | Difference | 95% interval |','| --- | --- | --- | ---: | --- |']
    for row in folds:
        for comparison,metrics in row['paired'].items():
            for metric,ci in metrics.items():
                lines.append(f'| W{row["label_week"]} | {comparison} | {metric} | {ci["absolute_improvement"]:+.6f} | [{ci["lower"]:+.6f}, {ci["upper"]:+.6f}] |')
    union=float(np.mean([r['oracle_union_recall_200_plus_200'] for r in folds]))
    lines += ['', '## What the evidence says','',
        f'Neural mean CR200 is **{f(means["neural"]["candidate_recall@200"])}**, recent popularity **{f(means["recent"]["candidate_recall@200"])}**, classical hybrid **{f(means["hybrid"]["candidate_recall@200"])}**. Fixed-budget combined CR200 is **{f(means["combined"]["candidate_recall@200"])}**. {neural_conclusion}','',
        f'The oracle union of hybrid top-200 and neural top-200 has mean recall **{union:.6f}**, versus hybrid **{f(means["hybrid"]["candidate_recall@200"])}**. Any gain indicates complementary relevant candidates, but this union may contain 400 items and is **not** equal-budget Recall@200. {combined_conclusion}','',
        f'Neural tail recall@200={f(means["neural"]["long_tail_recall@200"])} versus recent={f(means["recent"]["long_tail_recall@200"])} and hybrid={f(means["hybrid"]["long_tail_recall@200"])}. Read tail recall alongside coverage: a wider output vocabulary alone does not establish relevance.','',
        f'Neural returning-customer CR200 ranges {min(r["models"]["neural"]["segments"]["returning"]["candidate_recall@200"] for r in folds):.6f}–{max(r["models"]["neural"]["segments"]["returning"]["candidate_recall@200"] for r in folds):.6f}, while its cold popularity fallback ranges {min(r["models"]["neural"]["segments"]["cold_start"]["candidate_recall@200"] for r in folds):.6f}–{max(r["models"]["neural"]["segments"]["cold_start"]["candidate_recall@200"] for r in folds):.6f}. The main measured weakness is personalized next-week relevance, rather than catalogue breadth: neural candidate coverage@200 is {f(means["neural"]["coverage@200"])}. Exact-search tests agree and emitted recommendations are eligible. This does not prove a single causal explanation.','',
        'The toy optimization succeeds; real training loss and next-week retrieval measure different properties on sparse, truncated purchase history. Cold users cannot acquire personalized vectors; current folds also have unseen/ineligible articles. Uncorrected transaction-frequency negatives, other historical positives treated as negatives, changing fashion demand, and a short training schedule are plausible contributors, not causally proven explanations. Training loss alone is insufficient. A cosine objective without logQ does not guarantee popularity-dominated outputs; inspect actual coverage/tail metrics rather than assuming that effect.','',
        'R5 should isolate the effect of training-only item-sampling probabilities (logQ) against this uncorrected reference, retain duplicate masks and the identical folds/candidate budget, and inspect loss, embedding spread, head/tail recall and returning-customer performance. More epochs or safe historical behaviour representations are separate experiments; no such feature or logQ is implemented here. Choose the practical retriever from these measured comparisons, not from model complexity.','']
    if reference:
        lines += ['### Bounded epoch extension','',
            f'The initial {reference["config"]["epochs"]}-epoch run `{args.reference_run}` had mean neural CR200={mean(reference["folds"],"neural","candidate_recall@200"):.6f}. Continued loss reduction and mostly late checkpoint selection prompted one predeclared extension to {config["epochs"]} epochs with all other training settings unchanged. This is a development experiment, not independent validation.','',
            '| Week | Initial selected epoch | Initial neural CR200 | Extended selected epoch | Extended neural CR200 |', '| --- | ---: | ---: | ---: | ---: |']
        for old,new in zip(reference['folds'],folds):
            lines.append(f'| W{old["label_week"]} | {old["selected_epoch"]} | {f(old["models"]["neural"]["aggregate"]["candidate_recall@200"])} | {new["selected_epoch"]} | {f(new["models"]["neural"]["aggregate"]["candidate_recall@200"])} |')
    diagnostics_path=args.run.parent/'diagnostics.json'
    if diagnostics_path.is_file():
        diagnostics=json.loads(diagnostics_path.read_text())
        lines += ['### Training-only embedding inspection','',diagnostics['method'],'',diagnostics['warning'],'',
            '| Week | Observed pair mean cosine | Permuted different-item mean cosine | Batch128 training item top1 | All-item mean pairwise cosine | Sample user mean pairwise cosine | Mean coordinate std |',
            '| --- | ---: | ---: | ---: | ---: | ---: | ---: |']
        for row in diagnostics['folds']:
            lines.append(f'| W{row["label_week"]} | '+' | '.join(f(row[key]) for key in ('observed_pair_cosine_mean','permuted_different_item_cosine_mean','training_batch128_positive_item_top1','item_mean_pairwise_cosine','training_user_mean_pairwise_cosine','item_coordinate_std_mean'))+' |')
        lines += ['', 'A positive training-pair gap establishes fitted association, not future relevance. Mean pairwise cosine and coordinate variation describe vector spread; they cannot on their own establish semantic quality or explain poor validation recall.','']
    lines += ['## Reproduce and limits','', '```bash','source .venv/bin/activate','python -m pytest -q',
        'python scripts/train_two_tower.py --config configs/two_tower.toml',
        'python scripts/train_two_tower.py --config configs/two_tower_extended.toml' if reference else '# Reference configuration above is sufficient',
        f'python scripts/summarize_two_tower.py --run {args.run}'+(f' --reference-run {args.reference_run}' if reference else ''),'```','',
        'Each run writes new ignored output paths. Checkpoints include state, maps/history, optimizer state, config and epoch; loading verifies identity. Vector artifacts also bind to a model-weight fingerprint. Checkpoint loading supports inference; exact mid-training resume/RNG restoration is not implemented.','',
        'The GPU notebook is an unexecuted remote template that reuses this entry point. Only the execution device recorded above is measured; no full-population neural result is claimed. The pinned macOS wheels require isolated FAISS subprocess search due to an observed duplicate OpenMP runtime abort; Linux uses direct IndexFlatIP. The matrix backend is the measured local default. No approximate index, W12 evaluation, R5 correction or R6 ranker exists.','',
        '![Measured R4 loss and development retrieval curves](figures/r4/training.png)','',
        '![Measured equal-budget R4 comparison](figures/r4/comparison.png)','']
    path=ROOT/'docs/results.md'
    prior=path.read_text().split(MARKER)[0].rstrip()
    path.write_text(prior+'\n\n'+'\n'.join(lines))
    figures=ROOT/'docs/figures/r4';figures.mkdir(parents=True,exist_ok=True)
    fig,axes=plt.subplots(1,2,figsize=(11,3.6),layout='constrained')
    for row in folds:
        xs=[e['epoch'] for e in row['epochs']]
        for ax,key in zip(axes,('loss','candidate_recall_200')):
            ax.plot(xs,[e[key] for e in row['epochs']],marker='o',label=f'W{row["label_week"]}')
        selected=next(e for e in row['epochs'] if e['epoch']==row['selected_epoch'])
        axes[1].scatter([selected['epoch']],[selected['candidate_recall_200']],marker='*',s=140,zorder=5)
    for ax,title in zip(axes,('Training in-batch cross-entropy','Development Candidate Recall@200')):
        ax.set(xlabel='Epoch',title=title);ax.legend();ax.grid(alpha=.2)
    fig.savefig(figures/'training.png',dpi=170);plt.close(fig)
    fig,axes=plt.subplots(1,3,figsize=(12,3.3),layout='constrained')
    for ax,metric in zip(axes,('map@12','candidate_recall@200','long_tail_recall@200')):
        values=[means[m][metric] or 0 for m in MODELS]
        ax.barh(MODELS,values,color=['#277da1']*3+['#f3722c','#43aa8b'])
        ax.set(title=metric,xlabel='Equal-weight development-fold mean')
    fig.savefig(figures/'comparison.png',dpi=170);plt.close(fig)
    log_run(ROOT,'R4 measured results summary',config,{'means':means,'report':str(args.run),'oracle_union_400':union},
        neural_conclusion+' '+combined_conclusion+' W12 sealed.')
    print('Wrote docs/results.md R4 section and docs/figures/r4/')


if __name__=='__main__':
    main()
