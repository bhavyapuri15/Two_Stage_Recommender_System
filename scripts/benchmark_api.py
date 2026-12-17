"""Reproducible localhost HTTP workload; saved predictions only, no outcome reads."""
import argparse
import asyncio
from datetime import datetime
from importlib.metadata import version
import hashlib
import json
import os
from pathlib import Path
import platform
import socket
import subprocess
import sys
import time
import tomllib
from urllib.parse import urlparse
from zoneinfo import ZoneInfo

import httpx2
import numpy as np

from recsys.runlog import log_run
from recsys.serving import RecommendationService,file_hash

ROOT=Path(__file__).resolve().parents[1]


def distribution_ms(values):
    a=np.asarray(values,dtype=float)
    return {'requests':len(a),'mean':float(a.mean()),'p50':float(np.quantile(a,.50)),
            'p95':float(np.quantile(a,.95)),'p99':float(np.quantile(a,.99)),'min':float(a.min()),'max':float(a.max())}


def process_rss(pid):
    if pid is None:return None
    result=subprocess.run(['ps','-o','rss=','-p',str(pid)],capture_output=True,text=True)
    return int(result.stdout.strip())*1024 if result.returncode==0 and result.stdout.strip().isdigit() else None


def validate_config(config):
    for name in ('warmup_requests','single_requests','single_concurrency','batch_requests','batch_concurrency','batch_size','k','query_sample','startup_timeout_seconds'):
        if type(config[name]) is not int or config[name]<1:raise ValueError(f'Invalid benchmark setting: {name}')
    if config['batch_size']>100 or config['k']>200 or not 0<config['known_fraction']<1:raise ValueError('Invalid workload bounds')


def queries(model,config):
    rng=np.random.default_rng(config['seed'])
    keys=sorted(model._prefixes)
    take=min(config['query_sample'],len(keys))
    known=[keys[int(i)] for i in rng.choice(len(keys),take,replace=False)]
    if len(known)<config['batch_size']:raise ValueError('Use a real bundle with enough known queries for this benchmark')
    cold=[];i=0
    while len(cold)<config['query_sample']:
        u=hashlib.sha256(f'R8-cold-query:{config["seed"]}:{i}'.encode()).hexdigest();i+=1
        if u not in model._prefixes:cold.append(u)
    sequence=[]
    for i in range(config['single_requests']):
        pool=known if i<int(config['single_requests']*config['known_fraction']) else cold
        sequence.append(pool[int(rng.integers(len(pool)))])
    rng.shuffle(sequence)
    batches=[]
    n_known=int(config['batch_size']*config['known_fraction'])
    for _ in range(config['batch_requests']):
        batch=[known[int(i)] for i in rng.choice(len(known),n_known,replace=False)]
        batch += [cold[int(i)] for i in rng.choice(len(cold),config['batch_size']-n_known,replace=False)]
        rng.shuffle(batch);batches.append(batch)
    return sequence,batches


async def workload(url,model,config,sequence,batches):
    raw={};summary={}
    limits=httpx2.Limits(max_connections=max(config['single_concurrency'],config['batch_concurrency']),max_keepalive_connections=max(config['single_concurrency'],config['batch_concurrency']))
    async with httpx2.AsyncClient(base_url=url,timeout=20.,limits=limits,trust_env=False) as client:
        for i in range(config['warmup_requests']):
            response=await client.get('/recommend/'+sequence[i%len(sequence)],params={'k':config['k']});response.raise_for_status()
        async def run(name,items,concurrency):
            semaphore=asyncio.Semaphore(concurrency);latencies=[];processing=[]
            async def one(query):
                async with semaphore:
                    tick=time.perf_counter()
                    response=await client.get('/recommend/'+query,params={'k':config['k']}) if name=='single' else await client.post('/recommend/batch',json={'customer_ids':query,'k':config['k']})
                    response.raise_for_status();body=response.json();elapsed=(time.perf_counter()-tick)*1000
                    rows=[body] if name=='single' else body['results']
                    ids=[query] if name=='single' else query
                    expected=model.recommend(ids,config['k'])
                    if len(rows)!=len(expected):raise AssertionError('Benchmark response batch size differs')
                    for actual,wanted in zip(rows,expected):
                        if actual['customer_id']!=wanted.customer_id or actual['article_ids']!=wanted.article_ids or actual['model_version']!=wanted.model_version or actual['fallback_used']!=wanted.fallback_used:
                            raise AssertionError('HTTP/offline recommendation parity failed')
                    latencies.append(elapsed);processing.append(body['processing_time_ms'])
            tick=time.perf_counter();await asyncio.gather(*(one(q) for q in items));seconds=time.perf_counter()-tick
            raw[name]={'http_ms':latencies,'reported_processing_ms':processing}
            summary[name]={'latency_ms':distribution_ms(latencies),'reported_processing_ms':distribution_ms(processing),
                'wall_seconds':seconds,'requests_per_second':len(items)/seconds,'concurrency':concurrency,
                'batch_size':1 if name=='single' else config['batch_size'],
                'customer_recommendations_per_second':len(items)*(1 if name=='single' else config['batch_size'])/seconds,
                'successful_requests':len(latencies),'errors':0}
        await run('single',sequence,config['single_concurrency'])
        # Warm the batch route/serializer before its separate measured workload.
        response=await client.post('/recommend/batch',json={'customer_ids':batches[0],'k':config['k']});response.raise_for_status()
        await run('batch',batches,config['batch_concurrency'])
    return summary,raw


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('--config',type=Path,default=ROOT/'configs/benchmark.toml')
    parser.add_argument('--artifact-dir',type=Path,default=ROOT/'outputs/r8/serving-bundle')
    parser.add_argument('--base-url',help='Existing localhost server; process startup/RSS are not measured')
    args=parser.parse_args();cfg=tomllib.loads(args.config.read_text());validate_config(cfg)
    if args.base_url and (urlparse(args.base_url).hostname not in ('127.0.0.1','localhost') or urlparse(args.base_url).scheme!='http'):
        raise ValueError('Benchmark only a local HTTP server')
    stamp=datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y%m%d-%H%M%S-%f')
    folder=ROOT/'outputs/r8/benchmarks'/stamp;folder.mkdir(parents=True)
    model=RecommendationService.load(args.artifact_dir);sequence,batches=queries(model,cfg)
    process=None;log=None;ready_seconds=None;health=None
    try:
        if args.base_url:url=args.base_url.rstrip('/')
        else:
            with socket.socket() as s:s.bind(('127.0.0.1',0));port=s.getsockname()[1]
            url=f'http://127.0.0.1:{port}';log=(folder/'server.jsonl').open('w')
            env={**os.environ,'HM_ARTIFACT_DIR':str(args.artifact_dir.resolve())}
            tick=time.perf_counter()
            process=subprocess.Popen([sys.executable,'-m','uvicorn','recsys.api:app','--host','127.0.0.1','--port',str(port),'--workers','1','--no-access-log'],cwd=ROOT,env=env,stdout=log,stderr=log)
        deadline=time.perf_counter()+cfg['startup_timeout_seconds']
        with httpx2.Client(base_url=url,timeout=1,trust_env=False) as client:
            while time.perf_counter()<deadline:
                if process is not None and process.poll() is not None:raise RuntimeError('Uvicorn failed startup; inspect ignored server log')
                try:
                    response=client.get('/health')
                    if response.status_code==200:
                        health=response.json();break
                except httpx2.HTTPError:pass
                time.sleep(.05)
            else:raise RuntimeError('API readiness timeout')
        if process is not None:ready_seconds=time.perf_counter()-tick
        if health['model_version']!=model.manifest['model_version']:raise ValueError('HTTP server artifact differs from local benchmark reference')
        rss_ready=process_rss(process.pid if process else None)
        summary,raw=asyncio.run(workload(url,model,cfg,sequence,batches))
        rss_after=process_rss(process.pid if process else None)
        phases={}
        for query in sequence:
            row=model.recommend([query],cfg['k'])[0]
            for key,value in row.phase_timings_ms.items():phases.setdefault(key,[]).append(value)
        brand=subprocess.run(['sysctl','-n','machdep.cpu.brand_string'],text=True,capture_output=True) if sys.platform=='darwin' else None
        report={'config':cfg,'artifact_role':model.manifest['artifact_role'],'model_version':model.manifest['model_version'],
            'candidate_budget':model.manifest['candidate_budget'],'artifact_manifest_sha256':file_hash(args.artifact_dir/'manifest.json'),
            'hardware':{'platform':platform.platform(),'machine':platform.machine(),'cpu':brand.stdout.strip() if brand and brand.returncode==0 else platform.processor(),'logical_cpus':os.cpu_count()},
            'versions':{n:version(n) for n in ('fastapi','pydantic','uvicorn','httpx2','numpy','pandas','pyarrow')},
            'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
            'source_sha256':{str(p.relative_to(ROOT)):file_hash(p) for p in [ROOT/'src/recsys/api.py',ROOT/'src/recsys/serving.py',ROOT/'src/recsys/final_system.py',Path(__file__)]},
            'server_mode':'existing_localhost' if args.base_url else 'spawned_host_uvicorn',
            'process_start_to_ready_seconds':ready_seconds,'server_artifact_load_seconds':health['artifact_load_seconds'],
            'rss_ready_bytes':rss_ready,'rss_after_workload_bytes':rss_after,'workloads':summary,
            'direct_model_phase_ms':{k:distribution_ms(v) for k,v in phases.items()},
            'measurement_scope':'Local closed-loop HTTP including response transfer and client JSON decode; client slot wait excluded. Warmed connections. One Uvicorn worker. Direct phases exclude HTTP/validation/serialization; unused feature generation and learned ranking are zero.',
            'limitations':'Small local workload; not production capacity, network SLA or online recommendation-quality evidence. Exact serialization cost is not isolated.'}
        (folder/'results.json').write_text(json.dumps(report,indent=2,allow_nan=False))
        (folder/'latencies.json').write_text(json.dumps(raw))
        log_run(ROOT,'R8 actual localhost API benchmark',cfg,report,'Measured frozen artifact only; no W12 outcomes; local closed-loop results are not production claims.')
        print(json.dumps(report,indent=2));print('Saved',folder/'results.json')
    finally:
        if process is not None:
            process.terminate()
            try:process.wait(timeout=10)
            except subprocess.TimeoutExpired:process.kill();process.wait()
        if log is not None:log.close()

if __name__=='__main__':main()
