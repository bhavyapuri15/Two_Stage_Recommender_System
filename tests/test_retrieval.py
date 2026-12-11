import numpy as np
import pytest
import torch

from conftest import item,user
from recsys.baselines import Candidate
from recsys.folds import build_dataset
from recsys.retrieval import ExactIndex, NeuralRetriever, combine_candidates
from recsys.two_tower import TwoTower, seed_everything


def test_matrix_exact_matches_independent_brute_force_with_negative_scores_and_ties():
    vectors=np.array([[1,0],[0,1],[-1,0],[0,-1]],dtype=np.float32)
    ids=tuple(item(i) for i in range(1,5))
    queries=np.array([[1,0],[0,1]],dtype=np.float32)
    index=ExactIndex(ids,vectors,backend='matrix')
    output=index.search(queries,20,batch_size=1)
    # Sorted by hand: 1, then tied 2/4, then negative 3.
    assert [a for a,s in output[0]]==[item(1),item(2),item(4),item(3)]
    assert [s for a,s in output[0]]==[1,0,0,-1]
    assert [a for a,s in output[1]]==[item(2),item(1),item(3),item(4)]
    with pytest.raises(ValueError):index.search(queries,0)
    with pytest.raises(ValueError):index.search(queries*2,2)


def test_faiss_vs_matrix_and_tie_boundary():
    # FAISS is a pinned R4 dependency; do not skip its correctness check.
    rng=np.random.default_rng(42)
    vectors=rng.normal(size=(30,8)).astype(np.float32)
    vectors/=np.linalg.norm(vectors,axis=1,keepdims=True)
    queries=vectors[[2,8,10]]
    ids=tuple(item(i) for i in range(1,31))
    a=ExactIndex(ids,vectors,backend='matrix').search(queries,7)
    b=ExactIndex(ids,vectors,backend='faiss').search(queries,7)
    assert [[x for x,s in row] for row in a]==[[x for x,s in row] for row in b]
    np.testing.assert_allclose([[s for x,s in row] for row in a],[[s for x,s in row] for row in b],atol=1e-6)
    tied=np.tile(np.array([[1.,0.]],dtype=np.float32),(8,1))
    tiedids=ids[:8]
    for backend in ['matrix','faiss']:
        out=ExactIndex(tiedids,tied,backend=backend).search(tied[:1],3)
        assert [a for a,s in out[0]]==list(tiedids[:3])


def test_eligibility_original_ids_cold_start_and_model_change(source_factory,tmp_path):
    inputs=build_dataset(9,source=source_factory([(8,1,1,.1),(8,1,2,.1),(8,2,2,.1),(9,99,99,.1)]),subset=False)
    seed_everything(42,1)
    model=TwoTower(3,3,8,8,4)
    retriever=NeuralRetriever(model,inputs)
    out=retriever.recommend([user(1),user(99)],200)
    assert [c.article_id for c in out[user(99)]]==[item(2),item(1)]
    assert all(set(c.article_id for c in row)==set(inputs.eligible_articles) for row in out.values())
    assert item(99) not in retriever.index.article_ids
    with torch.no_grad():model.item_tower.id_embedding.weight.add_(.1)
    with pytest.raises(ValueError,match='changed'):
        retriever.recommend([user(1)],2)
    with pytest.raises(ValueError,match='changed'):
        retriever.save_vectors(tmp_path/'stale.npz')


def test_combination_has_exact_budget_and_order():
    classical=[Candidate(item(i),1) for i in range(1,7)]
    neural=[Candidate(item(i),2) for i in range(2,9)]
    out=combine_candidates(classical,neural,4)
    assert [c.article_id for c in out]==[item(1),item(2),item(3),item(4)]
    assert len(set(c.article_id for c in out))==4
    assert len(combine_candidates(classical,neural,20))==8


def test_empty_catalogue_and_bad_inputs():
    empty=ExactIndex((),np.empty((0,3),dtype=np.float32),backend='matrix')
    assert empty.search(np.array([[1,0,0]],dtype=np.float32),12)==[[]]
    with pytest.raises(ValueError):ExactIndex(('01','01'),np.eye(2))
    with pytest.raises(ValueError):ExactIndex(('01',),np.array([[0.,0.]]))


def test_exact_matrix_fallback_when_faiss_unavailable(monkeypatch):
    import recsys.retrieval as module
    real_find=module.importlib.util.find_spec
    monkeypatch.setattr(module.importlib.util,'find_spec',lambda name:None if name=='faiss' else real_find(name))
    vectors=np.eye(2,dtype=np.float32)
    index=ExactIndex((item(1),item(2)),vectors,backend='auto')
    assert index.backend=='matrix'
    assert index.search(vectors[:1],1)[0][0][0]==item(1)
    with pytest.raises(RuntimeError,match='unavailable'):
        ExactIndex((item(1),item(2)),vectors,backend='faiss')
