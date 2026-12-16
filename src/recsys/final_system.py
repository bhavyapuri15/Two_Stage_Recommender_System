"""Frozen repeat/popularity inference and a separate, once-only R7 outcome path.

The ordinary development APIs remain sealed. These guards prevent accidental
reuse; filesystem owners can still bypass them manually, so this is not an OS
security boundary.
"""
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import subprocess

import numpy as np
import pandas as pd
import pyarrow.parquet as pq

from recsys.data import STORED_SCHEMA, TX_SCHEMA, read_manifest, validate_transactions
from recsys.folds import ParquetDevelopmentSource, _read, _prediction_inputs, GroundTruth


def file_hash(path: Path) -> str:
    digest=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for chunk in iter(lambda: stream.read(8*1024*1024), b''):
            digest.update(chunk)
    return digest.hexdigest()


def atomic_json(path: Path, value: dict):
    path=Path(path); temp=path.with_suffix(path.suffix+'.tmp')
    with temp.open('w') as stream:
        json.dump(value,stream,indent=2,allow_nan=False);stream.flush();os.fsync(stream.fileno())
    os.replace(temp,path)


def frozen_config(repo: Path) -> tuple[dict, str, str]:
    """Require exact committed configuration and a clean tracked/untracked tree."""
    repo=Path(repo);path=repo/'configs/final.yaml'
    cfg=json.loads(path.read_text())  # JSON is a YAML1.2 subset; no new dependency.
    validate_final_config(cfg)
    if subprocess.check_output(['git','status','--porcelain','--untracked-files=all'],cwd=repo,text=True).strip():
        raise PermissionError('Final workflow requires a clean Git working tree')
    committed=subprocess.check_output(['git','show','HEAD:configs/final.yaml'],cwd=repo)
    if committed != path.read_bytes():raise PermissionError('Final configuration is not committed exactly')
    commit=subprocess.check_output(['git','rev-parse','HEAD'],cwd=repo,text=True).strip()
    return cfg,file_hash(path),commit


def validate_final_config(cfg: dict):
    expected={'format_version','prepared_dir','population','retrieval','embedding','ranker','feature_schema',
              'eligibility','seed','metrics','selection','commands','data_manifest_sha256'}
    if set(cfg)!=expected or cfg['format_version']!=1:raise ValueError('Unsupported frozen config schema')
    if cfg['population']!={'subset':False,'queries':'all_R1_customer_registry_IDs','evaluation':'all_W12_purchasers_full_truth'}:
        raise ValueError('Unrecognized final population protocol')
    if cfg['retrieval']!={'algorithm':'repeat_recency','candidate_budget':200,'ranking_k':12,
        'repeat_order':['last_purchase_age_ascending','count_descending','article_id_ascending'],
        'fallback':'historical_count_descending_article_id_ascending','quotas':{'repeat':'up_to_200','fallback':'fill_to_200'}}:
        raise ValueError('Unsupported frozen retrieval algorithm or ordering')
    if cfg['embedding']!={'enabled':False,'logq':False,'epochs':0,'checkpoint_selection':'none','configuration':None}:
        raise ValueError('Unused neural component must be explicitly disabled')
    if cfg['ranker']!={'type':'identity_order','hyperparameters':{},'training_label_weeks_if_learned':[10,11],
                        'training_schedule':'none_no_learned_ranker_selected'} or cfg['feature_schema']!=[]:
        raise ValueError('Unsupported final ranker/schema')
    if cfg['eligibility']!='recorded_sale_strictly_before_cutoff_full_history_unknown_index_0':
        raise ValueError('Eligibility policy changed')
    if type(cfg['seed']) is not int or not 0<=cfg['seed']<2**32:raise ValueError('Invalid seed')
    metrics=cfg['metrics']
    if metrics!={'ranking_k':12,'candidate_ks':[100,200],'head_fraction':.1,'bootstrap_iterations':2000,
        'confidence':.95,'definitions':'R2_full_truth_macro_distinct_articles_original_ranks',
        'intervals':'within_week_paired_customer_percentile','comparators':[]}:
        raise ValueError('Final metric contract changed')
    if not cfg['selection'].get('development_only') or len(cfg['data_manifest_sha256'])!=64:
        raise ValueError('Missing selection/data provenance')


class RepeatPopularity:
    """Exact R3 profile-A repeat order without building unused item graphs.

    Prefixes are original IDs, not learned embeddings. Their lossless expansion
    with the common fallback defines the same 200 recommendations for every query.
    """
    def __init__(self, inputs):
        self.inputs=inputs
        dates=pd.to_datetime(inputs.history.t_dat)
        if not (dates<pd.Timestamp(inputs.cutoff)).all():raise ValueError('Future history in final predictor')
        pairs=inputs.history.assign(_age=(pd.Timestamp(inputs.cutoff)-dates).dt.days).groupby(
            ['customer_id','article_id'],observed=True).agg(count=('price','size'),age=('_age','min')).reset_index()
        pairs=pairs.sort_values(['customer_id','age','count','article_id'],ascending=[True,True,False,True],kind='stable')
        self.prefixes={str(u):list(v)[:200] for u,v in pairs.groupby('customer_id',observed=True,sort=False).article_id.agg(list).items()}
        pop=inputs.article_popularity.sort_values(['transactions','article_id'],ascending=[False,True],kind='stable')
        self.fallback=pop.article_id.tolist()[:200]

    def recommend(self, users, k=200):
        return expand_predictions(self.prefixes,self.fallback,users,k)


def expand_predictions(prefixes: dict, fallback: list, users, k: int=200) -> dict:
    if type(k) is not int or not 1<=k<=200:raise ValueError('Prediction budget must be1..200')
    users=list(users)
    if len(users)!=len(set(users)) or any(not isinstance(u,str) or not u for u in users):raise ValueError('Invalid query IDs')
    result={}
    for u in users:
        prefix=prefixes.get(u,[]);seen=set(prefix)
        result[u]=(prefix+[a for a in fallback if a not in seen])[:k]
    return result


def final_history(repo: Path,cfg: dict):
    root=Path(repo)/cfg['prepared_dir']
    if file_hash(root/'manifest.json')!=cfg['data_manifest_sha256']:raise ValueError('Prepared manifest changed')
    source=ParquetDevelopmentSource(root)
    history=_read(source,tuple(range(1,12)),False)  # Explicit W1-W11; never list heldout files.
    return _prediction_inputs(12,history,source.calendar,False)


def prepare_predictions(repo: Path):
    cfg,digest,commit=frozen_config(repo)
    verification_path=repo/'outputs/final-W12/verification.json'
    verification=json.loads(verification_path.read_text())
    if verification['commit']!=commit or verification['config_sha256']!=digest or not verification['passed']:
        raise PermissionError('Passing checks must bind to this exact code/configuration')
    folder=repo/'outputs/final-W12/predictions';folder.mkdir(parents=True,exist_ok=False)
    inputs=final_history(repo,cfg);model=RepeatPopularity(inputs)
    registry=pd.read_parquet(repo/cfg['prepared_dir']/'metadata/customers.parquet',columns=['customer_id'])
    if registry.customer_id.isna().any() or registry.customer_id.duplicated().any():raise ValueError('Invalid query registry')
    registry=registry.sort_values('customer_id',kind='stable').reset_index(drop=True)
    if not set(model.prefixes)<=set(registry.customer_id):raise ValueError('Historical customer absent from registry')
    personal=pd.DataFrame({'customer_id':list(model.prefixes),'prefix_articles':list(model.prefixes.values())})
    personal.to_parquet(folder/'personal.parquet',index=False)
    registry.to_parquet(folder/'queries.parquet',index=False)
    atomic_json(folder/'fallback.json',{'articles':model.fallback})
    eligible=set(inputs.eligible_articles)
    for start in range(0,len(registry),2048):
        lists=model.recommend(registry.customer_id.iloc[start:start+2048].tolist(),200)
        if any(len(r)!=min(200,len(eligible)) or len(r)!=len(set(r)) or not set(r)<=eligible for r in lists.values()):
            raise ValueError('Frozen prediction validity failed')
    prediction_hashes={name:file_hash(folder/name) for name in ('personal.parquet','queries.parquet','fallback.json')}
    manifest={'format_version':1,'config_sha256':digest,'commit':commit,'verification_sha256':file_hash(verification_path),
              'data_manifest_sha256':cfg['data_manifest_sha256'],'history_sha256':hashlib.sha256(pd.util.hash_pandas_object(inputs.history,index=False).values.tobytes()).hexdigest(),
              'queries':len(registry),'personalized_queries':len(personal),'eligible_articles':len(eligible),
              'hashes':prediction_hashes,'query_registry_sha256':file_hash(repo/cfg['prepared_dir']/'metadata/customers.parquet'),
              'representation':'lossless_repeat_prefix_plus_shared_fallback','created_at':datetime.now(timezone.utc).isoformat()}
    atomic_json(folder/'manifest.json',manifest)
    return manifest


def validate_prediction_artifact(repo: Path,cfg: dict,digest: str,commit: str):
    folder=repo/'outputs/final-W12/predictions';manifest=json.loads((folder/'manifest.json').read_text())
    if manifest['config_sha256']!=digest or manifest['commit']!=commit:raise PermissionError('Prediction freeze mismatch')
    for name in ('personal.parquet','queries.parquet','fallback.json'):
        if file_hash(folder/name)!=manifest['hashes'][name]:raise PermissionError('Prediction artifact changed')
    verify=repo/'outputs/final-W12/verification.json'
    if file_hash(verify)!=manifest['verification_sha256']:raise PermissionError('Verification artifact changed')
    verification=json.loads(verify.read_text())
    if not verification['passed'] or verification['commit']!=commit or verification['config_sha256']!=digest:
        raise PermissionError('No matching passing checks')
    if file_hash(repo/cfg['prepared_dir']/'metadata/customers.parquet')!=manifest['query_registry_sha256']:
        raise PermissionError('Customer registry changed')
    return manifest


class HoldoutLedger:
    """Exclusive durable claim is never reset, including post-access failures."""
    def __init__(self,path: Path,bindings: dict):
        self.path=Path(path);self.path.parent.mkdir(parents=True,exist_ok=True)
        self.record={**bindings,'status':'started','started_at':datetime.now(timezone.utc).isoformat()}
        # O_EXCL makes concurrent attempts fail before an outcome reader is reached.
        fd=os.open(self.path,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
        with os.fdopen(fd,'w') as stream:
            json.dump(self.record,stream,indent=2);stream.flush();os.fsync(stream.fileno())

    def update(self,status,**details):
        self.record.update(status=status,updated_at=datetime.now(timezone.utc).isoformat(),**details)
        atomic_json(self.path,self.record)


def _holdout_truth(root: Path,calendar,registry: set[str]):
    """ONLY invoked after the exclusive ledger records outcomes-access-started."""
    folder=Path(root)/'heldout/W12'
    if folder.is_symlink() or not folder.is_dir():raise ValueError('Invalid heldout directory')
    files=sorted(folder.glob('part-*.parquet'))
    if not files:raise ValueError('Missing heldout partitions')
    tables=[]
    for path in files:
        if path.is_symlink() or not path.resolve().is_relative_to(folder.resolve()):raise ValueError('Unsafe holdout path')
        table=pq.ParquetFile(path).read()
        if table.schema!=STORED_SCHEMA:raise ValueError('Invalid heldout schema')
        validate_transactions(table.select(TX_SCHEMA.names))
        if not np.all(calendar.assign(table['t_dat'])==12) or not np.all(table['week'].to_numpy()==12):
            raise ValueError('Heldout date/week mismatch')
        tables.append(table)
    import pyarrow as pa
    purchases=pa.concat_tables(tables).to_pandas(types_mapper=pd.ArrowDtype)
    if not set(purchases.customer_id)<=registry:raise ValueError('Holdout customer missing from frozen query registry')
    truth={str(u):frozenset(v) for u,v in purchases.groupby('customer_id',observed=True,sort=True).article_id}
    return GroundTruth(12,calendar.bounds(12)[0],False,calendar,purchases,truth)


def consume_holdout(repo: Path, bindings: dict, reader, scorer):
    """Callers preflight before claiming; no failure can silently enable a retry."""
    ledger=HoldoutLedger(repo/'outputs/final-W12/holdout-ledger.json',bindings)
    accessed=False
    try:
        ledger.update('outcomes-access-started');accessed=True
        labels=reader()
        result=scorer(labels)
        atomic_json(repo/'outputs/final-W12/results.json',result)
        ledger.update('completed',results_sha256=file_hash(repo/'outputs/final-W12/results.json'))
        return result
    except BaseException as exc:
        ledger.update('failed-after-access' if accessed else 'failed-before-access',error_type=type(exc).__name__)
        raise
