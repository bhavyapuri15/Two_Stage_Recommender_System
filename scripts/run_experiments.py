"""R7 audited development consolidation and retrained feature-group removals."""
import argparse
from datetime import datetime
import gc
import hashlib
import json
from pathlib import Path
import resource
import subprocess
import sys
import time
import tomllib
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd

from recsys.baselines import BaselineSuite, MODELS
from recsys.experiments import analyse, compare, feature_removals
from recsys.features import FEATURES
from recsys.folds import build_dataset, load_ground_truth
from recsys.ranking import RankerArtifact, train_booster, save_ranker, rank_predictions, heuristic_scores, lineage_settings
from recsys.retrieval import NeuralRetriever, combine_candidates
from recsys.runlog import log_run
from recsys.two_tower import history_identity, load_checkpoint, seed_everything
from train_ranker import load_week

ROOT = Path(__file__).resolve().parents[1]


def write(path, data):
    path.write_text(json.dumps(data, indent=2, allow_nan=False))


def run_fold(config, week, output):
    started = time.perf_counter(); folder = output/f'W{week}'; folder.mkdir()
    inputs = build_dataset(week, root=ROOT/config['prepared_dir'], subset=True)
    labels = load_ground_truth(week, root=ROOT/config['prepared_dir'], subset=True)
    truth = labels.articles_by_customer; users = list(labels.customers)
    identity = {k: v for k, v in history_identity(inputs).items() if k not in ('customer_ids','article_ids')}
    old = json.loads((ROOT/config['classical_report']).read_text())
    baseline = next(r for r in old['folds'] if r['label_week']==week and r['profile']==config['profile'] and r['subset'])
    if baseline['fit_identity']['history_sha256'] != identity['history_sha256'] or baseline['evaluation_users'] != len(users):
        raise ValueError('Classical history/population changed')
    logq_root = ROOT/config['logq_run']; old5 = json.loads((logq_root/'results.json').read_text())
    classical = tomllib.loads((ROOT/config['classical_config']).read_text())['profiles'][config['profile']]
    suite = BaselineSuite(inputs, classical)
    report = {'label_week': week, 'identity': identity, 'users': len(users), 'models': {}, 'ablations': {},
              'classical_fit_seconds': suite.fit_seconds, 'comparisons': {}}
    scores = {}

    def record(name, pools, predictions, reference=None, runtime=None):
        metrics, per = analyse(inputs, truth, predictions, pools, config,
                              segment_intervals=name in ('repeat','hybrid','binary'))
        if reference:
            for key in ('map@12','recall@12','ndcg@12','precision@12','candidate_recall@200'):
                if not np.isclose(metrics['aggregate'][key], reference['aggregate'][key], atol=1e-12, rtol=0):
                    raise AssertionError(f'Reproduced {name} {key} differs from recorded experiment')
        metrics['runtime'] = runtime; report['models'][name] = metrics; scores[name] = per
        per.to_parquet(folder/f'{name}-scores.parquet')
        pd.DataFrame({'customer_id': users, 'candidates': [pools[u] for u in users],
                      'predictions': [predictions[u] for u in users]}).to_parquet(folder/f'{name}-predictions.parquet', index=False)
        print(f'W{week} {name}: MAP={metrics["aggregate"]["map@12"]:.6f}', flush=True)

    for name in MODELS:
        tick = time.perf_counter(); pools = {}; predictions = {}
        for start in range(0, len(users), 128):
            batch=users[start:start+128]
            pools.update({u: [c.article_id for c in r] for u,r in suite.recommend(name,batch,200,with_provenance=False).items()})
            predictions.update({u: [c.article_id for c in r] for u,r in suite.recommend(name,batch,12,with_provenance=False).items()})
        record(name,pools,predictions,baseline['models'][name],{'recommend_seconds':time.perf_counter()-tick,'shared_fit_seconds':suite.fit_seconds})

    for arm in ('uncorrected','logq'):
        previous=next(r for r in old5['arms'][arm] if r['label_week']==week)
        if previous['identity'] != identity: raise ValueError('Neural history identity differs')
        model,payload=load_checkpoint(logq_root/arm/f'W{week}/best.pt', inputs)
        if payload['epoch'] != previous['selected_epoch'] or payload['config']['logq_correction'] != (arm=='logq'):
            raise ValueError('Neural checkpoint selection mismatch')
        retriever=NeuralRetriever(model,inputs,backend='matrix',batch_size=64)
        tick=time.perf_counter(); neural=retriever.recommend(users,200); elapsed=time.perf_counter()-tick
        for name in ('neural','combined'):
            pool={};pred={}
            for k in (12,200):
                if name=='neural': rows={u:neural[u][:k] for u in users}
                else:
                    classical_rows=suite.recommend('hybrid',users,k,with_provenance=False)
                    rows={u:combine_candidates(classical_rows[u],neural[u],k) for u in users}
                target=pred if k==12 else pool
                target.update({u:[c.article_id for c in r] for u,r in rows.items()})
            record(f'{name}_{arm}',pool,pred,previous['models'][name],{'recomputed_neural_recommend_seconds':elapsed,
                'original_total_seconds':previous['elapsed_seconds'],'original_train_seconds':sum(e['train_seconds'] for e in previous['epochs']),
                'selected_epoch':previous['selected_epoch'],'epoch_budget':len(previous['epochs'])})
        del neural, model, retriever;gc.collect()

    run=ROOT/config['rank_data_run'];cfg=json.loads((run/'config.json').read_text())
    valid,meta=load_week(run,week)
    if meta['lineage']['identity'] != identity:raise ValueError('Rank cache history differs')
    if meta['label_sha256'] != hashlib.sha256(pd.util.hash_pandas_object(labels.purchases,index=False).values.tobytes()).hexdigest():
        raise ValueError('Rank cache labels changed')
    original=valid.sort_values(['customer_id','pool_rank'],kind='stable')
    pools=original.groupby('customer_id',observed=True,sort=False).article_id.agg(list).to_dict()
    frame=valid.drop(columns='label')
    old6=json.loads((run/'ranking/results.json').read_text())
    ref=next(r for r in old6['folds'] if r['label_week']==week)
    for method in ('heuristic','binary','lambdarank'):
        tick=time.perf_counter()
        values=heuristic_scores(frame) if method=='heuristic' else RankerArtifact(run/f'ranking/W{week}/{method}').score(frame,meta['lineage'])
        pred=rank_predictions(frame,values)
        record(method,pools,pred,ref['methods'][method],{'score_rank_seconds':time.perf_counter()-tick,
            'cached_feature_seconds':meta['feature_generation_seconds'],
            'original_fit_seconds':ref['methods'][method]['fit']['train_seconds'] if ref['methods'][method]['fit'] else 0})
    train_tables=[]
    for w in (week-2,week-1):
        table,m=load_week(run,w)
        if lineage_settings(m['lineage']) != lineage_settings(meta['lineage']):raise ValueError('Historical training settings differ')
        train_tables.append(table)
    train=pd.concat(train_tables,ignore_index=True);del train_tables
    for group,removed in feature_removals().items():
        columns=tuple(c for c in FEATURES if c not in removed)
        for method in ('binary','lambdarank'):
            name=f'{method}_without_{group}';print(f'W{week} fitting {name}',flush=True)
            booster,fit=train_booster(train,valid,method,cfg,columns)
            save_ranker(folder/name,booster,fit,train,week,meta['lineage'],columns)
            pred=rank_predictions(frame,RankerArtifact(folder/name).score(frame,meta['lineage']))
            metrics,per=analyse(inputs,truth,pred,pools,config)
            metrics.update(removed_columns=list(removed),retained_columns=list(columns),fit=fit,
                           paired_minus_full=compare(scores[method],per,config,('ap@12',)))
            report['ablations'][name]=metrics;per.to_parquet(folder/f'{name}-scores.parquet')
            del booster;gc.collect()
    for old,new in [('hybrid','repeat'),('hybrid','neural_logq'),('hybrid','combined_logq'),
                    ('neural_uncorrected','neural_logq'),('combined_uncorrected','combined_logq'),
                    ('recent','binary'),('heuristic','binary'),('binary','lambdarank')]:
        report['comparisons'][f'{new}_minus_{old}']=compare(scores[old],scores[new],config)
    report['elapsed_seconds']=time.perf_counter()-started
    peak=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    report['process_peak_rss_bytes']=int(peak if sys.platform=='darwin' else peak*1024)
    write(folder/'summary.json',report)
    return report


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--config',type=Path,default=ROOT/'configs/experiments.toml')
    args=parser.parse_args();config=tomllib.loads(args.config.read_text());seed_everything(config['seed'],config['threads'])
    stamp=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y%m%d-%H%M%S-%f')
    output=ROOT/config['output_dir']/stamp;output.mkdir(parents=True)
    report={'config':config,'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),
            'source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [*sorted((ROOT/'src/recsys').glob('*.py')),Path(__file__)]},'folds':[]}
    write(output/'config.json',config)
    for week in (9,10,11):
        try:
            row=run_fold(config,week,output);report['folds'].append(row);write(output/'results.json',report)
            log_run(ROOT,f'R7 audited development and retrained ablations W{week}',config,row,
                    'Reproduced prior metrics; same-pool feature removals retrained; no holdout access.')
        except Exception as exc:
            log_run(ROOT,'R7 development experiment failed',config,{'error_type':type(exc).__name__,
                'completed_folds':len(report['folds']),'artifact_directory':str(output)},
                'Partial/failed experiment retained; no holdout access or unmeasured success claim.')
            raise
    print('Saved',output/'results.json',flush=True)

if __name__=='__main__':main()
