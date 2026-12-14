"""Controlled R5 ablation on the three permitted development folds, reusing R4."""
import argparse
from datetime import datetime
import gc
import hashlib
from importlib.metadata import version
import json
from pathlib import Path
import subprocess
import sys
import tomllib
from zoneinfo import ZoneInfo

import pandas as pd
import torch

from recsys.metrics import paired_bootstrap_ci
from recsys.runlog import log_run
from recsys.training import validate_training_config
from train_two_tower import run_fold,ROOT

ARMS={False:'uncorrected',True:'logq'}
PAIR_METRICS=('ap@12','ndcg@12','candidate_recall@100','candidate_recall@200',
    'head_recall@100','head_recall@200','long_tail_recall@100','long_tail_recall@200',
    'retrieved_head_fraction@200','retrieved_mean_log1p_count@200')


def validate_ablation(config: dict) -> None:
    validate_training_config(config)
    variants=config.get('logq_variants')
    if variants != [False,True] or any(type(v) is not bool for v in variants):
        raise ValueError('R5 requires exactly the uncorrected and corrected arms')
    if not config['subset'] or any(config.get(k) is not True for k in ('audit_batch_order','head_tail_analysis','candidate_export')):
        raise ValueError('R5 requires the customer subset, order audit, segment analysis and candidate export')


def paired_folds(output: Path, week: int, old: dict, new: dict, config: dict) -> dict:
    fields=('identity','history_records','historical_customers','eligible_articles','evaluation_users','cold_start_users',
            'parameters','initial_weights_sha256','training_pairs_sha256','sampling')
    for key in fields:
        if old[key]!=new[key]:
            raise AssertionError(f'Ablation control mismatch: {key}')
    orders=[[e['batch_order_sha256'] for e in f['epochs']] for f in (old,new)]
    if len(orders[0])!=config['epochs'] or orders[0]!=orders[1] or not all(orders[0]):
        raise AssertionError('Ablation batch order/budget differs')
    for model in ('recent','repeat','hybrid'):
        if old['models'][model]['aggregate']!=new['models'][model]['aggregate']:
            raise AssertionError('Classical comparator changed across arms')
    results={}
    for new_model,old_model,old_arm,name in [('neural','neural','uncorrected','logq_minus_uncorrected'),
        ('combined','combined','uncorrected','combined_logq_minus_combined_uncorrected'),
        ('combined','hybrid','logq','combined_logq_minus_classical_hybrid')]:
        a=pd.read_parquet(output/old_arm/f'W{week}'/f'{old_model}-scores.parquet')
        b=pd.read_parquet(output/'logq'/f'W{week}'/f'{new_model}-scores.parquet')
        if set(a.index)!=set(b.index) or not a.index.is_unique or not b.index.is_unique:
            raise AssertionError('Paired customer populations differ')
        b=b.reindex(a.index)
        comparison={}
        for metric in PAIR_METRICS:
            if not a[metric].isna().equals(b[metric].isna()):
                raise AssertionError('Segment populations differ across arms')
            valid=a[metric].notna()
            comparison[metric]=paired_bootstrap_ci(a.loc[valid,metric].to_dict(),b.loc[valid,metric].to_dict(),
                iterations=config['bootstrap_iterations'],confidence=config['confidence'],seed=config['seed']) if valid.any() else None
        results[name]=comparison
    return {'label_week':week,'control_fields_equal':list(fields),'epoch_pair_order_sha256':orders[0],
            'comparisons':results}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,default=ROOT/'configs/logq.toml')
    parser.add_argument('--verify-only',action='store_true')
    args=parser.parse_args();config=tomllib.loads(args.config.read_text());validate_ablation(config)
    if args.verify_only:
        measured={}
        for name,command in [('dependencies',[sys.executable,'-m','pip','--no-cache-dir','check']),
            ('pytest',[sys.executable,'-m','pytest','-q'])]:
            p=subprocess.run(command,cwd=ROOT,capture_output=True,text=True)
            measured[name]={'command':command[1:],'exit_status':p.returncode,'stdout':p.stdout.strip(),'stderr':p.stderr.strip()}
        log_run(ROOT,'R5 synthetic verification',config,measured,'All checks passed; no real outcomes accessed.' if all(v['exit_status']==0 for v in measured.values()) else 'Verification failed; fix before experiments.')
        print(json.dumps(measured,indent=2))
        if any(v['exit_status'] for v in measured.values()):raise SystemExit(1)
        return
    if config['device']=='cuda':
        import os
        os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
        if not torch.cuda.is_available():raise RuntimeError('CUDA requested but unavailable')
    stamp=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y%m%d-%H%M%S-%f')
    output=ROOT/config['output_dir']/stamp;output.mkdir(parents=True)
    for arm in ARMS.values():(output/arm).mkdir()
    (output/'config.toml').write_text(args.config.read_text())
    report={'config':config,'versions':{n:version(n) for n in ('torch','numpy','pandas','pyarrow','faiss-cpu')},
        'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'device':torch.cuda.get_device_name(0) if config['device']=='cuda' else 'cpu','arms':{arm:[] for arm in ARMS.values()},'paired':[],
        'source_sha256':{str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in [
            *sorted((ROOT/'src/recsys').glob('*.py')),Path(__file__),ROOT/'scripts/train_two_tower.py',ROOT/config['classical_config']]}}
    try:
        for week in config['label_weeks']:
            for enabled in config['logq_variants']:
                arm=ARMS[enabled];print(f'R5 {arm} W{week}',flush=True)
                arm_config={**config,'logq_correction':enabled,'baseline_bootstrap':False}
                (output/arm/'config.json').write_text(json.dumps(arm_config,indent=2))
                row=run_fold(arm_config,week,output/arm)
                report['arms'][arm].append(row)
                (output/'results.json').write_text(json.dumps(report,indent=2,allow_nan=False))
                log_run(ROOT,f'R5 {arm} development W{week}',arm_config,row,'Controlled development arm; best CR200 checkpoint; no W12 access.')
                gc.collect()
            paired=paired_folds(output,week,report['arms']['uncorrected'][-1],report['arms']['logq'][-1],config)
            report['paired'].append(paired)
            (output/'results.json').write_text(json.dumps(report,indent=2,allow_nan=False))
            log_run(ROOT,f'R5 paired development W{week}',config,paired,'Matched initialization, row order, Q and population verified; within-fold intervals only.')
    except Exception as exc:
        log_run(ROOT,'R5 experiment failed',config,{'error_type':type(exc).__name__,'completed_arms':{k:len(v) for k,v in report['arms'].items()},'output_dir':str(output)},'Partial experiment, not a completed ablation. W12 sealed.')
        raise
    print('Saved',output/'results.json',flush=True)


if __name__=='__main__':main()
