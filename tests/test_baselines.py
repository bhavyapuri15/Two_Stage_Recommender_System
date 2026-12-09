"""Hand-derived R3 examples; never inspect actual held-out outcomes."""
from copy import deepcopy
from pathlib import Path
import tomllib

import numpy as np
import pytest
from scipy import sparse

from conftest import item, user
from recsys.baselines import BaselineSuite, MODELS, binary_interactions, decay_weights, neighbour_graph, top_k
from recsys.folds import build_dataset


def settings():
    return tomllib.loads(Path('configs/baselines.toml').read_text())['profiles']['A']


def suite(source_factory, rows, **config):
    inputs = build_dataset(9, source=source_factory(rows), subset=False)
    return BaselineSuite(inputs, settings() | config)


def ids(result):
    return [c.article_id for c in result]


def test_popularity_windows_counts_ties_and_fallback(source_factory):
    model = suite(source_factory, [(8, 1, 2, .1), (8, 2, 1, .1), (7, 3, 3, .1)] * 2)
    assert model.global_lists['recent'] == ((0, 2.0), (1, 2.0))
    assert ids(model.recommend('recent', [user(9)], 12)[user(9)]) == [item(1), item(2), item(3)]
    assert model.recommend('recent', [user(9)], 1)[user(9)][0].score == 2
    other = suite(source_factory, [(7, 1, 3, .1)] * 5 + [(8, 1, 2, .1)], recent_days=14)
    assert other.global_lists['recent'][0][1] == 5


def test_half_life_and_cutoff_relative_decay(source_factory):
    np.testing.assert_allclose(decay_weights(np.array([0, 7, 14]), 7), [1, .5, .25], rtol=0, atol=0)
    model = suite(source_factory, [(8, 1, 2, .1), (7, 1, 1, .1)])
    assert model.global_lists['decayed'] == ((1, .5), (0, .25))
    assert ids(model.recommend('decayed', [user(1)], 2)[user(1)]) == [item(2), item(1)]


def test_repeat_recency_frequency_and_cold_start(source_factory):
    rows = [(8, 1, 2, .1), (7, 1, 1, .1), (7, 1, 1, .1), (8, 2, 3, .1)]
    recent = suite(source_factory, rows)
    assert ids(recent.recommend('repeat', [user(1)], 5)[user(1)]) == [item(2), item(1), item(3)]
    freq = suite(source_factory, rows, repeat_strategy='frequency')
    assert ids(freq.recommend('repeat', [user(1)], 2)[user(1)]) == [item(1), item(2)]
    assert ids(freq.recommend('repeat', [user(99)], 3)[user(99)]) == [item(1), item(2), item(3)]


def test_binary_matrix_and_hand_calculated_four_by_five_cosine():
    # A/B/C/D each occur for 2 users; E occurs for 1.
    expected = np.array([[1, 1, 0, 0, 0], [1, 0, 1, 0, 0],
                         [0, 1, 1, 1, 0], [0, 0, 0, 1, 1]], dtype=float)
    rows, cols = np.nonzero(expected)
    X = binary_interactions(np.r_[rows, 0], np.r_[cols, 0], (4, 5))
    np.testing.assert_array_equal(X.toarray(), expected)
    # C counts: A-B=A-C=B-C=B-D=C-D=D-E=1; A-D=A-E=B-E=C-E=0.
    C = np.array([[2,1,1,0,0], [1,2,1,1,0], [1,1,2,1,0], [0,1,1,2,1], [0,0,0,1,1]])
    np.testing.assert_array_equal((X.T @ X).toarray(), C)
    graph, report = neighbour_graph(X, cosine=True, neighbours=4, block_size=2, max_block_nnz=10)
    cosine = np.array([[0,.5,.5,0,0], [.5,0,.5,.5,0], [.5,.5,0,.5,0],
                       [0,.5,.5,0,1/np.sqrt(2)], [0,0,0,1/np.sqrt(2),0]])
    np.testing.assert_allclose(graph.toarray(), cosine, rtol=1e-15)
    assert graph[3].indices[0] == 4  # strongest D neighbour is E
    np.testing.assert_allclose((sparse.csr_matrix([[1,1,0,0,0]]) @ graph).toarray(), [[.5,.5,1,.5,0]])
    assert report['max_product_block_nnz'] <= 10


def test_zero_norm_and_self_exclusion_and_memory_guard():
    X = sparse.csr_matrix([[1., 0., 0.], [1., 1., 0.]])
    graph, _ = neighbour_graph(X, cosine=True, neighbours=2, block_size=1, max_block_nnz=3)
    assert graph[2].nnz == 0 and np.all(graph.diagonal() == 0)
    assert graph[0, 1] == pytest.approx(1/np.sqrt(2))
    with pytest.raises(ValueError, match='worst-case'):
        neighbour_graph(X, cosine=True, neighbours=2, block_size=2, max_block_nnz=3)


def test_weighted_cooccurrence_query_aggregation(source_factory):
    # A-B one user, A-C one user. u1's A is 7 days old, B 14 days old.
    model = suite(source_factory, [(8, 1, 1, .1), (7, 1, 2, .1),
                                   (8, 2, 1, .1), (8, 2, 3, .1)], neighbours=5)
    np.testing.assert_array_equal(model.graphs['cooccurrence'].toarray(), [[0,1,1],[1,0,0],[1,0,0]])
    score = dict(model._collaborative('cooccurrence', user(1), 3))
    assert score == {0: .25, 1: .5, 2: .5}
    assert score[2] == .5  # A's last-purchase decay times A-C count


def test_top_k_boundary_ties_deterministic():
    idx, values = top_k(np.array([8, 3, 1, 5]), np.array([2., 1., 1., 1.]), 3)
    assert idx.tolist() == [8, 1, 3] and values.tolist() == [2, 1, 1]
    idx2, _ = top_k(np.array([5, 1, 3, 8]), np.array([1., 1., 1., 2.]), 3)
    np.testing.assert_array_equal(idx, idx2)


def test_hybrid_priority_quotas_duplicate_provenance_and_length(source_factory):
    model = suite(source_factory, [(8, 1, a, .1) for a in range(1, 16)])
    # Supply controlled fitted source lists to isolate slot filling from CF scores.
    lists = {'repeat': ((0, 9.), (1, 8.)), 'cosine': ((0, .9), (2, .8), (3,.7), (4,.6), (5,.5)),
             'cooccurrence': ((2, 4.), (6, 3.), (7,2.)), 'decayed': ((8, 5.), (9,4.), (10,3.)), 'recent': ((11, 6.),)}
    model._sources = lambda user, limit: lists
    result = model.recommend('hybrid', [user(1)], 12)[user(1)]
    assert ids(result) == [item(i+1) for i in range(12)]
    assert result[0].score == 1 and result[-1].score == 1/12
    evidence = {e.source: (e.rank, e.score) for e in result[0].provenance}
    assert evidence['repeat'] == (1, 9.) and evidence['cosine'] == (1, .9)
    assert len(result) == len(set(ids(result))) == 12
    assert sum(model.quotas(17)) == 17
    cold = model.recommend('hybrid', [user(99)], 200)[user(99)]
    assert len(cold) == 15 and set(ids(cold)) == set(model.articles)


@pytest.mark.parametrize('k', [0, -1, True, '12', 1.5])
def test_invalid_k(source_factory, k):
    model = suite(source_factory, [(1,1,1,.1)])
    with pytest.raises(ValueError):
        model.recommend('recent', [user(1)], k)


@pytest.mark.parametrize('name', MODELS)
def test_shared_empty_unknown_unique_eligible_and_deterministic(source_factory, name):
    empty = suite(source_factory, [])
    assert empty.recommend(name, [user(99)], 200) == {user(99): []}
    model = suite(source_factory, [(8,1,1,.1), (8,2,2,.1), (8,1,2,.1)])
    a = model.recommend(name, [user(99), user(1)], 200)
    assert a == model.recommend(name, [user(99), user(1)], 200)
    for candidates in a.values():
        assert len(candidates) == 2 and len(set(ids(candidates))) == 2
        assert set(ids(candidates)) <= set(model.articles)


@pytest.mark.parametrize('patch', [{'recent_days': 0}, {'decay_half_life': 0}, {'neighbours': True},
    {'repeat_strategy': 'random'}, {'priority': ['repeat']}, {'quotas_12': [12,0,0,0,-1]}])
def test_invalid_configuration(source_factory, patch):
    with pytest.raises(ValueError):
        suite(source_factory, [(8,1,1,.1)], **patch)


def test_scoring_uses_actual_hybrid_k100_pool(source_factory):
    """K-specific quotas mean K=100 is not assumed to be the K=200 prefix."""
    import importlib.util
    from types import SimpleNamespace
    import pandas as pd
    from recsys.baselines import Candidate
    from recsys.folds import load_ground_truth, evaluation_population
    spec = importlib.util.spec_from_file_location('run_baselines', Path('scripts/run_baselines.py'))
    runner = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(runner)
    rows = [(8, 1, i, .1) for i in range(1, 301)] + [(9, 1, 250, .1)]
    source = source_factory(rows)
    inputs = build_dataset(9, source=source, subset=False)
    labels = load_ground_truth(9, source=source, subset=False)
    def recommend(model, users, k, with_provenance):
        items = range(201, 301) if k == 100 else range(1, k+1)
        return {u: [Candidate(item(i), 1.) for i in items] for u in users}
    fitted = SimpleNamespace(inputs=inputs, articles=inputs.eligible_articles, recommend=recommend)
    metrics, scores, hits = runner.score_model(fitted, 'hybrid', labels, evaluation_population(inputs, labels),
                                         {'shuffle_seed': 42, 'head_fraction': .1})
    assert scores.loc[user(1), 'candidate_recall@100'] == 1
    assert scores.loc[user(1), 'candidate_recall@200'] == 0
    assert scores.loc[user(1), 'candidate_recall_ceiling@12|100'] == 1
    assert metrics['aggregate']['map@12'] == 0
