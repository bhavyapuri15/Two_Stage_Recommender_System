"""Verify real serving/offline parity and deployment properties without test labels."""
import argparse
import hashlib
import json
from pathlib import Path
import subprocess

from fastapi.testclient import TestClient
import pyarrow.parquet as pq

from recsys.api import create_app
from recsys.final_system import expand_predictions,file_hash
from recsys.runlog import log_run
from recsys.serving import RecommendationService

ROOT=Path(__file__).resolve().parents[1]


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--artifact-dir',type=Path,default=ROOT/'outputs/r8/serving-bundle')
    parser.add_argument('--docker-container');args=parser.parse_args()
    protected=[ROOT/p for p in ('configs/final.yaml','outputs/final-W12/holdout-ledger.json','outputs/final-W12/results.json','outputs/final-W12/predictions/manifest.json')]
    before={str(p.relative_to(ROOT)):file_hash(p) for p in protected}
    original=ROOT/'outputs/final-W12/predictions'
    table=pq.ParquetFile(original/'personal.parquet').read().slice(0,100)
    prefixes={r['customer_id']:r['prefix_articles'] for r in table.to_pylist()}
    users=list(prefixes)
    cold=hashlib.sha256(b'R8 actual serving parity cold query').hexdigest()
    if cold in prefixes:raise AssertionError('Synthetic cold fixture collided')
    users=users[:20]+[cold]
    fallback=json.loads((original/'fallback.json').read_text())['articles']
    model=RecommendationService.load(args.artifact_dir)
    checks=0
    with TestClient(create_app(args.artifact_dir)) as client:
        assert client.get('/health').status_code==200
        assert client.get('/model-info').json()['model_version']==model.manifest['model_version']
        for k in (12,100,200):
            expected=expand_predictions(prefixes,fallback,users,k)
            response=client.post('/recommend/batch',json={'customer_ids':users,'k':k});assert response.status_code==200
            for row in response.json()['results']:
                assert row['article_ids']==expected[row['customer_id']]
                assert len(row['article_ids'])==k and len(set(row['article_ids']))==k
                checks+=1
    docker=None
    if args.docker_container:
        container=json.loads(subprocess.check_output(['docker','inspect',args.docker_container],text=True))[0]
        image=json.loads(subprocess.check_output(['docker','image','inspect',container['Image']],text=True))[0]
        runtime=json.loads(subprocess.check_output(['docker','exec',args.docker_container,'python','-c',
            "import os,platform,importlib.util,json; print(json.dumps({'uid':os.getuid(),'platform':platform.platform(),'raw_data_in_image':os.path.exists('/app/data'),'torch_installed':importlib.util.find_spec('torch') is not None,'faiss_installed':importlib.util.find_spec('faiss') is not None,'lightgbm_installed':importlib.util.find_spec('lightgbm') is not None}))"],text=True))
        logs=subprocess.run(['docker','logs',args.docker_container],capture_output=True,text=True)
        no_ids=all(u not in logs.stdout+logs.stderr for u in users)
        assert runtime['uid']==10001 and not runtime['raw_data_in_image']
        assert not any(runtime[k] for k in ('torch_installed','faiss_installed','lightgbm_installed'))
        assert container['State']['Health']['Status']=='healthy' and container['HostConfig']['ReadonlyRootfs']
        assert all(not m['RW'] for m in container['Mounts'] if m['Destination']=='/artifacts')
        docker={'health':container['State']['Health']['Status'],'readonly_rootfs':container['HostConfig']['ReadonlyRootfs'],
            'artifact_mount_readonly':True,'image_id':container['Image'],'image_size_bytes':image['Size'],
            'architecture':image['Architecture'],'os':image['Os'],'runtime':runtime,'no_sample_customer_ids_in_server_logs':no_ids}
        assert no_ids
    after={str(p.relative_to(ROOT)):file_hash(p) for p in protected};assert before==after
    report={'model_version':model.manifest['model_version'],'artifact_role':model.manifest['artifact_role'],
        'original_prediction_parity_checks':checks,'query_count':len(users),'k_values':[12,100,200],
        'protected_holdout_hashes_unchanged':before,'docker':docker}
    output=ROOT/'outputs/r8/verification.json';output.write_text(json.dumps(report,indent=2))
    log_run(ROOT,'R8 actual frozen-artifact serving and Docker verification',{'artifact_dir':str(args.artifact_dir)},report,
        'Saved prediction/API parity and deployment properties verified; no holdout outcome access, refit or architecture change.')
    print(json.dumps(report,indent=2))

if __name__=='__main__':main()
