"""Train independent R4 development folds and compare exact, equal-budget retrieval."""
import argparse
from datetime import datetime
import gc
from importlib.metadata import version
import json
from pathlib import Path
import resource
import subprocess
import sys
import time
import tomllib
from zoneinfo import ZoneInfo

import numpy as np
import pandas as pd
import torch
from torch.utils.data import DataLoader

from recsys.baselines import BaselineSuite
from recsys.candidate_export import export_candidates
from recsys.retrieval_analysis import add_popularity_metrics
from recsys.sampling import ArticleSampling
from recsys.folds import build_dataset, evaluation_population, load_ground_truth
from recsys.metrics import evaluate_rankings, mean_average_precision_at_k, paired_bootstrap_ci, long_tail_articles, long_tail_recall_at_k, catalogue_coverage
from recsys.retrieval import NeuralRetriever, combine_candidates, model_fingerprint
from recsys.runlog import log_run
from recsys.training import overfit_diagnostic, train_epoch, validate_training_config
from recsys.two_tower import PurchaseDataset, TwoTower, history_identity, load_checkpoint, save_checkpoint, seed_everything

ROOT = Path(__file__).resolve().parents[1]


def ids(candidates):
    return {u:[c.article_id for c in row] for u,row in candidates.items()}


def evaluate(inputs, labels, population, pools, config):
    popularity = dict(zip(inputs.article_popularity['article_id'], inputs.article_popularity['transactions']))
    result = evaluate_rankings(labels.articles_by_customer,pools[12],eligible_articles=inputs.eligible_articles,
        candidates=pools[200],historical_popularity=popularity,head_fraction=config['head_fraction'])
    hundred = evaluate_rankings(labels.articles_by_customer,pools[12],eligible_articles=inputs.eligible_articles,
        candidates=pools[100],candidate_ks=(100,))
    for key in ('candidate_recall@100','candidate_recall_ceiling@12|100'):
        result.aggregate[key] = hundred.aggregate[key]
        result.per_user[key] = hundred.per_user[key]
    analysis = None
    if config.get('head_tail_analysis',False):
        analysis = add_popularity_metrics(result.per_user,result.aggregate,popularity,
                                         labels.articles_by_customer,pools,config['head_fraction'])
    else:
        tail = long_tail_articles(popularity,config['head_fraction'])
        result.per_user['long_tail_recall@200'] = [long_tail_recall_at_k(labels.articles_by_customer[u],pools[200][u],tail,200) for u in result.per_user.index]
        tail_mean = result.per_user['long_tail_recall@200'].mean()
        result.aggregate['long_tail_recall@200'] = float(tail_mean) if pd.notna(tail_mean) else None
    for budget in (100,200):
        result.aggregate[f'coverage@{budget}'] = catalogue_coverage(pools[budget],inputs.eligible_articles,budget)
    segments = {}
    for name, mask in [('cold_start',population['cold_start']),('returning',~population['cold_start'])]:
        selected = result.per_user.loc[population.loc[mask,'customer_id']]
        segments[name] = {'users':len(selected), **{c:float(v) if pd.notna(v) else None for c,v in selected.mean().items()}}
    return {'aggregate':result.aggregate,'segments':segments,'validity':result.diagnostics,'popularity_analysis':analysis}, result.per_user


def run_fold(config, week, output):
    started = time.perf_counter()
    seed_everything(config['seed'],config['threads'])
    inputs = build_dataset(week,root=ROOT/config['prepared_dir'],subset=config['subset'])
    labels = load_ground_truth(week,root=ROOT/config['prepared_dir'],subset=config['subset'])
    population = evaluation_population(inputs,labels)
    users = list(labels.customers)
    folder = output/f'W{week}'; folder.mkdir()
    dataset = PurchaseDataset(inputs)
    sampling = None
    sampling_summary = None
    if 'logq_correction' in config:
        fitted = ArticleSampling.fit(dataset.pairs[:,1],inputs.article_map.ids)
        fitted.save(folder/'sampling.npz',history_identity(inputs))
        sampling_summary = fitted.summary()
        sampling = fitted.to(config['device']) if config['logq_correction'] else None
    pairs_sha256 = __import__('hashlib').sha256(dataset.pairs.numpy().tobytes()).hexdigest()
    generator = torch.Generator().manual_seed(config['seed'])
    loader = DataLoader(dataset,batch_size=config['batch_size'],shuffle=True,drop_last=False,num_workers=0,generator=generator)
    model = TwoTower(len(inputs.customer_map.ids)+1,len(inputs.article_map.ids)+1,
        config['id_dim'],config['hidden_dim'],config['embedding_dim']).to(config['device'])
    initial_weights_sha256 = model_fingerprint(model)
    optimizer = torch.optim.AdamW(model.parameters(),lr=config['learning_rate'],weight_decay=config['weight_decay'])
    records, best = [], -1.
    parameters = sum(p.numel() for p in model.parameters())
    print(f'W{week}: {len(dataset):,} positives, {parameters:,} parameters, {len(users):,} evaluation users',flush=True)
    for epoch in range(1,config['epochs']+1):
        record = {'epoch':epoch,**train_epoch(model,loader,optimizer,temperature=config['temperature'],device=config['device'],
            sampling=sampling,audit_order=config.get('audit_batch_order',False))}
        tick = time.perf_counter()
        retriever = NeuralRetriever(model,inputs,backend=config['retrieval_backend'],batch_size=config['query_batch_size'])
        prediction = ids(retriever.recommend(users,200))
        result = evaluate_rankings(labels.articles_by_customer,{u:r[:12] for u,r in prediction.items()},
            eligible_articles=inputs.eligible_articles,candidates=prediction)
        score = result.aggregate['candidate_recall@200']
        record.update(candidate_recall_200=score,retrieval_seconds=time.perf_counter()-tick)
        if score > best:  # Strict comparison retains earliest epoch on exact ties.
            best = score
            save_checkpoint(folder/'best.pt',model,inputs,epoch=epoch,optimizer=optimizer,config=config)
        records.append(record)
        (folder/'epochs.json').write_text(json.dumps(records,indent=2,allow_nan=False))
        print(f'  epoch {epoch}: loss={record["loss"]:.5f} CR200={score:.6f} train={record["train_seconds"]:.1f}s retrieval={record["retrieval_seconds"]:.1f}s',flush=True)
        del retriever,prediction,result
    del model,optimizer,loader,dataset
    gc.collect()
    model,payload = load_checkpoint(folder/'best.pt',inputs)
    tick = time.perf_counter()
    retriever = NeuralRetriever(model,inputs,backend=config['retrieval_backend'],batch_size=config['query_batch_size'])
    neural = retriever.recommend(users,200)
    neural_seconds = time.perf_counter()-tick
    retriever.save_vectors(folder/'article-vectors.npz')
    classical_config = tomllib.loads((ROOT/config['classical_config']).read_text())
    suite = BaselineSuite(inputs,classical_config['profiles'][config['classical_profile']])
    models, scores, pools_by_model = {}, {}, {}
    for name in ('recent','repeat','hybrid','neural','combined'):
        tick = time.perf_counter()
        pools = {}
        for k in (12,100,200):
            if name == 'neural':
                candidates = {u:neural[u][:k] for u in users}
            elif name == 'combined':
                # Each budget has its own classical hybrid quotas; never truncate its K200 pool.
                classical = suite.recommend('hybrid',users,k,with_provenance=False)
                candidates = {u:combine_candidates(classical[u],neural[u],k) for u in users}
            else:
                candidates = suite.recommend(name,users,k,with_provenance=False)
            pools[k] = ids(candidates)
        seconds = time.perf_counter()-tick
        metrics,frame = evaluate(inputs,labels,population,pools,config)
        metrics['recommend_seconds'] = neural_seconds if name == 'neural' else seconds
        if name == 'combined':
            metrics['recommend_seconds'] += neural_seconds  # Both sources are needed.
        rng = np.random.default_rng(config['seed']).permutation(len(users))
        shuffled = {u:labels.articles_by_customer[users[int(rng[i])]] for i,u in enumerate(users)}
        metrics['shuffle_map@12'] = mean_average_precision_at_k(shuffled,pools[12],12)
        models[name],scores[name],pools_by_model[name] = metrics,frame,pools[200]
        frame.to_parquet(folder/f'{name}-scores.parquet')
        print(f'  {name}: MAP={metrics["aggregate"]["map@12"]:.6f} CR200={metrics["aggregate"]["candidate_recall@200"]:.6f}',flush=True)
    paired = {}
    if config.get('baseline_bootstrap',True):
        for new,old in [('neural','recent'),('neural','repeat'),('neural','hybrid'),('combined','hybrid'),('combined','recent'),('combined','neural')]:
            paired[f'{new}_minus_{old}'] = {metric:paired_bootstrap_ci(scores[old][metric].to_dict(),scores[new][metric].to_dict(),
                iterations=config['bootstrap_iterations'],confidence=config['confidence'],seed=config['seed'])
                for metric in ('ap@12','candidate_recall@100','candidate_recall@200')}
    union = float(np.mean([len((set(pools_by_model['hybrid'][u])|set(pools_by_model['neural'][u])) & labels.articles_by_customer[u])/len(labels.articles_by_customer[u]) for u in users]))
    export_rows = None
    export_seconds = None
    if config.get('candidate_export',False):
        tick = time.perf_counter()
        export_rows = export_candidates(folder,retriever,suite,users,logq_correction=config.get('logq_correction',False))
        export_seconds = time.perf_counter()-tick
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    report = {'label_week':week,'cutoff':str(inputs.cutoff),'history_records':len(inputs.history),
        'historical_customers':len(inputs.customer_map.ids),'eligible_articles':len(inputs.eligible_articles),'evaluation_users':len(users),
        'cold_start_users':int(population['cold_start'].sum()),'parameters':parameters,'selected_epoch':payload['epoch'],
        'epochs':records,'models':models,'paired':paired,'oracle_union_recall_200_plus_200':union,
        'identity':{k:v for k,v in history_identity(inputs).items() if k not in ('customer_ids','article_ids')},
        'sampling':sampling_summary,'initial_weights_sha256':initial_weights_sha256,'training_pairs_sha256':pairs_sha256,
        'candidate_export_rows':export_rows,'candidate_export_seconds':export_seconds,
        'classical_fit_seconds':suite.fit_seconds,'elapsed_seconds':time.perf_counter()-started,
        'process_peak_rss_bytes':int(peak if sys.platform=='darwin' else peak*1024)}
    (folder/'summary.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config',type=Path,default=ROOT/'configs/two_tower.toml')
    args = parser.parse_args()
    config = tomllib.loads(args.config.read_text()); validate_training_config(config)
    if config['device']=='cuda' and not torch.cuda.is_available():
        raise RuntimeError('CUDA requested but unavailable; select cpu explicitly')
    if config['device']=='cuda':
        import os
        os.environ.setdefault('CUBLAS_WORKSPACE_CONFIG',':4096:8')
    stamp = datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y%m%d-%H%M%S-%f')
    output = ROOT/config['output_dir']/stamp; output.mkdir(parents=True)
    report = {'config':config,'versions':{n:version(n) for n in ('torch','faiss-cpu','numpy','pandas')},
        'device':torch.cuda.get_device_name(0) if config['device']=='cuda' else 'cpu',
        'git_commit':subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),
        'source_sha256':{},'overfit':overfit_diagnostic(),'folds':[]}
    import hashlib
    for path in ['src/recsys/two_tower.py','src/recsys/training.py','src/recsys/retrieval.py','scripts/train_two_tower.py']:
        report['source_sha256'][path] = hashlib.sha256((ROOT/path).read_bytes()).hexdigest()
    log_run(ROOT,'R4 overfit-one-batch',config,report['overfit'],'Synthetic optimization check only; no generalization claim.')
    try:
        for week in config['label_weeks']:
            fold = run_fold(config,week,output); report['folds'].append(fold)
            (output/'results.json').write_text(json.dumps(report,indent=2,allow_nan=False))
            log_run(ROOT,f'R4 development W{week}',config,fold,'Reference configuration; select epoch by CR200; W12 remains sealed.')
            gc.collect()
    except Exception as exc:
        log_run(ROOT,'R4 failed experiment',config,{'error':type(exc).__name__,'completed_folds':len(report['folds']),'output_dir':str(output)},'Partial artifacts retained; failed run is not a completed experiment.')
        raise
    print('Saved',output/'results.json',flush=True)


if __name__ == '__main__':
    main()
