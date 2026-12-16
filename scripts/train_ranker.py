"""R6 equal-candidate ranking comparisons with R2 end-to-end metrics."""
import argparse
import gc
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

import numpy as np
import pandas as pd

ROOT=Path(__file__).resolve().parents[1]
os.environ.setdefault('MPLCONFIGDIR',str(ROOT/'outputs/.matplotlib'))
from recsys.features import FEATURES,FEATURE_GROUPS,feature_matrix
from recsys.folds import build_dataset,load_ground_truth,evaluation_population,get_fold
from recsys.metrics import evaluate_rankings,long_tail_articles,recall_at_k,paired_bootstrap_ci,mean_average_precision_at_k
from recsys.ranking import train_booster,save_ranker,RankerArtifact,heuristic_scores,rank_predictions,lineage_settings
from recsys.runlog import log_run

METHODS=('retrieval','heuristic','binary','lambdarank')


def rss_bytes():
    n=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(n if sys.platform=='darwin' else n*1024)


def load_week(run: Path,week: int):
    if week==12:raise PermissionError('W12 remains sealed')
    folder=run/f'W{week}'
    if not (folder/'_SUCCESS').is_file():raise ValueError('Incomplete historical feature cache')
    meta=json.loads((folder/'metadata.json').read_text())
    if meta['label_week']!=week or meta['feature_columns']!=list(FEATURES):raise ValueError('Feature cache week/schema mismatch')
    frame=pd.read_parquet(folder/'pairs.parquet')
    if not frame.label_week.eq(week).all():raise ValueError('Misdated ranker data')
    feature_matrix(frame)  # Validate schema before any model fitting.
    return frame,meta


def evaluate(frame,inputs,labels,pools,predictions,config):
    popularity=dict(zip(inputs.article_popularity.article_id,inputs.article_popularity.transactions))
    result=evaluate_rankings(labels.articles_by_customer,predictions,eligible_articles=inputs.eligible_articles,candidates=pools,
        historical_popularity=popularity,head_fraction=config['head_fraction'])
    tail=long_tail_articles(popularity,config['head_fraction']);head=set(popularity)-tail
    for u in result.per_user.index:
        actual=labels.articles_by_customer[u];hit=len(actual & set(pools[u]));g=len(actual)
        result.per_user.loc[u,'oracle_ap@12']=min(12,hit)/min(12,g)
        result.per_user.loc[u,'oracle_recall@12']=min(12,hit)/g
        result.per_user.loc[u,'head_recall@12']=recall_at_k(actual & head,predictions[u],12) if actual & head else np.nan
    for c in ('oracle_ap@12','oracle_recall@12','head_recall@12'):
        m=result.per_user[c].mean();result.aggregate[c]=float(m) if pd.notna(m) else None
    for name,key,ceiling in [('map_fraction_of_oracle','map@12','oracle_ap@12'),('recall_fraction_of_oracle','recall@12','oracle_recall@12')]:
        result.aggregate[name]=result.aggregate[key]/result.aggregate[ceiling] if result.aggregate[ceiling] else None
    segments={};population=evaluation_population(inputs,labels)
    for name,mask in [('cold_start',population.cold_start),('returning',~population.cold_start)]:
        selected=result.per_user.loc[population.loc[mask,'customer_id']]
        segments[name]={'users':len(selected),**{c:float(v) if pd.notna(v) else None for c,v in selected.mean().items()}}
    return {'aggregate':result.aggregate,'segments':segments,'validity':result.diagnostics},result.per_user


def compare_scores(old,new,config):
    comparisons={}
    for metric in ('ap@12','recall@12','ndcg@12','head_recall@12','long_tail_recall@12'):
        b=new.reindex(old.index)
        if set(old.index)!=set(new.index) or not old[metric].isna().equals(b[metric].isna()):raise ValueError('Paired populations differ')
        valid=old[metric].notna()
        comparisons[metric]=paired_bootstrap_ci(old.loc[valid,metric].to_dict(),b.loc[valid,metric].to_dict(),
            iterations=config['bootstrap_iterations'],confidence=config['confidence'],seed=config['seed']) if valid.any() else None
    return comparisons


def run_fold(run: Path,week: int,config: dict):
    started=time.perf_counter();folder=run/'ranking'/f'W{week}';folder.mkdir(parents=True,exist_ok=False)
    valid,metadata=load_week(run,week)
    inputs=build_dataset(week,root=ROOT/config['prepared_dir'],subset=config['subset'])
    labels=load_ground_truth(week,root=ROOT/config['prepared_dir'],subset=config['subset'])
    if metadata['label_sha256']!=hashlib.sha256(pd.util.hash_pandas_object(labels.purchases,index=False).values.tobytes()).hexdigest():
        raise ValueError('Cached labels changed since preparation')
    original=valid.sort_values(['customer_id','pool_rank'],kind='stable')
    pools=original.groupby('customer_id',observed=True,sort=False).article_id.agg(list).to_dict()
    if set(pools)!=set(labels.customers):raise ValueError('Evaluation population changed')
    prediction_frame=valid.drop(columns='label');methods={};scores={};train=None
    report={'label_week':week,'ranker_training_label_weeks':list(get_fold(week).ranker_label_weeks),
        'validation_dataset':metadata['statistics'],'methods':methods,'feature_lineage':metadata['lineage'],
        'cached_feature_seconds':metadata['feature_generation_seconds'],'cached_retrieval_fit_seconds':metadata['retrieval_fit_seconds']}
    for method in METHODS:
        if method in ('binary','lambdarank'):
            if train is None:
                tables=[];training_metadata=[]
                for w in get_fold(week).ranker_label_weeks:
                    f,meta=load_week(run,w)
                    if lineage_settings(meta['lineage'])!=lineage_settings(metadata['lineage']):raise ValueError('Training feature settings differ')
                    tables.append(f);training_metadata.append(meta)
                train=pd.concat(tables,ignore_index=True);del tables
                report['training_datasets']={str(m['label_week']):m['statistics'] for m in training_metadata}
            print(f'W{week}: fitting {method} on {len(train):,} rows',flush=True)
            booster,fit=train_booster(train,valid,method,config)
            save_ranker(folder/method,booster,fit,train,week,metadata['lineage'])
            (folder/method/'config.json').write_text(json.dumps(config,indent=2))
            artifact=RankerArtifact(folder/method)
            tick=time.perf_counter();values=artifact.score(prediction_frame,metadata['lineage']);predict_seconds=time.perf_counter()-tick
            # Native TreeSHAP adds to the raw score, not a probability or causal effect.
            sample=feature_matrix(prediction_frame.iloc[:config['shap_rows']])
            contributions=booster.predict(sample,pred_contrib=True,num_threads=config['threads'])
            raw=booster.predict(sample,raw_score=True,num_threads=config['threads'])
            if not np.allclose(contributions.sum(axis=1),raw,atol=1e-7):raise AssertionError('SHAP additivity failed')
            diagnostics={'rows':len(sample),'maximum_additivity_error':float(np.max(np.abs(contributions.sum(axis=1)-raw))),
                'mean_abs_contribution':dict(zip(FEATURES,np.abs(contributions[:,:-1]).mean(axis=0).tolist()))}
            (folder/method/'shap-summary.json').write_text(json.dumps(diagnostics,indent=2))
            pd.DataFrame(contributions,columns=[*FEATURES,'bias']).to_parquet(folder/method/'shap-sample.parquet')
            del booster,artifact;gc.collect()
        else:
            fit=None;tick=time.perf_counter()
            values=-prediction_frame.pool_rank.to_numpy() if method=='retrieval' else heuristic_scores(prediction_frame)
            predict_seconds=time.perf_counter()-tick
        tick=time.perf_counter();predictions=rank_predictions(prediction_frame,values,12);ranking_seconds=time.perf_counter()-tick
        if any(not set(row)<=set(pools[u]) for u,row in predictions.items()):raise AssertionError('Ranker left its candidate set')
        metrics,per_user=evaluate(prediction_frame,inputs,labels,pools,predictions,config)
        permutation=np.random.default_rng(config['seed']).permutation(len(labels.customers))
        shuffled={u:labels.articles_by_customer[labels.customers[int(permutation[i])]] for i,u in enumerate(labels.customers)}
        metrics.update(fit=fit,predict_seconds=predict_seconds,ranking_seconds=ranking_seconds,
            label_shuffle_map=mean_average_precision_at_k(shuffled,predictions,12))
        methods[method]=metrics;scores[method]=per_user;per_user.to_parquet(folder/f'{method}-scores.parquet')
        print(f'  {method}: MAP12={metrics["aggregate"]["map@12"]:.6f}, NDCG12={metrics["aggregate"]["ndcg@12"]:.6f}',flush=True)
    report['paired']={f'{new}_minus_{old}':compare_scores(scores[old],scores[new],config) for new,old in
        [('heuristic','retrieval'),('binary','retrieval'),('lambdarank','retrieval'),('lambdarank','binary')]}
    if week==config['ablation_week']:
        columns=tuple(c for c in FEATURES if c not in FEATURE_GROUPS[config['ablation_drop_group']])
        booster,fit=train_booster(train,valid,'lambdarank',config,columns)
        name='lambdarank_without_'+config['ablation_drop_group'];save_ranker(folder/name,booster,fit,train,week,metadata['lineage'],columns)
        (folder/name/'config.json').write_text(json.dumps(config,indent=2))
        artifact=RankerArtifact(folder/name);predictions=rank_predictions(prediction_frame,artifact.score(prediction_frame,metadata['lineage']))
        metric,per_user=evaluate(prediction_frame,inputs,labels,pools,predictions,config)
        per_user.to_parquet(folder/f'{name}-scores.parquet');report['ablation']={'method':name,'fit':fit,**metric,
            'paired_minus_full':compare_scores(scores['lambdarank'],per_user,config),'scope':'W11 diagnostic only; not a new selected configuration'}
    report['elapsed_seconds']=time.perf_counter()-started;report['process_peak_rss_bytes']=rss_bytes()
    (folder/'summary.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--data-run',type=Path,required=True)
    parser.add_argument('--weeks',type=int,nargs='+',choices=[9,10,11],default=[9,10,11]);args=parser.parse_args()
    config=json.loads((args.data_run/'config.json').read_text())
    if config['label_weeks']!=[9,10,11] or config['subset'] is not True:raise ValueError('Only subset development folds are permitted')
    output=args.data_run/'ranking';output.mkdir(exist_ok=True)
    report={'config':config,'data_run':str(args.data_run),'versions':{n:version(n) for n in ('lightgbm','numpy','pandas','pyarrow')},
        'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'src/recsys').glob('*.py'))},'folds':[]}
    for week in args.weeks:
        try:
            row=run_fold(args.data_run,week,config);report['folds'].append(row)
            (output/'results.json').write_text(json.dumps(report,indent=2,allow_nan=False))
            log_run(ROOT,f'R6 ranking development W{week}',config,row,'Equal recent200 candidates; early stop on native mixed-group NDCG; compare end-to-end R2 MAP; W12 sealed.')
            gc.collect()
        except Exception as exc:
            log_run(ROOT,'R6 training failed',config,{'error':type(exc).__name__,'completed_folds':len(report['folds'])},'Failed/partial experiment; no unmeasured success claim.')
            raise
    print('Saved',output/'results.json',flush=True)


if __name__=='__main__':main()
