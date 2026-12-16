"""R7 frozen final workflow: verify -> prepare -> evaluate once; status is read-only."""
import argparse
from datetime import datetime, timezone
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys
import time

import pandas as pd

from recsys.experiments import analyse, mean_ci
from recsys.final_system import (frozen_config, final_history, prepare_predictions, validate_prediction_artifact,
    expand_predictions, consume_holdout, _holdout_truth, file_hash, atomic_json)

ROOT=Path(__file__).resolve().parents[1]


def verify():
    cfg,digest,commit=frozen_config(ROOT)
    if (ROOT/'outputs/final-W12/holdout-ledger.json').exists():raise PermissionError('Holdout already claimed; verification cannot reset it')
    folder=ROOT/'outputs/final-W12';folder.mkdir(parents=True,exist_ok=True)
    checks=[]
    for command in ([sys.executable,'-m','pip','--no-cache-dir','check'],[sys.executable,'-m','pytest','-q']):
        result=subprocess.run(command,cwd=ROOT,text=True,capture_output=True)
        checks.append({'command':command,'exit_status':result.returncode,'stdout':result.stdout,'stderr':result.stderr})
    _,after_digest,after_commit=frozen_config(ROOT)
    if (digest,commit)!=(after_digest,after_commit):raise PermissionError('Code/config changed during verification')
    report={'commit':commit,'config_sha256':digest,'passed':all(r['exit_status']==0 for r in checks),
            'checks':checks,'timestamp':datetime.now(timezone.utc).isoformat()}
    atomic_json(folder/'verification.json',report)
    print(json.dumps(report,indent=2))
    if not report['passed']:raise SystemExit(1)


def evaluate():
    started=time.perf_counter();cfg,digest,commit=frozen_config(ROOT)
    if (ROOT/'outputs/final-W12/holdout-ledger.json').exists():raise PermissionError('W12 has already been claimed; inspect status, never reset it')
    manifest=validate_prediction_artifact(ROOT,cfg,digest,commit)
    folder=ROOT/'outputs/final-W12/predictions'
    inputs=final_history(ROOT,cfg)
    import hashlib
    history_hash=hashlib.sha256(pd.util.hash_pandas_object(inputs.history,index=False).values.tobytes()).hexdigest()
    if history_hash!=manifest['history_sha256']:raise PermissionError('Prediction history changed')
    registry=pd.read_parquet(folder/'queries.parquet').customer_id.tolist()
    expected=pd.read_parquet(ROOT/cfg['prepared_dir']/'metadata/customers.parquet',columns=['customer_id']).customer_id.tolist()
    if registry!=sorted(set(expected)) or len(registry)!=manifest['queries']:raise PermissionError('Incomplete frozen query population')
    table=pd.read_parquet(folder/'personal.parquet')
    if table.customer_id.duplicated().any() or set(table.customer_id)!=set(inputs.historical_customers):
        raise PermissionError('Invalid personalized query mapping')
    prefixes={u:list(v) for u,v in zip(table.customer_id,table.prefix_articles)}
    fallback=json.loads((folder/'fallback.json').read_text())['articles']
    eligible=set(inputs.eligible_articles)
    if len(fallback)!=min(200,len(eligible)) or len(fallback)!=len(set(fallback)) or not set(fallback)<=eligible:
        raise PermissionError('Invalid frozen fallback')
    if any(len(r)!=len(set(r)) or len(r)>200 or not set(r)<=eligible for r in prefixes.values()):
        raise PermissionError('Invalid personalized recommendations')
    # Recheck Git immediately before claim; all preparation above was historical.
    if frozen_config(ROOT)[1:]!=(digest,commit):raise PermissionError('Freeze changed before claim')
    bindings={'config_sha256':digest,'commit':commit,'prediction_manifest_sha256':file_hash(folder/'manifest.json')}

    def score(labels):
        # Labels select ONLY the fixed R2 evaluation population, never predictions.
        candidates=expand_predictions(prefixes,fallback,labels.customers,200)
        predictions={u:r[:12] for u,r in candidates.items()}
        settings={'seed':cfg['seed'],**cfg['metrics']}
        report,per=analyse(inputs,labels.articles_by_customer,predictions,candidates,settings,segment_intervals=True)
        intervals={name:mean_ci(per[name].to_dict(),settings) for name in
            ('ap@12','recall@12','precision@12','ndcg@12','candidate_recall@100','candidate_recall@200','long_tail_recall@12','head_recall@12')}
        per.to_parquet(ROOT/'outputs/final-W12/per-user-scores.parquet')
        return {**bindings,'prediction_hashes':manifest['hashes'],'timestamp':datetime.now(timezone.utc).isoformat(),
                'label_week':12,'subset':False,'evaluation_users':len(labels.customers),'history_sha256':history_hash,
                'versions':{n:version(n) for n in ('numpy','pandas','pyarrow','scipy')},
                'metrics':report,'confidence_intervals':intervals,'elapsed_seconds':time.perf_counter()-started,
                'selection_status':'Frozen development-selected model; no post-holdout tuning or alternate model comparison'}
    report=consume_holdout(ROOT,bindings,lambda:_holdout_truth(ROOT/cfg['prepared_dir'],inputs.calendar,set(registry)),score)
    print(json.dumps(report,indent=2))


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('action',choices=['verify','prepare','evaluate','status'])
    action=parser.parse_args().action
    if action=='status':
        path=ROOT/'outputs/final-W12/holdout-ledger.json'
        print(path.read_text() if path.exists() else 'Unclaimed: W12 has not been opened by the final evaluator.')
    elif action=='verify':verify()
    elif action=='prepare':
        if (ROOT/'outputs/final-W12/holdout-ledger.json').exists():raise PermissionError('Holdout already claimed')
        print(json.dumps(prepare_predictions(ROOT),indent=2))
    else:evaluate()

if __name__=='__main__':main()
