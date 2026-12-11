"""CPU optimization, deterministic canaries, and checkpoint/index lifecycle."""
from dataclasses import replace
import tomllib
from pathlib import Path

import numpy as np
import pytest
import torch
from torch.utils.data import DataLoader

from conftest import item,user
from recsys.folds import build_dataset,load_ground_truth,FinalTestAccessError
from recsys.retrieval import NeuralRetriever,load_vectors
from recsys.training import train_epoch,overfit_diagnostic,validate_training_config
from recsys.two_tower import PurchaseDataset,TwoTower,seed_everything


def fit(inputs):
    seed_everything(17,1)
    model=TwoTower(len(inputs.customer_map.ids)+1,len(inputs.article_map.ids)+1,8,12,4)
    loader=DataLoader(PurchaseDataset(inputs),batch_size=3,shuffle=True,generator=torch.Generator().manual_seed(17))
    optimizer=torch.optim.AdamW(model.parameters(),lr=.01)
    record=train_epoch(model,loader,optimizer,temperature=.2,device='cpu')
    return model,record


def test_cpu_determinism_and_future_injection(source_factory,tmp_path):
    rows=[(1,1,1,.1),(3,2,2,.2),(8,1,2,.3),(8,2,3,.1),(9,1,3,.1)]
    original=source_factory(rows)
    injected=source_factory(rows+[(9,999,999,999.),(10,1,998,999.),(12,2,997,999.)])
    a=build_dataset(9,source=original,subset=False)
    b=build_dataset(9,source=injected,subset=False)
    assert torch.equal(PurchaseDataset(a).pairs,PurchaseDataset(b).pairs)
    m1,r1=fit(a);m2,r2=fit(b)
    assert r1['loss']==r2['loss'] and r1['seen_records']==4
    for p,q in zip(m1.parameters(),m2.parameters()):
        assert torch.equal(p,q)
    one=NeuralRetriever(m1,a);two=NeuralRetriever(m2,b)
    assert one.recommend([user(1),user(999)],200)==two.recommend([user(1),user(999)],200)
    # Fixed artifacts/preprocessing unchanged even though legitimate W9 labels changed.
    assert load_ground_truth(9,source=original,subset=False).articles_by_customer != load_ground_truth(9,source=injected,subset=False).articles_by_customer
    path=tmp_path/'index.npz';one.save_vectors(path)
    restored=load_vectors(path,b,m2)
    np.testing.assert_array_equal(restored.vectors,one.index.vectors)
    with torch.no_grad():
        next(m2.parameters()).add_(.01)
    with pytest.raises(ValueError,match='checkpoint'):
        load_vectors(path,b,m2)
    shifted=build_dataset(10,source=injected,subset=False)
    assert item(999) in shifted.eligible_articles and item(998) not in shifted.eligible_articles
    with pytest.raises(ValueError,match='history'):
        load_vectors(path,shifted,m1)
    bad_history=a.history.copy()
    bad_history.loc[bad_history.index[0],'t_dat']=a.calendar.bounds(9)[0]
    with pytest.raises(ValueError,match='strictly'):
        PurchaseDataset(replace(a,history=bad_history))
    injected.calls.clear()
    with pytest.raises(FinalTestAccessError):
        build_dataset(12,source=injected)
    assert injected.calls==[]


def test_single_item_batch_skips_optimizer(source_factory):
    inputs=build_dataset(9,source=source_factory([(1,1,1,.1),(2,1,1,.1)]),subset=False)
    seed_everything(42,1);model=TwoTower(2,2,4,4,4)
    before=[p.detach().clone() for p in model.parameters()]
    optimizer=torch.optim.AdamW(model.parameters(),lr=.1,weight_decay=.5)
    with pytest.raises(ValueError,match='No training batch'):
        train_epoch(model,DataLoader(PurchaseDataset(inputs),batch_size=2),optimizer,temperature=.1,device='cpu')
    assert all(torch.equal(a,b) for a,b in zip(before,model.parameters()))


def test_overfit_diagnostic_and_config():
    report=overfit_diagnostic()
    assert report['positive_top1_accuracy']==1 and report['parameters_updated']
    config=tomllib.loads(Path('configs/two_tower.toml').read_text())
    validate_training_config(config)
    for key,value in [('label_weeks',[12]),('batch_size',0),('temperature',float('nan')),('device','mps')]:
        with pytest.raises(ValueError):
            validate_training_config({**config,key:value})


def test_fold_runner_cpu_integration(tmp_path,source_factory,monkeypatch):
    import importlib.util
    from recsys.folds import load_ground_truth as truth
    spec=importlib.util.spec_from_file_location('train_r4','scripts/train_two_tower.py')
    runner=importlib.util.module_from_spec(spec);spec.loader.exec_module(runner)
    source=source_factory([(1,1,1,.1),(2,1,2,.1),(7,2,2,.1),(8,2,3,.1),
        (9,1,2,.1),(9,3,3,.1)])
    inputs=build_dataset(9,source=source,subset=False)
    labels=truth(9,source=source,subset=False)
    monkeypatch.setattr(runner,'build_dataset',lambda *a,**k:inputs)
    monkeypatch.setattr(runner,'load_ground_truth',lambda *a,**k:labels)
    config=tomllib.loads(Path('configs/two_tower.toml').read_text())
    config.update(threads=1,epochs=2,batch_size=4,id_dim=8,hidden_dim=12,embedding_dim=4,bootstrap_iterations=20)
    report=runner.run_fold(config,9,tmp_path)
    assert report['history_records']==4 and report['evaluation_users']==2
    assert report['selected_epoch']==max(report['epochs'],key=lambda r:r['candidate_recall_200'])['epoch']
    assert set(report['models'])=={'recent','repeat','hybrid','neural','combined'}
    assert report['models']['neural']['segments']['cold_start']['users']==1
    assert 'long_tail_recall@200' in report['models']['neural']['aggregate']
    assert (tmp_path/'W9/best.pt').is_file() and (tmp_path/'W9/article-vectors.npz').is_file()
