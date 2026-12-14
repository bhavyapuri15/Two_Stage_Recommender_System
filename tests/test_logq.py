"""Independent probability/loss references and cutoff-correct controlled ablation."""
import importlib.util
import math
from pathlib import Path
import tomllib

import numpy as np
import pandas as pd
import pyarrow.parquet as pq
import pytest
import torch
from torch.nn import functional as F
from torch.utils.data import DataLoader

from conftest import item,user
from recsys.baselines import Candidate,SourceEvidence
from recsys.candidate_export import candidate_rows,SCHEMA
from recsys.folds import build_dataset,load_ground_truth,FinalTestAccessError
from recsys.metrics import long_tail_articles
from recsys.retrieval import NeuralRetriever,combine_candidates
from recsys.retrieval_analysis import add_popularity_metrics
from recsys.sampling import ArticleSampling
from recsys.training import train_epoch
from recsys.two_tower import PurchaseDataset,TwoTower,in_batch_logits,in_batch_loss,seed_everything


def test_q_manual_counts_mapping_and_zero_handling(tmp_path):
    sampling=ArticleSampling.fit(torch.tensor([1]*8+[2]*2),tuple(item(i) for i in (1,2,3)))
    assert sampling.counts.tolist()==[0,8,2,0]
    np.testing.assert_allclose(sampling.probabilities,[0,.8,.2,0])
    np.testing.assert_allclose(sampling.batch_log_q(torch.tensor([2,1,2])),np.log([.2,.8,.2]),atol=1e-7)
    assert torch.isfinite(sampling.log_q).all() and sampling.summary()['probability_sum']==1
    assert sampling.summary()['zero_count_known_articles']==1
    for ids in [torch.tensor([0]),torch.tensor([3]),torch.tensor([4]),torch.tensor([-1])]:
        with pytest.raises(ValueError):sampling.batch_log_q(ids)
    with pytest.raises(ValueError):sampling.batch_log_q(torch.tensor([1.]))
    sampling.save(tmp_path/'q.npz',{'cutoff':'synthetic'})
    with np.load(tmp_path/'q.npz',allow_pickle=False) as saved:
        assert saved['article_ids'].tolist()==list(sampling.article_ids)
        assert str(saved['sha256'])==sampling.fingerprint()


@pytest.mark.parametrize('indices',[torch.empty(0,dtype=torch.long),torch.tensor([0]),torch.tensor([4]),torch.tensor([1.])])
def test_bad_probability_populations(indices):
    with pytest.raises(ValueError):ArticleSampling.fit(indices,(item(1),item(2)))


def test_corrected_logits_and_ce_hand_reference():
    U=torch.eye(2,dtype=torch.float64,requires_grad=True)
    V=torch.eye(2,dtype=torch.float64,requires_grad=True)
    ids=torch.tensor([1,2]);log_q=torch.tensor([math.log(.8),math.log(.2)],dtype=torch.float64)
    logits=in_batch_logits(U,V,ids,1.,item_log_q=log_q)
    expected=torch.tensor([[1-math.log(.8),-math.log(.2)],[-math.log(.8),1-math.log(.2)]],dtype=torch.float64)
    assert logits.shape==(2,2)
    torch.testing.assert_close(logits,expected,rtol=0,atol=1e-14)
    loss,skip=in_batch_loss(U,V,ids,1.,item_log_q=log_q)
    manual=(math.log1p(4*math.exp(-1))+math.log1p(.25*math.exp(-1)))/2
    assert not skip and loss.ndim==0 and loss.item()==pytest.approx(manual,abs=1e-14)
    loss.backward()
    assert all(torch.isfinite(t.grad).all() and t.grad.abs().sum()>0 for t in (U,V))
    # Temperature divides similarities only; it must not divide the logQ term.
    torch.testing.assert_close(in_batch_logits(U,V,ids,.5,item_log_q=log_q),2*torch.eye(2,dtype=torch.float64)-log_q[None,:])


def test_disabled_r4_bitwise_loss_and_gradient_parity_and_uniform_q():
    g=torch.Generator().manual_seed(5)
    U=torch.randn(4,3,generator=g,requires_grad=True,dtype=torch.float64)
    V=torch.randn(4,3,generator=g,requires_grad=True,dtype=torch.float64)
    ids=torch.tensor([1,2,1,3]);mask=ids[:,None]==ids[None,:];mask.fill_diagonal_(False)
    legacy=F.cross_entropy((U@V.T/.3).masked_fill(mask,-torch.inf),torch.arange(4))
    current,_=in_batch_loss(U,V,ids,.3)
    assert torch.equal(legacy,current)
    a=torch.autograd.grad(legacy,(U,V),retain_graph=True);b=torch.autograd.grad(current,(U,V),retain_graph=True)
    assert all(torch.equal(x,y) for x,y in zip(a,b))
    uniform,_=in_batch_loss(U,V,ids,.3,item_log_q=torch.full((4,),math.log(.2),dtype=torch.float64))
    torch.testing.assert_close(current,uniform,atol=1e-14,rtol=1e-14)


def test_mask_and_other_positive_policy_with_logq():
    U=torch.zeros(3,2,requires_grad=True)
    q=torch.tensor([math.log(.4),math.log(.4),math.log(.2)])
    logits=in_batch_logits(U,U,torch.tensor([1,1,2]),1.,item_log_q=q)
    assert torch.isneginf(logits[0,1]) and torch.isneginf(logits[1,0])
    assert torch.isfinite(logits[0,2]) and torch.isfinite(logits.diag()).all()
    loss,skip=in_batch_loss(U,U,torch.tensor([1,1,2]),1.,item_log_q=q)
    assert not skip and loss.item()==pytest.approx((2*math.log(3)+math.log(2))/3,abs=1e-7)
    zero,skip=in_batch_loss(U,U,torch.tensor([1,1,1]),item_log_q=torch.full((3,),math.log(.4)))
    assert skip and zero.item()==0 and zero.requires_grad
    # Only target IDs are accepted by this API: no future/known-other labels enter a mask.


@pytest.mark.parametrize('bad',[torch.tensor([[0.,0.]]),torch.tensor([0,0]),torch.tensor([0.,float('nan')]),
    torch.tensor([0.,-float('inf')]),torch.tensor([0.,.1]),torch.tensor([-1.,-2.],requires_grad=True),torch.empty(2,device='meta')])
def test_logq_invalid_shape_dtype_value_gradient_or_device(bad):
    with pytest.raises(ValueError):in_batch_loss(torch.eye(2),torch.eye(2),torch.tensor([1,2]),item_log_q=bad)


def test_logq_extremes_still_finite_and_both_towers_receive_gradients():
    seed_everything(42,1);model=TwoTower(4,4,8,8,4)
    ids=torch.tensor([1,2,3]);U,V=model(ids,ids)
    loss,skip=in_batch_loss(U,V,ids,.01,item_log_q=torch.tensor([-1000.,-.1,-20.]))
    assert not skip and torch.isfinite(loss)
    loss.backward()
    for tower in [model.user_tower,model.item_tower]:
        assert all(p.grad is None or torch.isfinite(p.grad).all() for p in tower.parameters())
        assert tower.id_embedding.weight.grad.abs().sum()>0


def test_future_injection_q_training_and_retrieval_invariance(source_factory):
    rows=[(1,1,1,.1),(3,2,2,.1),(8,1,2,.1),(9,1,3,.1)]
    original=source_factory(rows);future=source_factory(rows+[(9,999,999,1e9),(10,1,999,1e9),(12,1,1,1e9)])
    models=[];samplings=[]
    for source in (original,future):
        inputs=build_dataset(9,source=source,subset=False);dataset=PurchaseDataset(inputs)
        q=ArticleSampling.fit(dataset.pairs[:,1],inputs.article_map.ids);samplings.append(q)
        seed_everything(42,1);model=TwoTower(3,3,8,8,4)
        loader=DataLoader(dataset,batch_size=3,shuffle=True,generator=torch.Generator().manual_seed(42))
        record=train_epoch(model,loader,torch.optim.AdamW(model.parameters(),lr=.01),temperature=.1,device='cpu',sampling=q,audit_order=True)
        models.append((model,record,NeuralRetriever(model,inputs).recommend([user(1),user(999)],200)))
    assert samplings[0].fingerprint()==samplings[1].fingerprint()
    assert models[0][1]['batch_order_sha256']==models[1][1]['batch_order_sha256']
    assert models[0][1]['loss']==models[1][1]['loss'] and models[0][2]==models[1][2]
    assert load_ground_truth(9,source=original,subset=False).articles_by_customer!=load_ground_truth(9,source=future,subset=False).articles_by_customer
    shifted=build_dataset(10,source=future,subset=False)
    q=ArticleSampling.fit(PurchaseDataset(shifted).pairs[:,1],shifted.article_map.ids)
    assert q.summary()['training_pairs']==5 and item(999) in shifted.eligible_articles
    future.calls.clear()
    with pytest.raises(FinalTestAccessError):build_dataset(12,source=future)
    assert future.calls==[]


def test_head_tail_aggregation_unseen_and_exposure_denominators():
    pop={item(1):8,item(2):2,item(3):2,item(4):1}
    assert long_tail_articles(pop,.5)=={item(3),item(4)}  # ID2 wins the count tie in head.
    truth={user(1):{item(1),item(3),item(99)},user(2):{item(4)}}
    pools={100:{user(1):[item(1),item(2)],user(2):[item(2),item(3)]},
        200:{user(1):[item(1),item(3),item(2)],user(2):[item(4)]}}
    frame=pd.DataFrame(index=list(truth));aggregate={}
    info=add_popularity_metrics(frame,aggregate,pop,truth,pools,.25)
    assert aggregate['head_recall@200']==1 and aggregate['long_tail_recall@200']==1
    assert aggregate['head_users']==1 and aggregate['long_tail_users']==2
    assert pd.isna(frame.loc[user(2),'head_recall@200'])
    assert info['unseen_target_users']==1 and info['unseen_target_distinct_customer_article_pairs']==1
    assert aggregate['unseen_target_share']==pytest.approx(1/6)
    assert info['retrieved_popularity']['200']['head_slot_share']==.25
    assert info['retrieved_popularity']['200']['count_mean']==3.25


def test_combination_preserves_overlap_scores_provenance_and_null_fallback():
    A,B=item(1),item(2);u=user(1)
    classical=[Candidate(A,1,(SourceEvidence('repeat',2,.7),))]
    neural=[Candidate(A,.9,(SourceEvidence('neural',1,.9),)),Candidate(B,.8,(SourceEvidence('neural',2,.8),))]
    combined=combine_candidates(classical,neural,2)
    assert [c.article_id for c in combined]==[A,B]
    assert set(combined[0].provenance)=={SourceEvidence('repeat',2,.7),SourceEvidence('neural',1,.9)}
    rows=candidate_rows({u:combined},{u:neural},frozenset([A,B]))
    assert rows[0]['neural_similarity']==.9 and rows[0]['repeat_score']==.7 and rows[0]['from_neural']
    assert rows[0]['pool_score']==1 and len(rows[0]['provenance'])==2
    fallback={u:[Candidate(A,50,(SourceEvidence('fallback',1,50),))]}
    row=candidate_rows(fallback,fallback,frozenset([A]))[0]
    assert row['neural_similarity'] is None and row['neural_fallback']
    with pytest.raises(ValueError):candidate_rows({u:[combined[0],combined[0]]},{u:neural},frozenset([A,B]))
    with pytest.raises(ValueError):candidate_rows({u:combined},{u:neural},frozenset([A]))


def test_complete_cpu_ablation_and_exports(tmp_path,source_factory,monkeypatch):
    monkeypatch.syspath_prepend(str(Path('scripts').resolve()))
    import train_two_tower as runner
    import run_logq_ablation as ablation
    source=source_factory([(1,1,1,.1),(2,1,2,.1),(7,2,2,.1),(8,2,3,.1),(9,1,2,.1),(9,3,3,.1)])
    inputs=build_dataset(9,source=source,subset=False);labels=load_ground_truth(9,source=source,subset=False)
    monkeypatch.setattr(runner,'build_dataset',lambda *a,**k:inputs)
    monkeypatch.setattr(runner,'load_ground_truth',lambda *a,**k:labels)
    config=tomllib.loads(Path('configs/logq.toml').read_text());ablation.validate_ablation(config)
    config.update(threads=1,epochs=2,batch_size=4,id_dim=8,hidden_dim=12,embedding_dim=4,bootstrap_iterations=20)
    reports=[]
    for enabled,arm in [(False,'uncorrected'),(True,'logq')]:
        folder=tmp_path/arm;folder.mkdir()
        row=runner.run_fold({**config,'logq_correction':enabled,'baseline_bootstrap':False},9,folder)
        reports.append(row)
        assert row['candidate_export_rows']=={'neural':6,'combined':6}
        table=pq.read_table(folder/'W9/combined-candidates.parquet')
        assert table.schema==SCHEMA and table.num_rows==6
        assert 'label' not in table.column_names
    paired=ablation.paired_folds(tmp_path,9,*reports,config)
    assert paired['comparisons']['logq_minus_uncorrected']['candidate_recall@200']['users']==2
    with pytest.raises(ValueError):ablation.validate_ablation({**config,'label_weeks':[12]})
