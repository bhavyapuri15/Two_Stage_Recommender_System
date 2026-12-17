import json
import logging
from pathlib import Path

from fastapi.testclient import TestClient
import pyarrow as pa
import pyarrow.parquet as pq
import pytest

from conftest import user,item
from recsys.api import create_app
from recsys.final_system import expand_predictions,file_hash
from recsys.serving import ArtifactError,RecommendationService,model_version
from recsys.serving_artifacts import export_demo


@pytest.fixture
def bundle(tmp_path):
    path=tmp_path/'bundle';export_demo(Path('configs/final.yaml'),path);return path


def update_hash(bundle,name):
    p=bundle/'manifest.json';m=json.loads(p.read_text());m['files'][name]=file_hash(bundle/name)
    m['model_version']=model_version(m['artifact_role'],m['files']);p.write_text(json.dumps(m))


def test_lifecycle_health_info_and_openapi_load_once(bundle,monkeypatch):
    original=RecommendationService.load;calls=[]
    monkeypatch.setattr(RecommendationService,'load',lambda p:calls.append(p) or original(p))
    app=create_app(bundle)
    with TestClient(app) as client:
        for _ in range(3):assert client.get('/health').json()['model_ready'] is True
        info=client.get('/model-info').json()
        assert info['artifact_role']=='synthetic_demo' and info['embedding_dimension'] is None
        assert info['candidate_budget']==200 and info['feature_schema']==[]
        assert client.get('/docs').status_code==200
        spec=client.get('/openapi.json').json()
        assert set(spec['paths'])=={'/health','/model-info','/recommend/{customer_id}','/recommend/batch'}
        assert len(calls)==1
    assert app.state.service is None
    with TestClient(create_app(bundle)) as client:assert client.get('/health').status_code==200
    assert len(calls)==2


def test_personalized_cold_topk_schema_and_offline_parity(bundle):
    service=RecommendationService.load(bundle)
    expected=expand_predictions(service._prefixes,service._fallback,[user(1),user(99)],200)
    with TestClient(create_app(bundle)) as client:
        for k in (1,12,100,200):
            known=client.get(f'/recommend/{user(1)}',params={'k':k})
            assert known.status_code==200;body=known.json()
            assert body['article_ids']==expected[user(1)][:k]
            assert body['number_returned']==k and len(set(body['article_ids']))==k
            assert set(body['article_ids'])<=service._eligible
            assert body['article_ids'][0]==item(10)  # Preserve exact offline order/leading zeros.
            assert body['ranking_scores'] is None and body['processing_time_ms']>=0
            assert body['personalized'] is True and body['fallback_used']==(k>2)
            assert 'phase_timings_ms' not in body
            cold=client.get(f'/recommend/{user(99)}',params={'k':k}).json()
            assert cold['article_ids']==expected[user(99)][:k] and cold['fallback_used'] is True and not cold['personalized']
        first=client.get(f'/recommend/{user(1)}').json()['article_ids']
        for _ in range(3):assert client.get(f'/recommend/{user(1)}').json()['article_ids']==first
        batch=client.post('/recommend/batch',json={'customer_ids':[user(1),user(99)],'k':100})
        assert batch.status_code==200 and len(batch.json()['results'])==2
        assert batch.json()['results'][0]['article_ids']==expected[user(1)][:100]
        assert batch.json()['results'][1]['article_ids']==expected[user(99)][:100]
        assert client.post('/recommend/batch',json={'customer_ids':[user(i) for i in range(100)]}).status_code==200


@pytest.mark.parametrize('query',['0','201','-1','1.5','true','hello'])
def test_invalid_k(bundle,query):
    with TestClient(create_app(bundle)) as client:assert client.get(f'/recommend/{user(1)}?k={query}').status_code==422


@pytest.mark.parametrize('identifier',['abc','F'*64,'g'*64,'1'*65])
def test_invalid_customer_id(bundle,identifier):
    with TestClient(create_app(bundle)) as client:assert client.get(f'/recommend/{identifier}').status_code==422


@pytest.mark.parametrize('body',[{'customer_ids':[]},{'customer_ids':[user(1)]*2},{'customer_ids':[user(i) for i in range(101)]},
    {'customer_ids':[1]},{'customer_ids':['bad']},{'customer_ids':[user(1)],'k':True},
    {'customer_ids':[user(1)],'k':201},{'customer_ids':[user(1)],'future_labels':[1]}])
def test_invalid_batch(bundle,body):
    with TestClient(create_app(bundle)) as client:assert client.post('/recommend/batch',json=body).status_code==422


def test_missing_corrupt_and_schema_artifacts_fail_startup(bundle,tmp_path):
    with pytest.raises(ArtifactError):
        with TestClient(create_app(tmp_path/'missing')):pass
    (bundle/'personal.parquet').write_bytes(b'changed')
    with pytest.raises(ArtifactError,match='checksum'):
        with TestClient(create_app(bundle)):pass


@pytest.mark.parametrize('kind',['feature','duplicate','ineligible','customer','fallback','version','provenance'])
def test_incompatible_artifacts_fail_even_with_updated_checksums(bundle,kind):
    p=bundle/'manifest.json';m=json.loads(p.read_text())
    if kind=='feature':m['feature_schema']=['future_price'];p.write_text(json.dumps(m))
    elif kind=='version':m['model_version']='wrong';p.write_text(json.dumps(m))
    elif kind=='provenance':m['artifact_role']='frozen_final';m['model_version']=model_version('frozen_final',m['files']);p.write_text(json.dumps(m))
    elif kind=='fallback':
        (bundle/'fallback.json').write_text(json.dumps({'articles':[item(1)]*200}));update_hash(bundle,'fallback.json')
    else:
        table=pq.read_table(bundle/'personal.parquet').to_pydict()
        if kind=='duplicate':table['prefix_articles'][0]=[item(1)]*2
        if kind=='ineligible':table['prefix_articles'][0]=[item(999)]
        if kind=='customer':table['customer_id'][0]='not-an-id'
        pq.write_table(pa.table(table),bundle/'personal.parquet');update_hash(bundle,'personal.parquet')
    with pytest.raises(ArtifactError):RecommendationService.load(bundle)


def test_request_logging_has_no_customer_ids_and_inference_has_no_dataset_io(bundle,monkeypatch,caplog):
    import recsys.folds as folds
    import recsys.final_system as final
    import recsys.data as data
    def forbidden(*args,**kwargs):raise AssertionError('Request attempted data or outcome access')
    for module,names in [(folds,('build_dataset','load_ground_truth')),(final,('final_history','_holdout_truth')),
                          (data,('load_development','iter_development'))]:
        for name in names:monkeypatch.setattr(module,name,forbidden)
    with caplog.at_level(logging.INFO,logger='recsys.api'):
        with TestClient(create_app(bundle)) as client:
            assert client.get(f'/recommend/{user(1)}').status_code==200
            assert client.post('/recommend/batch',json={'customer_ids':[user(1),user(2)]}).status_code==200
    records=[json.loads(r.message) for r in caplog.records if r.name=='recsys.api']
    assert any(r.get('route')=='/recommend/{customer_id}' for r in records)
    assert all(user(1) not in json.dumps(r) and user(2) not in json.dumps(r) for r in records)
    assert all(r.get('model_version') for r in records)


def test_not_ready_health_and_errors_are_safe(bundle,monkeypatch):
    app=create_app(bundle)
    # Outside lifespan startup there is deliberately no loaded model.
    client=TestClient(app)
    assert client.get('/health').status_code==503
    assert client.get('/model-info').status_code==503
    with TestClient(app,raise_server_exceptions=False) as client:
        monkeypatch.setattr(app.state.service,'recommend',lambda *args:1/0)
        response=client.get(f'/recommend/{user(1)}')
        assert response.status_code==500 and response.json()=={'detail':'Recommendation request failed'}


def test_explicit_history_rebuild_requires_exact_history_and_reads_no_labels(tmp_path,source_factory,monkeypatch):
    import hashlib
    import recsys.serving_artifacts as artifacts
    from recsys.folds import build_dataset
    source=source_factory([(1,1,1,.1),(2,2,2,.2),(8,1,2,.3),(12,1,999,99.)])
    inputs=build_dataset(9,source=source,subset=False)
    repo=tmp_path/'repo';(repo/'configs').mkdir(parents=True)
    (repo/'configs/final.yaml').write_bytes(Path('configs/final.yaml').read_bytes())
    root=repo/'data/processed/r1';root.mkdir(parents=True);(root/'manifest.json').write_text('{}')
    monkeypatch.setattr(artifacts,'final_history',lambda *args:inputs)
    wrong=tmp_path/'wrong'
    with pytest.raises(ValueError,match='history differs'):artifacts.export_history_rebuild(repo,wrong,'0'*64)
    assert not wrong.exists()
    expected=hashlib.sha256(__import__('pandas').util.hash_pandas_object(inputs.history,index=False).values.tobytes()).hexdigest()
    output=tmp_path/'rebuilt';meta=artifacts.export_history_rebuild(repo,output,expected)
    assert meta['artifact_role']=='historical_rebuild'
    model=RecommendationService.load(output)
    assert model.recommend([user(1)],1)[0].article_ids==[item(2)]
    assert not any(12 in weeks for weeks in source.calls)
