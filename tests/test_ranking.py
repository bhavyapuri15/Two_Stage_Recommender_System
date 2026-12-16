"""Manual R6 feature references, temporal artifacts, query groups and CPU boosting."""
from copy import deepcopy
from dataclasses import replace
import json
from pathlib import Path
import shutil
import tomllib

import numpy as np
import pandas as pd
import pytest
import torch

from conftest import user,item
from recsys.features import FEATURES,FEATURE_GROUPS,HistoricalFeatures,attach_relevance,dataset_statistics,feature_matrix
from recsys.folds import build_dataset,load_ground_truth,FinalTestAccessError
from recsys.point_in_time import RetrievalContext,fit_historical_neural,complete_candidates
from recsys.ranking import prepare_groups,validate_groups,rank_predictions,heuristic_scores,train_booster,save_ranker,RankerArtifact,TwoStageRecommender
from recsys.baselines import Candidate
from recsys.interpretability import explain_predictions


def config():
    c=tomllib.loads(Path('configs/ranking.toml').read_text())
    c.update(threads=1,num_boost_round=12,early_stopping_rounds=3,query_batch_size=8)
    c['lightgbm'].update(min_data_in_leaf=1,num_leaves=3,max_bin=15)
    c['neural'].update(id_dim=8,hidden_dim=8,embedding_dim=4,batch_size=8,epochs=2)
    return c


def raw_candidates(pairs):
    f=pd.DataFrame(pairs,columns=['customer_id','article_id'])
    for c in FEATURE_GROUPS['retrieval']:f[c]=0. if c.startswith('from_') or c in ('neural_available','neural_top200') else np.nan
    f['pool_rank']=np.arange(1,len(f)+1,dtype=float);f['pool_score']=1.
    return f


def test_hand_calculated_features_prices_windows_and_missing(source_factory):
    source=source_factory([(1,1,1,.2),(8,1,1,.4),(8,2,2,.8),(7,1,2,.6),(9,1,2,.3),(9,3,2,.3)])
    inputs=build_dataset(9,source=source,subset=False)
    f=HistoricalFeatures(inputs,config()).transform(raw_candidates([(user(1),item(1)),(user(1),item(2)),(user(3),item(2))]))
    a,b,c=f.iloc[0],f.iloc[1],f.iloc[2]
    assert a.user_count==3 and a.user_unique_articles==2 and a.user_frequency_per_week==.375
    assert a.user_price_mean==pytest.approx(.4) and a.user_last_days==7
    assert a.user_recent_short==1 and a.user_recent_long==2
    assert a.item_count==2 and a.item_unique_buyers==1 and a.item_price_mean==pytest.approx(.3)
    assert a.item_decayed_count==pytest.approx(.5+2**-8)
    assert b.pair_count==1 and b.pair_last_days==14 and b.pair_recent_short==0 and b.pair_recent_long==1
    assert b.price_ratio==pytest.approx(1.75) and b.price_difference==pytest.approx(.3)
    assert c.user_known==0 and c.user_count==0 and c.pair_count==0 and c.pair_seen==0
    assert pd.isna(c.user_price_mean) and pd.isna(c.pair_last_days) and pd.isna(c.price_ratio)
    assert feature_matrix(f).shape==(3,len(FEATURES)) and all(f[n].dtype==np.float32 for n in FEATURES)
    labels=load_ground_truth(9,source=source,subset=False);labelled=attach_relevance(f,inputs,labels)
    assert labelled.label.tolist()==[0,1,1] and len(labelled)==len(f)
    stats=dataset_statistics(labelled,labels);assert stats['positive_labels']==2 and stats['users']==2
    with pytest.raises(ValueError):HistoricalFeatures(inputs,config()).transform(pd.concat([raw_candidates([(user(1),item(1))])]*2))
    with pytest.raises(ValueError):feature_matrix(f,('label',))
    with pytest.raises(ValueError):feature_matrix(f.assign(relevance=1))
    with pytest.raises(ValueError):feature_matrix(f.loc[:,list(f.columns[:3])+list(FEATURES[::-1])])
    poisoned=replace(inputs,history=inputs.history.assign(t_dat=inputs.calendar.bounds(9)[0]))
    with pytest.raises(ValueError,match='pre-cutoff'):HistoricalFeatures(poisoned,config())


def test_zero_price_no_division_and_no_ground_truth_insertion(source_factory):
    source=source_factory([(8,1,1,0.),(8,2,2,.5),(9,1,2,.2)])
    inputs=build_dataset(9,source=source,subset=False)
    f=HistoricalFeatures(inputs,config()).transform(raw_candidates([(user(1),item(1))]))
    assert pd.isna(f.price_ratio.iloc[0])
    labelled=attach_relevance(f,inputs,load_ground_truth(9,source=source,subset=False))
    assert len(labelled)==1 and labelled.label.sum()==0
    with pytest.raises(ValueError):HistoricalFeatures(inputs,config()).transform(raw_candidates([(user(1),item(99))]))


def make_features(weeks,source_factory):
    rows=[(1,1,1,.1),(2,1,2,.2),(3,2,2,.2),(6,1,2,.3),(7,1,1,.2),(7,2,2,.2),(8,1,2,.3),(8,2,1,.2),(9,1,1,.1),(9,3,2,.2)]
    source=source_factory(rows);frames=[]
    for week in weeks:
        inputs=build_dataset(week,source=source,subset=False)
        raw=raw_candidates([(user(u),item(a)) for u in (1,2,3) for a in (1,2)])
        raw['pool_rank']=[1,2]*3
        frame=HistoricalFeatures(inputs,config()).transform(raw)
        frames.append(attach_relevance(frame,inputs,load_ground_truth(week,source=source,subset=False)))
    return frames,source


def test_groups_customer_week_contiguity_and_informative_filter(source_factory):
    frames,_=make_features([7,8],source_factory);f=pd.concat(frames,ignore_index=True).sample(frac=1,random_state=42)
    packed=prepare_groups(f)
    assert packed.groups.tolist()==[2]*6 and packed.X.shape==(12,len(FEATURES)) and len(packed.y)==12
    assert packed.frame.iloc[0].label_week==7 and packed.frame.iloc[6].label_week==8
    mixed=prepare_groups(f,informative_only=True);assert len(mixed.groups)==4
    bad=packed.frame.iloc[[0,2,1,*range(3,12)]]
    with pytest.raises(ValueError):validate_groups(bad,np.array([1,1,1,1,2,2,2,2]))
    with pytest.raises(ValueError):validate_groups(packed.frame,np.array([12]))
    with pytest.raises(ValueError):prepare_groups(pd.concat([f,f.iloc[:1]],ignore_index=True))


def test_deterministic_ranks_cold_fallback_and_closed_candidate_set(source_factory):
    frames,_=make_features([9],source_factory);frame=frames[0].drop(columns='label')
    predictions=rank_predictions(frame,np.ones(len(frame)),1)
    assert predictions[user(1)]==[item(1)]  # ID tie break for known customer.
    assert predictions[user(3)]==[item(1)]  # Unknown user follows pool rank.
    scores=np.array([0.,1.,0.,1.,0.,1.]);out=rank_predictions(frame,scores,12)
    assert out[user(1)]==[item(2),item(1)] and out[user(3)]==[item(1),item(2)]
    assert all(set(items)<=set(frame.loc[frame.customer_id==u,'article_id']) for u,items in out.items())
    with pytest.raises(ValueError):rank_predictions(frame,np.full(len(frame),np.nan))


def test_neural_cutoff_policy_and_future_invariance(tmp_path,source_factory):
    rows=[(1,1,1,.1),(6,2,2,.2),(8,1,2,.3),(9,1,1,.2)]
    original=source_factory(rows);future=source_factory(rows+[(9,999,999,1e6),(10,1,999,1e6),(12,1,1,1e6)])
    cfg=config();base=tomllib.loads(Path('configs/baselines.toml').read_text())['profiles']['A'];contexts=[]
    for i,source in enumerate((original,future)):
        inputs=build_dataset(9,source=source,subset=False)
        contexts.append(RetrievalContext(inputs,cfg,base,tmp_path/str(i)))
    a=contexts[0].build([user(1),user(999)]);b=contexts[1].build([user(1),user(999)])
    pd.testing.assert_frame_equal(a,b)
    assert contexts[0].lineage==contexts[1].lineage
    np.testing.assert_array_equal(heuristic_scores(a),heuristic_scores(b))
    assert rank_predictions(a,heuristic_scores(a))==rank_predictions(b,heuristic_scores(b))
    assert load_ground_truth(9,source=original,subset=False).articles_by_customer!=load_ground_truth(9,source=future,subset=False).articles_by_customer
    assert contexts[0].lineage['neural_policy']=='fixed_epochs_no_labels'
    earlier=build_dataset(8,source=original,subset=False);wrong=tmp_path/'wrong';wrong.mkdir()
    shutil.copy(tmp_path/'0/fixed.pt',wrong/'fixed.pt')
    with pytest.raises(ValueError,match='history'):fit_historical_neural(earlier,cfg,wrong)
    future.calls.clear()
    with pytest.raises(FinalTestAccessError):build_dataset(12,source=future)
    assert future.calls==[]
    completed=complete_candidates(contexts[0].inputs,{user(1):[Candidate(item(1),1),Candidate(item(1),2)]},200)
    assert [c.article_id for c in completed[user(1)]]==[item(1),item(2)]


def test_cpu_lightgbm_artifacts_schema_and_shap(tmp_path,source_factory):
    frames,source=make_features([7,8,9],source_factory);train=pd.concat(frames[:2],ignore_index=True);valid=frames[2]
    inputs=build_dataset(9,source=source,subset=False)
    lineage={'identity':{'label_week':9,'subset':False},'feature_config_sha256':'synthetic','classical_config':{}}
    cfg=config()
    for method in ('binary','lambdarank'):
        booster,info=train_booster(train,valid,method,cfg)
        assert info['best_iteration']>=1 and info['training_used']['rows']>0
        folder=tmp_path/method;save_ranker(folder,booster,info,train,9,lineage)
        loaded=RankerArtifact(folder);f=valid.drop(columns='label');scores=loaded.score(f,lineage)
        assert np.isfinite(scores).all() and scores.shape==(6,)
        np.testing.assert_allclose(booster.predict(feature_matrix(f)),scores)
        contributions=booster.predict(feature_matrix(f),pred_contrib=True)
        np.testing.assert_allclose(contributions.sum(axis=1),booster.predict(feature_matrix(f),raw_score=True),atol=1e-8)
        explanation=explain_predictions(booster,f,cfg,folder)
        assert explanation['rows']==4 and explanation['customers']==2 and explanation['maximum_additivity_error']<1e-7
        assert pd.read_parquet(folder/'shap-sample.parquet').user_known.eq(1).all()
        with pytest.raises(ValueError):loaded.score(valid,lineage)
        with pytest.raises(ValueError):loaded.score(f,{**lineage,'feature_config_sha256':'wrong'})
        earlier={**lineage,'identity':{'label_week':8,'subset':False}}
        with pytest.raises(ValueError):loaded.score(frames[1].drop(columns='label'),earlier)
        with pytest.raises(FinalTestAccessError):loaded.score(f,{**lineage,'identity':{'label_week':12,'subset':False}})
    class Context:
        config={'query_batch_size':8}
        def build(self,users):return f[f.customer_id.isin(users)]
    context=Context();context.lineage=lineage
    pipeline=TwoStageRecommender(context,RankerArtifact(tmp_path/'lambdarank'))
    assert all(set(v)<={item(1),item(2)} for v in pipeline.recommend([user(1),user(3)]).values())


def test_oracle_map_and_recall_ceilings_are_distinct(source_factory):
    source=source_factory([(8,1,1,.1),(8,1,2,.2),*[(9,1,a,.1) for a in range(1,21)]])
    inputs=build_dataset(9,source=source,subset=False)
    frame=HistoricalFeatures(inputs,config()).transform(raw_candidates([(user(1),item(1)),(user(1),item(2))]))
    truth=load_ground_truth(9,source=source,subset=False)
    stats=dataset_statistics(attach_relevance(frame,inputs,truth),truth)
    assert stats['oracle_map@12']==pytest.approx(2/12)
    assert stats['oracle_recall@12']==pytest.approx(2/20)


def test_complete_fold_experiment_smoke(tmp_path,source_factory,monkeypatch):
    import hashlib
    monkeypatch.syspath_prepend(str(Path('scripts').resolve()))
    import train_ranker as runner
    frames,source=make_features([7,8,9],source_factory);cfg=config();cfg['ablation_week']=11;cfg['shap_rows']=4
    for week,frame in zip((7,8,9),frames):
        labels=load_ground_truth(week,source=source,subset=False)
        frame=frame[frame.customer_id.isin(labels.customers)]
        folder=tmp_path/f'W{week}';folder.mkdir();frame.to_parquet(folder/'pairs.parquet');(folder/'_SUCCESS').touch()
        lineage={'identity':{'label_week':week,'subset':False},'feature_config_sha256':'smoke','classical_config':{}}
        meta={'label_week':week,'feature_columns':list(FEATURES),'lineage':lineage,'statistics':dataset_statistics(frame,labels),
            'label_sha256':hashlib.sha256(pd.util.hash_pandas_object(labels.purchases,index=False).values.tobytes()).hexdigest(),
            'feature_generation_seconds':0.,'retrieval_fit_seconds':0.}
        (folder/'metadata.json').write_text(json.dumps(meta))
    monkeypatch.setattr(runner,'build_dataset',lambda week,**kwargs:build_dataset(week,source=source,subset=False))
    monkeypatch.setattr(runner,'load_ground_truth',lambda week,**kwargs:load_ground_truth(week,source=source,subset=False))
    report=runner.run_fold(tmp_path,9,cfg)
    assert set(report['methods'])=={'retrieval','heuristic','binary','lambdarank'}
    recalls=[m['aggregate']['candidate_recall@200'] for m in report['methods'].values()]
    assert len(set(recalls))==1
    assert report['methods']['lambdarank']['fit']['validation_used']['groups']==1
    assert (tmp_path/'ranking/W9/lambdarank/shap-summary.json').is_file()


def test_both_objectives_learn_a_controlled_repeat_preference(source_factory):
    # Preferences persist across weeks; features still exclude each own target week.
    source=source_factory([(w,u,a,price) for w in range(1,10) for u,a,price in [(1,1,.2),(2,2,.8)]])
    frames=[]
    for week in (7,8,9):
        inputs=build_dataset(week,source=source,subset=False)
        raw=raw_candidates([(user(u),item(a)) for u in (1,2) for a in (1,2)]);raw['pool_rank']=[1,2]*2
        frame=HistoricalFeatures(inputs,config()).transform(raw)
        frames.append(attach_relevance(frame,inputs,load_ground_truth(week,source=source,subset=False)))
    cfg=config();cfg['lightgbm']['feature_fraction']=1.
    for method in ('binary','lambdarank'):
        booster,_=train_booster(pd.concat(frames[:2],ignore_index=True),frames[2],method,cfg)
        prediction=frames[2].drop(columns='label')
        scores=booster.predict(feature_matrix(prediction))
        assert scores[0]>scores[1] and scores[3]>scores[2]
        assert rank_predictions(prediction,scores,1)=={user(1):[item(1)],user(2):[item(2)]}
