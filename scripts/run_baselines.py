"""R3 development-only experiments, paired comparisons and reproducible artifacts."""
import argparse
from datetime import datetime
import gc
import hashlib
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

from recsys.baselines import BaselineSuite, MODELS, validate_config
from recsys.folds import build_dataset, load_ground_truth, evaluation_population
from recsys.metrics import evaluate_rankings, mean_average_precision_at_k, paired_bootstrap_ci
from recsys.runlog import log_run

ROOT = Path(__file__).resolve().parents[1]


def rss_bytes() -> int:
    peak = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    return int(peak if sys.platform == 'darwin' else peak * 1024)


def score_model(suite, model, labels, population, config):
    """Convert Candidate objects in small batches; retain only original ID lists."""
    started = time.perf_counter()
    users = list(labels.customers)
    predictions, candidate100, candidate200 = {}, {}, {}
    for start in range(0, len(users), 128):
        batch = users[start:start+128]
        long = suite.recommend(model, batch, 200, with_provenance=False)
        for u in batch:
            candidate200[u] = [c.article_id for c in long[u]]
        if model == 'hybrid':
            short = suite.recommend(model, batch, 12, with_provenance=False)
            medium = suite.recommend(model, batch, 100, with_provenance=False)
            for u in batch:
                predictions[u] = [c.article_id for c in short[u]]
                candidate100[u] = [c.article_id for c in medium[u]]
        else:
            for u in batch:
                predictions[u] = candidate200[u][:12]
                candidate100[u] = candidate200[u][:100]
    recommend_seconds = time.perf_counter() - started
    start = time.perf_counter()
    popularity = dict(zip(suite.inputs.article_popularity['article_id'], suite.inputs.article_popularity['transactions']))
    result = evaluate_rankings(labels.articles_by_customer, predictions, eligible_articles=suite.articles,
        candidates=candidate200, historical_popularity=popularity, head_fraction=config['head_fraction'])
    hundred = evaluate_rankings(labels.articles_by_customer, predictions, eligible_articles=suite.articles,
        candidates=candidate100, candidate_ks=(100,))
    for col in ('candidate_recall@100', 'candidate_recall_ceiling@12|100'):
        result.per_user[col] = hundred.per_user[col]
        result.aggregate[col] = hundred.aggregate[col]
    result.diagnostics['candidate_100'] = hundred.diagnostics['candidates']
    segments = {}
    for segment, mask in [('cold_start', population['cold_start']), ('returning', ~population['cold_start'])]:
        ids = population.loc[mask, 'customer_id'].tolist()
        subset = result.per_user.loc[ids]
        means = {col: float(value) if pd.notna(value) else None for col, value in subset.mean().items()}
        means['map@12'] = means.pop('ap@12')
        means['users'] = len(ids)
        means['long_tail_users'] = int(subset['long_tail_recall@12'].notna().sum())
        segments[segment] = means
    # Fixed predictions; only label sets are shuffled among these exact customers.
    order = np.random.default_rng(config['shuffle_seed']).permutation(len(users))
    shuffled = {u: labels.articles_by_customer[users[int(order[i])]] for i, u in enumerate(users)}
    shuffled_map = mean_average_precision_at_k(shuffled, predictions, 12)
    metrics = {'aggregate': result.aggregate, 'segments': segments, 'validity': result.diagnostics,
               'recommend_seconds': recommend_seconds, 'evaluate_seconds': time.perf_counter() - start,
               'shuffle_map@12': shuffled_map, 'shuffle_delta': shuffled_map - result.aggregate['map@12'],
               'process_peak_rss_bytes': rss_bytes()}
    relevant_hits = {u: frozenset(candidate200[u]) & labels.articles_by_customer[u] for u in users}
    return metrics, result.per_user, relevant_hits


def run_fold(config, profile_name, week, subset, output):
    start = time.perf_counter()
    inputs = build_dataset(week, root=ROOT/config['prepared_dir'], subset=subset)
    labels = load_ground_truth(week, root=ROOT/config['prepared_dir'], subset=subset)
    population = evaluation_population(inputs, labels)
    history_hash = hashlib.sha256(pd.util.hash_pandas_object(inputs.history, index=False).values.tobytes()).hexdigest()
    profile = config['profiles'][profile_name]
    artifact = {'cutoff': str(inputs.cutoff), 'subset': subset, 'profile': profile,
                'history_sha256': history_hash,
                'code_sha256': hashlib.sha256((ROOT/'src/recsys/baselines.py').read_bytes()).hexdigest()}
    key = hashlib.sha256(json.dumps(artifact, sort_keys=True).encode()).hexdigest()
    print(f'Fitting {profile_name} W{week} subset={subset} history={len(inputs.history):,}', flush=True)
    suite = BaselineSuite(inputs, profile)
    print(f'Fit {suite.fit_seconds:.2f}s; graphs {suite.graph_reports}', flush=True)
    fold = {'profile': profile_name, 'label_week': week, 'subset': subset, 'artifact_key': key,
            'fit_identity': artifact, 'history_records': len(inputs.history),
            'evaluation_users': len(population), 'eligible_articles': len(suite.articles),
            'cold_start_users': int(population['cold_start'].sum()),
            'fit_seconds': suite.fit_seconds, 'graphs': suite.graph_reports, 'models': {}}
    scores, relevant_hits = {}, {}
    folder = output / f'{"subset" if subset else "full"}-{profile_name}-W{week}'
    folder.mkdir()
    for model in MODELS:
        metrics, per_user, relevant_hits[model] = score_model(suite, model, labels, population, config)
        per_user.to_parquet(folder / f'{model}-scores.parquet')
        fold['models'][model], scores[model] = metrics, per_user
        print(f'  {model}: MAP={metrics["aggregate"]["map@12"]:.6f} CR200={metrics["aggregate"]["candidate_recall@200"]:.6f} recommend={metrics["recommend_seconds"]:.2f}s', flush=True)
    complementarity = {}
    for i, first in enumerate(MODELS[:-1]):
        for second in MODELS[i+1:-1]:
            complementarity[f'{first}+{second}'] = float(np.mean([
                len(relevant_hits[first][u] | relevant_hits[second][u]) / len(labels.articles_by_customer[u])
                for u in labels.customers]))
    complementarity['all_five_sources_union'] = float(np.mean([
        len(set().union(*(relevant_hits[m][u] for m in MODELS[:-1]))) / len(labels.articles_by_customer[u])
        for u in labels.customers]))
    fold['oracle_candidate_union_recall'] = complementarity
    fold['paired_hybrid_minus_source'] = {}
    for model in MODELS[:-1]:
        fold['paired_hybrid_minus_source'][model] = {}
        for metric in ('ap@12', 'candidate_recall@100', 'candidate_recall@200'):
            fold['paired_hybrid_minus_source'][model][metric] = paired_bootstrap_ci(
                scores[model][metric].to_dict(), scores['hybrid'][metric].to_dict(),
                iterations=config['bootstrap_iterations'], confidence=config['confidence'], seed=config['bootstrap_seed'])
    fold['elapsed_seconds'] = time.perf_counter() - start
    fold['process_peak_rss_bytes'] = rss_bytes()
    (folder/'summary.json').write_text(json.dumps(fold, indent=2, allow_nan=False))
    return fold


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=ROOT/'configs/baselines.toml')
    parser.add_argument('--mode', choices=['subset', 'full'], default='subset')
    parser.add_argument('--profile', help='One profile; subset default searches all bundles')
    parser.add_argument('--verify-only', action='store_true', help='Log dependency and full synthetic test checks without data access')
    args = parser.parse_args()
    config = tomllib.loads(args.config.read_text())
    if config['label_weeks'] != [9, 10, 11]:
        raise ValueError('R3 permits the three development folds only; W12 is sealed')
    if config['ranking_k'] != 12 or config['candidate_ks'] != [100, 200]:
        raise ValueError('This runner reports fixed K=12 and candidate K=100/200')
    for profile in config['profiles'].values():
        validate_config(profile)
    profiles = [args.profile] if args.profile else sorted(config['profiles'])
    if any(p not in config['profiles'] for p in profiles):
        raise ValueError('Unknown profile')
    if args.mode == 'full' and not args.profile:
        raise ValueError('Full run requires the explicitly selected development profile')
    if args.verify_only:
        measured = {}
        failed = False
        for label, command in [('dependencies', [sys.executable, '-m', 'pip', '--no-cache-dir', 'check']),
                               ('pytest', [sys.executable, '-m', 'pytest', '-q'])]:
            check = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
            measured[label] = {'command': 'python ' + ' '.join(command[1:]), 'exit_status': check.returncode,
                               'stdout': check.stdout.strip(), 'stderr': check.stderr.strip()}
            print(measured[label], flush=True)
            failed |= check.returncode != 0
        log_run(ROOT, 'R3 verification', config, measured,
                'Verification failed.' if failed else 'Full R1/R2/R3 test suite and dependencies pass; no W12 data read.')
        if failed:
            raise SystemExit(1)
        return
    stamp = datetime.now(ZoneInfo('Asia/Kolkata')).strftime('%Y%m%d-%H%M%S-%f')
    output = ROOT/config['output_dir']/stamp
    output.mkdir(parents=True)
    report = {'command_mode': args.mode, 'config': config, 'folds': [],
              'output_dir': str(output.relative_to(ROOT)),
              'git_commit': subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip()}
    try:
        for profile in profiles:
            for week in config['label_weeks']:
                row = run_fold(config, profile, week, args.mode == 'subset', output)
                report['folds'].append(row)
                # Durable partial results if a subsequent fold fails.
                (output/'results.json').write_text(json.dumps(report, indent=2, allow_nan=False))
                log_run(ROOT, f'R3 {args.mode} profile {profile} W{week}', config, row,
                        'Development result only; no W12 outcomes accessed.')
                if args.mode == 'full' and week == 9 and (row['elapsed_seconds'] > config['full_pilot_max_seconds']
                    or row['process_peak_rss_bytes'] > config['full_pilot_max_rss_gib'] * 2**30):
                    report['full_run_stopped'] = 'Full W9 pilot exceeded runtime/RSS budget; later folds not attempted'
                    break
                gc.collect()
        (output/'results.json').write_text(json.dumps(report, indent=2, allow_nan=False))
        print('Saved', output/'results.json', flush=True)
    except Exception as exc:
        log_run(ROOT, 'R3 experiment failed', config, {'error_type': type(exc).__name__, 'completed_folds': len(report['folds']),
                'output_dir': str(output.relative_to(ROOT))}, 'Failed run; completed-fold outputs remain available, no unmeasured result claimed.')
        raise


if __name__ == '__main__':
    main()
