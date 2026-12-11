"""Independent loss references and a deterministic learnability test."""
import math

import numpy as np
import pandas as pd
import pytest
import torch
from torch.nn import functional as F

from conftest import item, user
from recsys.folds import build_dataset
from recsys.two_tower import (FeaturePreprocessor, PurchaseDataset, Tower, TwoTower,
    history_identity, in_batch_loss, load_checkpoint, save_checkpoint, seed_everything)


def test_shapes_normalization_features_and_zero_behavior():
    seed_everything(42, 1)
    tower = Tower(6, 8, 12, 4, category_sizes=(4,), numeric_dim=2)
    out = tower(torch.tensor([1,2,3]), torch.tensor([[1],[0],[2]]), torch.tensor([[1.,0.],[0.,1.],[2.,0.]]))
    assert out.shape == (3,4) and torch.isfinite(out).all()
    torch.testing.assert_close(out.norm(dim=1), torch.ones(3))
    model = TwoTower(6, 7, 8, 12, 4)
    u,v = model(torch.tensor([1,2,3]), torch.tensor([1,4,5]))
    assert u.shape == v.shape == (3,4)
    assert (u @ v.T).shape == (3,3)
    assert torch.isfinite(F.normalize(torch.zeros(2,4), dim=1)).all()
    with pytest.raises(ValueError):
        tower(torch.tensor([1,2,3]))
    with pytest.raises(ValueError):
        model.user_tower(torch.tensor([1.,2.]))


def test_ce_temperature_hand_reference():
    # Dot product is identity, so each row's loss is log(exp(1/t)+1)-1/t.
    U = torch.eye(2, requires_grad=True)
    for temperature in (.5,1.,2.):
        loss, skipped = in_batch_loss(U,U,torch.tensor([1,2]), temperature)
        expected = math.log1p(math.exp(-1/temperature))
        assert not skipped and loss.item() == pytest.approx(expected, abs=1e-7)
    loss.backward()
    assert torch.isfinite(U.grad).all() and U.grad.abs().sum() > 0


def test_duplicate_mask_known_positive_policy_and_no_negatives():
    # IDs [A,A,B], all dot products zero: rows A have 2 choices; row B has 3.
    U = torch.zeros(3,2,requires_grad=True)
    loss, skip = in_batch_loss(U,U,torch.tensor([1,1,2]),1.)
    assert loss.item() == pytest.approx((2*math.log(2)+math.log(3))/3, abs=1e-7)
    assert not skip
    zero, skip = in_batch_loss(U,U,torch.tensor([1,1,1]))
    assert skip and zero.item() == 0 and zero.requires_grad
    zero.backward()
    # No mask for other known positives: the loss API only sees target IDs.
    assert math.isfinite(float(loss.detach()))
    with pytest.raises(ValueError):
        in_batch_loss(torch.empty(0,2),torch.empty(0,2),torch.empty(0,dtype=torch.long))
    for bad in [0,-1,float('nan'),True]:
        with pytest.raises(ValueError):
            in_batch_loss(U,U,torch.tensor([1,2,3]),bad)
    with pytest.raises(ValueError):
        in_batch_loss(U*float('nan'),U,torch.tensor([1,2,3]))


def test_optional_preprocessing_fit_train_only_and_missing():
    training = pd.DataFrame({'type':['A','B',None], 'number':[1.,3.,None]})
    processor = FeaturePreprocessor.fit(training,['type'],['number'])
    cat, num = processor.transform(pd.DataFrame({'type':['FUTURE',None,'A'], 'number':[None,5.,1.]}))
    assert processor.categories == {'type':('A','B')}
    assert cat.tolist() == [[0],[0],[1]]
    np.testing.assert_array_equal(num.numpy(), [[0,1],[3,0],[-1,0]])
    assert processor.numerical['number'] == (2.,1.)


def test_dataset_is_id_only_and_preserves_record_multiplicity(source_factory):
    source = source_factory([(1,1,2,.1),(8,1,2,.2),(8,1,2,.2),(9,999,999,1e99)])
    inputs = build_dataset(9,source=source,subset=False)
    dataset = PurchaseDataset(inputs)
    assert dataset.pairs.shape == (3,2)
    assert dataset.pairs.tolist() == [[1,1]]*3
    assert len(dataset[0]) == 2  # no cutoff aggregates or target-inclusive histories


def test_overfit_one_batch(tmp_path):
    seed_everything(7, 1)
    model = TwoTower(9,9,16,24,8)
    optimizer = torch.optim.AdamW(model.parameters(), lr=.02, weight_decay=0)
    ids = torch.arange(1,9)
    before = model.user_tower.id_embedding.weight.detach().clone()
    losses=[]
    for step in range(160):
        model.train();optimizer.zero_grad(set_to_none=True)
        U,V=model(ids,ids)
        loss,skip=in_batch_loss(U,V,ids,.2)
        assert not skip
        losses.append(float(loss.detach()))
        loss.backward()
        assert all(p.grad is None or torch.isfinite(p.grad).all() for p in model.parameters())
        if step==0:
            assert model.user_tower.id_embedding.weight.grad[1:].abs().sum() > 0
        optimizer.step()
    model.eval()
    with torch.inference_mode():
        U,V=model(ids,ids);scores=U@V.T
    assert losses[-1] < losses[0]*.1
    assert scores.argmax(dim=1).tolist()==list(range(8))
    assert not torch.equal(before, model.user_tower.id_embedding.weight)
    # Zero padding receives no learned identity gradient.
    assert model.user_tower.id_embedding.weight[0].eq(0).all()


def test_checkpoint_roundtrip_and_stale_fold_rejection(source_factory,tmp_path):
    inputs=build_dataset(9,source=source_factory([(8,1,1,.1),(9,2,2,.1)]),subset=False)
    seed_everything(42,1)
    model=TwoTower(2,2,8,8,4)
    path=tmp_path/'toy.pt'
    save_checkpoint(path,model,inputs,epoch=2)
    restored,payload=load_checkpoint(path,inputs)
    assert payload['epoch']==2
    torch.testing.assert_close(restored.user_tower(torch.tensor([1])),model.user_tower(torch.tensor([1])))
    shifted=build_dataset(10,source=source_factory([(8,1,1,.1),(9,2,2,.1)]),subset=False)
    with pytest.raises(ValueError,match='mismatch'):
        load_checkpoint(path,shifted)


def test_stable_large_logits_and_singleton():
    U=torch.eye(3,requires_grad=True)
    loss,skip=in_batch_loss(U,U,torch.tensor([1,2,3]),1e-4)
    assert not skip and torch.isfinite(loss) and float(loss.detach())==0
    loss.backward()
    assert torch.isfinite(U.grad).all()
    zero,skip=in_batch_loss(U[:1],U[:1],torch.tensor([1]),.1)
    assert skip and zero.item()==0
