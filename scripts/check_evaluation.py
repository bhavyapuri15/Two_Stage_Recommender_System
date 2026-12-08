"""Verify R2 folds on development data; report counts, never model performance."""
import argparse
from pathlib import Path
import subprocess
import sys
import time
import tomllib

import pandas as pd

from recsys.data import read_manifest
from recsys.folds import (ParquetDevelopmentSource, build_dataset, evaluation_population,
                         get_fold, load_ground_truth, ranker_training_inputs)
from recsys.runlog import log_run

ROOT = Path(__file__).resolve().parents[1]


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=ROOT / 'configs/evaluation.toml')
    args = parser.parse_args()
    config = tomllib.loads(args.config.read_text())
    # Validate the complete config BEFORE opening any data, including a mixed list.
    weeks = config['label_weeks']
    if not weeks or len(set(weeks)) != len(weeks) or any(type(w) is not int or w not in (9, 10, 11) for w in weeks):
        raise ValueError('Development checks permit W9-W11 only')
    modes = config['subset_modes']
    if not modes or any(type(mode) is not bool for mode in modes) or len(set(modes)) != len(modes):
        raise ValueError('subset_modes must be unique booleans')
    tests = {}
    for name, command in [('dependencies', [sys.executable, '-m', 'pip', '--no-cache-dir', 'check']),
                          ('pytest', [sys.executable, '-m', 'pytest', '-q'])]:
        run = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
        tests[name] = {'command': 'python ' + ' '.join(command[1:]), 'exit_status': run.returncode,
                       'stdout': run.stdout.strip(), 'stderr': run.stderr.strip()}
        if run.returncode:
            log_run(ROOT, 'R2 verification failed', config, tests, 'Fix verification failure before using R2.')
            return 1
    started = time.perf_counter()
    rows = []
    try:
        root = ROOT / config['prepared_dir']
        manifest = read_manifest(root)
        source = ParquetDevelopmentSource(root)
        # R1's ingestion anchor is fixed; don't derive it from outcome distributions.
        assert str(source.calendar.start) == '2020-07-01'
        assert str(source.calendar.bounds(12)[0]) == '2020-09-16'
        for subset in modes:
            counts = manifest['development']['subset_weekly_rows' if subset else 'weekly_rows']
            for week in weeks:
                inputs = build_dataset(week, source=source, subset=subset)
                labels = load_ground_truth(week, source=source, subset=subset)
                population = evaluation_population(inputs, labels)
                assert len(inputs.history) == sum(counts[f'W{w}'] for w in range(1, week))
                assert len(labels.purchases) == counts[f'W{week}']
                assert inputs.history['article_id'].str.fullmatch(r'[0-9]{10}').all()
                assert all(a.startswith('0') for a in inputs.eligible_articles)
                assert set(inputs.eligible_articles) == set(inputs.history['article_id'])
                assert pd.to_datetime(inputs.history['t_dat']).lt(pd.Timestamp(inputs.cutoff)).all()
                historical = ranker_training_inputs(week, source=source, subset=subset)
                for example in historical:
                    assert len(example.history) == sum(counts[f'W{w}'] for w in range(1, example.label_week))
                    assert pd.to_datetime(example.history['t_dat']).lt(pd.Timestamp(example.cutoff)).all()
                row = {'label_week': week, 'subset': subset, 'cutoff': str(inputs.cutoff),
                       'history_transactions': len(inputs.history),
                       'historical_customers': len(inputs.historical_customers),
                       'eligible_articles': len(inputs.eligible_articles),
                       'label_transactions': len(labels.purchases),
                       'evaluation_customers': len(population),
                       'cold_start_customers': int(population['cold_start'].sum()),
                       'returning_customers': int((~population['cold_start']).sum()),
                       'ranker_inputs': [{'label_week': x.label_week, 'cutoff': str(x.cutoff),
                                          'history_transactions': len(x.history)} for x in historical]}
                rows.append(row)
                print(row, flush=True)
                del inputs, labels, population, historical
        log_run(ROOT, 'R2 development fold verification', config,
                {'tests': tests, 'folds': rows, 'elapsed_seconds': time.perf_counter() - started,
                 'final_fold_definition': {'label_week': get_fold(12).label_week, 'executed': False}},
                'W9-W11 inputs/labels verified; W12 outcomes untouched. No recommender performance measured.')
    except Exception as exc:
        log_run(ROOT, 'R2 development fold verification failed', config,
                {'tests': tests, 'completed_folds': rows, 'error_type': type(exc).__name__},
                'Resolve failure before certifying R2.')
        raise
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
