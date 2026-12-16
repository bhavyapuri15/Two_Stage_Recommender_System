"""Prepare R6 W7-W11 candidates/features independently, then attach own-week labels."""
import argparse
from datetime import datetime
import gc
import hashlib
import json
from pathlib import Path
import subprocess
import time
import tomllib
from zoneinfo import ZoneInfo

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from recsys.features import FEATURES,attach_relevance,dataset_statistics
from recsys.folds import build_dataset,load_ground_truth
from recsys.point_in_time import RetrievalContext
from recsys.runlog import log_run

ROOT=Path(__file__).resolve().parents[1]


def validate_config(config):
    if config['label_weeks']!=[9,10,11] or config['subset'] is not True:raise ValueError('R6 permits subset development W9-W11 only')
    if config['candidate_k']!=200 or config['candidate_model'] not in ('recent','hybrid'):raise ValueError('Invalid fixed-budget candidate configuration')
    if not 0<config['short_days']<=config['long_days'] or config['decay_half_life']<=0:raise ValueError('Invalid historical windows')
    if config['neural']['epochs']<1:raise ValueError('Fixed historical neural budget must be positive')


def prepare_week(week,config,output):
    tick=time.perf_counter()
    inputs=build_dataset(week,root=ROOT/config['prepared_dir'],subset=config['subset'])
    settings=tomllib.loads((ROOT/config['classical_config']).read_text())['profiles'][config['classical_profile']]
    folder=output/f'W{week}';folder.mkdir()
    context=RetrievalContext(inputs,config,settings,folder/'retrieval')
    fit_seconds=time.perf_counter()-tick
    # Outcomes are obtained only after historical retrieval models/statistics exist.
    labels=load_ground_truth(week,root=ROOT/config['prepared_dir'],subset=config['subset'])
    users=list(labels.customers);rows=0;feature_seconds=0.;writer=None
    try:
        for start in range(0,len(users),config['query_batch_size']):
            t=time.perf_counter();features=context.build(users[start:start+config['query_batch_size']]);feature_seconds+=time.perf_counter()-t
            labelled=attach_relevance(features,inputs,labels)
            table=pa.Table.from_pandas(labelled,preserve_index=False)
            if writer is None:writer=pq.ParquetWriter(folder/'pairs.parquet',table.schema,compression='zstd')
            writer.write_table(table);rows+=len(labelled)
    finally:
        if writer:writer.close()
    frame=pd.read_parquet(folder/'pairs.parquet')
    stats=dataset_statistics(frame,labels)
    if rows!=len(frame):raise AssertionError('Parquet row count mismatch')
    meta={'label_week':week,'cutoff':str(inputs.cutoff),'lineage':context.lineage,'history_rows':len(inputs.history),
        'label_sha256':hashlib.sha256(pd.util.hash_pandas_object(labels.purchases,index=False).values.tobytes()).hexdigest(),
        'statistics':stats,'retrieval_fit_seconds':fit_seconds,'feature_generation_seconds':feature_seconds,
        'elapsed_seconds':time.perf_counter()-tick,'feature_columns':list(FEATURES)}
    (folder/'metadata.json').write_text(json.dumps(meta,indent=2,allow_nan=False));(folder/'_SUCCESS').touch()
    print(f'W{week}: {rows:,} rows, {stats["positive_labels"]:,} positives, {stats["no_positive_groups"]:,} zero-positive groups; {meta["elapsed_seconds"]:.1f}s',flush=True)
    return meta


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--config',type=Path,default=ROOT/'configs/ranking.toml')
    args=parser.parse_args();config=tomllib.loads(args.config.read_text());validate_config(config)
    stamp=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y%m%d-%H%M%S-%f');output=ROOT/config['output_dir']/stamp
    output.mkdir(parents=True);(output/'config.json').write_text(json.dumps(config,indent=2))
    source={str(p.relative_to(ROOT)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((ROOT/'src/recsys').glob('*.py'))}
    report={'config':config,'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
            'source_sha256':source,'weeks':[]}
    try:
        for week in range(7,12):
            row=prepare_week(week,config,output);report['weeks'].append(row)
            (output/'data-report.json').write_text(json.dumps(report,indent=2,allow_nan=False))
            log_run(ROOT,f'R6 point-in-time dataset W{week}',config,row,'Historical-only fixed-epoch neural/retrieval features; own-week labels attached separately; W12 sealed.')
            gc.collect()
    except Exception as exc:
        log_run(ROOT,'R6 preparation failed',config,{'error':type(exc).__name__,'completed_weeks':len(report['weeks']),'output_dir':str(output)},'Partial preparation is not a complete experiment.')
        raise
    print('Prepared',output,flush=True)


if __name__=='__main__':main()
