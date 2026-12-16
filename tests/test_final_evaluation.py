import json
from pathlib import Path
import subprocess
from concurrent.futures import ThreadPoolExecutor

import pandas as pd
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from conftest import user, item
from recsys.baselines import BaselineSuite
from recsys.data import STORED_SCHEMA
from recsys.final_system import (RepeatPopularity, expand_predictions, validate_final_config, frozen_config,
    HoldoutLedger, consume_holdout, _holdout_truth, atomic_json, file_hash, validate_prediction_artifact)
from recsys.folds import build_dataset, load_ground_truth, FinalTestAccessError


def config():
    return {'format_version':1,'prepared_dir':'data/processed/r1',
        'population':{'subset':False,'queries':'all_R1_customer_registry_IDs','evaluation':'all_W12_purchasers_full_truth'},
        'retrieval':{'algorithm':'repeat_recency','candidate_budget':200,'ranking_k':12,
            'repeat_order':['last_purchase_age_ascending','count_descending','article_id_ascending'],
            'fallback':'historical_count_descending_article_id_ascending','quotas':{'repeat':'up_to_200','fallback':'fill_to_200'}},
        'embedding':{'enabled':False,'logq':False,'epochs':0,'checkpoint_selection':'none','configuration':None},
        'ranker':{'type':'identity_order','hyperparameters':{},'training_label_weeks_if_learned':[10,11],
            'training_schedule':'none_no_learned_ranker_selected'},'feature_schema':[],
        'eligibility':'recorded_sale_strictly_before_cutoff_full_history_unknown_index_0','seed':42,
        'metrics':{'ranking_k':12,'candidate_ks':[100,200],'head_fraction':.1,'bootstrap_iterations':2000,'confidence':.95,
            'definitions':'R2_full_truth_macro_distinct_articles_original_ranks','intervals':'within_week_paired_customer_percentile','comparators':[]},
        'selection':{'development_only':True},'commands':{},'data_manifest_sha256':'a'*64}


def git(repo,*args):
    return subprocess.check_output(['git',*args],cwd=repo,text=True,stderr=subprocess.DEVNULL)


def frozen_repo(tmp_path):
    repo=tmp_path/'repo';repo.mkdir();git(repo,'init')
    (repo/'configs').mkdir();(repo/'configs/final.yaml').write_text(json.dumps(config()))
    (repo/'.gitignore').write_text('outputs/\n')
    git(repo,'add','.');git(repo,'-c','user.name=Test','-c','user.email=test@example.invalid','commit','-m','freeze')
    return repo


def test_repeat_predictor_exactly_matches_classical_and_is_future_invariant(source_factory):
    import tomllib
    profile=tomllib.loads(Path('configs/baselines.toml').read_text())['profiles']['A']
    rows=[(w,u,a,.1) for w in (1,2,3,7,8) for u,a in ((1,1),(1,2),(2,3))]
    rows.extend([(8,1,2,.3),(7,1,4,.2),(8,1,5,.4)])
    source=source_factory(rows);inputs=build_dataset(9,source=source,subset=False)
    final=RepeatPopularity(inputs);suite=BaselineSuite(inputs,profile);users=[user(1),user(2),user(99)]
    for k in (1,12,100,200):
        expected={u:[c.article_id for c in r] for u,r in suite.recommend('repeat',users,k,with_provenance=False).items()}
        assert final.recommend(users,k)==expected
    injected=source_factory(rows+[(9,99,99,999.),(12,1,100,99.)])
    other=RepeatPopularity(build_dataset(9,source=injected,subset=False))
    assert other.recommend(users)==final.recommend(users)
    assert final.recommend([user(99)])[user(99)]==final.fallback
    assert not any(12 in call for call in injected.calls)


def test_committed_clean_freeze_and_config_validation(tmp_path):
    repo=frozen_repo(tmp_path);cfg,digest,commit=frozen_config(repo)
    assert len(digest)==64 and len(commit)==40
    (repo/'new.txt').write_text('dirty')
    with pytest.raises(PermissionError):frozen_config(repo)
    (repo/'new.txt').unlink()
    changed=config();changed['metrics']['ranking_k']=13
    with pytest.raises(ValueError):validate_final_config(changed)
    changed=config();changed['embedding']['enabled']=True
    with pytest.raises(ValueError):validate_final_config(changed)
    changed=config();changed['population']['subset']=True
    with pytest.raises(ValueError):validate_final_config(changed)
    path=repo/'configs/final.yaml';path.write_text(json.dumps(cfg,indent=2))
    with pytest.raises(PermissionError):frozen_config(repo)


def test_ledger_claim_is_atomic_and_completed_run_cannot_repeat(tmp_path):
    calls=[]
    result=consume_holdout(tmp_path,{'frozen':'x'},lambda:calls.append('read') or 7,lambda n:{'value':n})
    assert result=={'value':7} and calls==['read']
    assert json.loads((tmp_path/'outputs/final-W12/holdout-ledger.json').read_text())['status']=='completed'
    with pytest.raises(FileExistsError):consume_holdout(tmp_path,{},lambda:calls.append('read'),lambda n:{})
    assert calls==['read']
    path=tmp_path/'concurrent-ledger.json'
    def claim(_):
        try:HoldoutLedger(path,{});return True
        except FileExistsError:return False
    with ThreadPoolExecutor(2) as pool:assert sum(pool.map(claim,range(2)))==1


def test_post_access_failure_remains_consumed(tmp_path):
    def broken():raise RuntimeError('synthetic reader failed')
    with pytest.raises(RuntimeError):consume_holdout(tmp_path,{},broken,lambda n:{})
    ledger=json.loads((tmp_path/'outputs/final-W12/holdout-ledger.json').read_text())
    assert ledger['status']=='failed-after-access'
    with pytest.raises(FileExistsError):consume_holdout(tmp_path,{},lambda:0,lambda n:{})


def test_holdout_validation_on_synthetic_files_only(tmp_path,source_factory):
    source=source_factory([(12,1,1,.1),(12,1,1,.1)])
    folder=tmp_path/'heldout/W12';folder.mkdir(parents=True)
    pq.write_table(pa.Table.from_pandas(source.frame,schema=STORED_SCHEMA,preserve_index=False),folder/'part-00000.parquet')
    result=_holdout_truth(tmp_path,source.calendar,{user(1)})
    assert len(result.purchases)==2 and result.articles_by_customer=={user(1):frozenset([item(1)])}
    with pytest.raises(ValueError):_holdout_truth(tmp_path,source.calendar,set())
    wrong=source_factory([(11,1,1,.1)])
    pq.write_table(pa.Table.from_pandas(wrong.frame,schema=STORED_SCHEMA,preserve_index=False),folder/'part-00000.parquet')
    with pytest.raises(ValueError):_holdout_truth(tmp_path,source.calendar,{user(1)})


def test_prediction_artifact_hash_tamper_rejected_before_claim(tmp_path):
    repo=frozen_repo(tmp_path);cfg,digest,commit=frozen_config(repo)
    folder=repo/'outputs/final-W12/predictions';folder.mkdir(parents=True)
    for name in ('personal.parquet','queries.parquet','fallback.json'):(folder/name).write_text('synthetic')
    verify=folder.parent/'verification.json';atomic_json(verify,{'passed':True,'commit':commit,'config_sha256':digest})
    registry=repo/cfg['prepared_dir']/'metadata/customers.parquet';registry.parent.mkdir(parents=True);registry.write_text('registry')
    manifest={'commit':commit,'config_sha256':digest,'hashes':{n:file_hash(folder/n) for n in ('personal.parquet','queries.parquet','fallback.json')},
        'verification_sha256':file_hash(verify),'query_registry_sha256':file_hash(registry)}
    atomic_json(folder/'manifest.json',manifest)
    validate_prediction_artifact(repo,cfg,digest,commit)
    (folder/'personal.parquet').write_text('modified')
    with pytest.raises(PermissionError):validate_prediction_artifact(repo,cfg,digest,commit)
    assert not (repo/'outputs/final-W12/holdout-ledger.json').exists()


def test_ordinary_w12_guards_still_fail_before_source_access(source_factory):
    source=source_factory([(12,1,1,.1)])
    for loader in (build_dataset,load_ground_truth):
        with pytest.raises(FinalTestAccessError):loader(12,source=source,subset=False)
    assert source.calls==[]
    assert expand_predictions({'a':['1','2']},['2','3'],['a','cold'],3)=={'a':['1','2','3'],'cold':['2','3']}


def test_final_prepare_and_once_evaluator_end_to_end_on_synthetic_data(tmp_path,source_factory,monkeypatch):
    import importlib.util
    from recsys.data import Calendar
    from recsys.final_system import prepare_predictions
    repo=frozen_repo(tmp_path);cfg=config();root=repo/cfg['prepared_dir'];root.mkdir(parents=True)
    source=source_factory([(w,1,1,.1) for w in range(1,13)]+[(w,2,2,.2) for w in range(1,12)]+[(12,3,2,.1)])
    counts={}
    for week in range(1,12):
        frame=source.frame[source.frame.week.eq(week)]
        folder=root/f'development/week={week:02d}';folder.mkdir(parents=True)
        pq.write_table(pa.Table.from_pandas(frame,schema=STORED_SCHEMA,preserve_index=False),folder/'part-00000.parquet')
        counts[f'W{week}']=len(frame)
    atomic_json(root/'manifest.json',{'format_version':1,'last_date':str(source.calendar.last_date),'weeks':source.calendar.as_dict(),
        'development':{'weekly_rows':counts,'subset_weekly_rows':counts}})
    (root/'_SUCCESS').touch();(root/'metadata').mkdir()
    pd.DataFrame({'customer_id':[user(i) for i in (1,2,3)]}).to_parquet(root/'metadata/customers.parquet',index=False)
    heldout=root/'heldout/W12';heldout.mkdir(parents=True)
    frame=source.frame[source.frame.week.eq(12)]
    pq.write_table(pa.Table.from_pandas(frame,schema=STORED_SCHEMA,preserve_index=False),heldout/'part-00000.parquet')
    cfg['data_manifest_sha256']=file_hash(root/'manifest.json')
    (repo/'configs/final.yaml').write_text(json.dumps(cfg))
    (repo/'.gitignore').write_text('outputs/\ndata/\n')
    git(repo,'add','.');git(repo,'-c','user.name=Test','-c','user.email=test@example.invalid','commit','-m','synthetic-data-freeze')
    _,digest,commit=frozen_config(repo)
    folder=repo/'outputs/final-W12';folder.mkdir(parents=True)
    atomic_json(folder/'verification.json',{'passed':True,'commit':commit,'config_sha256':digest})
    manifest=prepare_predictions(repo)
    assert manifest['queries']==3 and manifest['personalized_queries']==2
    assert not (folder/'holdout-ledger.json').exists()
    assert pd.read_parquet(folder/'predictions/queries.parquet').customer_id.tolist()==[user(i) for i in (1,2,3)]
    spec=importlib.util.spec_from_file_location('final_evaluation_test',Path('scripts/final_evaluation.py'))
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module);monkeypatch.setattr(module,'ROOT',repo)
    module.evaluate()
    result=json.loads((folder/'results.json').read_text())
    assert result['evaluation_users']==2 and result['metrics']['aggregate']['map@12']==.75
    assert json.loads((folder/'holdout-ledger.json').read_text())['status']=='completed'
    with pytest.raises(PermissionError):module.evaluate()


def test_failure_before_outcome_access_is_distinguished(tmp_path,monkeypatch):
    original=HoldoutLedger.update;calls=[]
    def fail_once(self,status,**kwargs):
        if status=='outcomes-access-started':raise OSError('synthetic pre-access failure')
        return original(self,status,**kwargs)
    monkeypatch.setattr(HoldoutLedger,'update',fail_once)
    with pytest.raises(OSError):consume_holdout(tmp_path,{},lambda:calls.append('read'),lambda x:{})
    assert calls==[]
    assert json.loads((tmp_path/'outputs/final-W12/holdout-ledger.json').read_text())['status']=='failed-before-access'
    with pytest.raises(FileExistsError):consume_holdout(tmp_path,{},lambda:0,lambda x:{})
