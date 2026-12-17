"""Export a self-contained serving bundle without opening held-out outcomes."""
from pathlib import Path
import hashlib
import json
import shutil

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq

from recsys.final_system import atomic_json, file_hash, final_history, validate_final_config, validate_prediction_artifact, RepeatPopularity
from recsys.serving import FILES, RecommendationService, model_version


def publish_manifest(folder: Path, config: dict, role: str, cutoff: str, provenance: dict):
    """Finish a non-overwriting export, then independently exercise its loader."""
    hashes={name:file_hash(folder/name) for name in FILES}
    personal=pq.ParquetFile(folder/'personal.parquet').metadata.num_rows
    eligible=pq.ParquetFile(folder/'eligible.parquet').metadata.num_rows
    manifest={'format_version':1,'artifact_role':role,'architecture':'repeat_recency_with_popularity_identity_rank',
        'model_version':model_version(role,hashes),'candidate_budget':200,'feature_schema_version':'repeat-prefix-v1',
        'feature_schema':[],'embedding_dimension':None,'training_cutoff_exclusive':cutoff,
        'counts':{'personalized_customers':personal,'eligible_articles':eligible},'source_provenance':provenance,'files':hashes}
    atomic_json(folder/'manifest.json',manifest)
    service=RecommendationService.load(folder)
    return manifest


def export_final(repo: Path, destination: Path):
    repo,destination=Path(repo),Path(destination)
    config_path=repo/'configs/final.yaml';cfg=json.loads(config_path.read_text());validate_final_config(cfg)
    source=repo/'outputs/final-W12/predictions'
    original=json.loads((source/'manifest.json').read_text())
    digest=file_hash(config_path)
    validate_prediction_artifact(repo,cfg,digest,original['commit'])
    inputs=final_history(repo,cfg)  # Only W1-W11; never outcomes or the heldout tree.
    history_hash=hashlib.sha256(pd.util.hash_pandas_object(inputs.history,index=False).values.tobytes()).hexdigest()
    if history_hash != original['history_sha256']:raise ValueError('Frozen history changed; refuse serving export')
    destination.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(config_path,destination/'config.json')
    for name in ('personal.parquet','fallback.json'):shutil.copyfile(source/name,destination/name)
    pq.write_table(pa.table({'article_id':pa.array(inputs.eligible_articles,type=pa.string())}),destination/'eligible.parquet')
    provenance={'training_commit':original['commit'],'config_sha256':digest,'history_sha256':history_hash,
        'source_prediction_manifest_sha256':file_hash(source/'manifest.json'),'prediction_hashes':original['hashes']}
    return publish_manifest(destination,cfg,'frozen_final',str(inputs.cutoff),provenance)


def export_demo(config_path: Path,destination: Path):
    """Explicitly synthetic API quickstart; never a fallback for absent trained data."""
    cfg=json.loads(Path(config_path).read_text());validate_final_config(cfg)
    destination=Path(destination);destination.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(config_path,destination/'config.json')
    article_ids=[f'{a:010d}' for a in range(1,251)]
    pq.write_table(pa.table({'article_id':article_ids}),destination/'eligible.parquet')
    prefixes=pa.table({'customer_id':[f'{1:064x}',f'{2:064x}'],
        'prefix_articles':[[article_ids[9],article_ids[0]],[article_ids[1],article_ids[2],article_ids[3]]]})
    pq.write_table(prefixes,destination/'personal.parquet')
    atomic_json(destination/'fallback.json',{'articles':article_ids[:200]})
    return publish_manifest(destination,cfg,'synthetic_demo','2020-09-16',{'description':'Synthetic IDs and orders for API demonstration; no H&M model quality claim'})


def export_history_rebuild(repo: Path, destination: Path, expected_history_sha256: str):
    """Reproduce the frozen algorithm without private predictions or final labels.

    New ingestion metadata may differ; exact transaction-history identity may not.
    This is a separately labelled rebuilt snapshot, not a second test evaluation.
    """
    repo,destination=Path(repo),Path(destination)
    config_path=repo/'configs/final.yaml';cfg=json.loads(config_path.read_text());validate_final_config(cfg)
    root=repo/cfg['prepared_dir']
    inputs=final_history(repo,{**cfg,'data_manifest_sha256':file_hash(root/'manifest.json')})
    history_hash=hashlib.sha256(pd.util.hash_pandas_object(inputs.history,index=False).values.tobytes()).hexdigest()
    if history_hash!=expected_history_sha256:raise ValueError('Rebuilt history differs from the recorded W1-W11 snapshot')
    model=RepeatPopularity(inputs)
    destination.mkdir(parents=True,exist_ok=False)
    shutil.copyfile(config_path,destination/'config.json')
    pd.DataFrame({'customer_id':list(model.prefixes),'prefix_articles':list(model.prefixes.values())}).to_parquet(destination/'personal.parquet',index=False)
    atomic_json(destination/'fallback.json',{'articles':model.fallback})
    pq.write_table(pa.table({'article_id':pa.array(inputs.eligible_articles,type=pa.string())}),destination/'eligible.parquet')
    return publish_manifest(destination,cfg,'historical_rebuild',str(inputs.cutoff),
        {'history_sha256':history_hash,'prepared_manifest_sha256':file_hash(root/'manifest.json'),
         'config_sha256':file_hash(config_path),'description':'Rebuilt frozen algorithm from exact recorded W1-W11 history; no final outcome access or new evaluation'})
