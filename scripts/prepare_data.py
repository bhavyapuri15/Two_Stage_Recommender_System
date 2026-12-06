"""Prepare R1 storage; public logging contains no W12 statistics."""
import argparse
from pathlib import Path
import tomllib

from recsys.prepare import prepare_data
from recsys.runlog import log_run

ROOT = Path(__file__).resolve().parents[1]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--config', type=Path, default=ROOT / 'configs/data.toml')
    args = parser.parse_args()
    config = tomllib.loads(args.config.read_text())
    try:
        manifest = prepare_data(ROOT / config['raw_dir'], ROOT / config['output_dir'], config)
    except Exception as exc:
        # No input values, failed row counts or raw parser errors in public logs.
        log_run(ROOT, 'R1 preparation failed', config, {'error_type': type(exc).__name__},
                'Preparation failed; do not use incomplete output.')
        raise RuntimeError(f'Preparation failed ({type(exc).__name__}); no incomplete output published') from None
    report = {key: manifest[key] for key in ('last_date', 'weeks', 'sources', 'metadata',
              'development', 'max_transaction_batch_arrow_bytes', 'elapsed_seconds')}
    log_run(ROOT, 'R1 preparation', config, report,
            'Prepared typed development/subset storage; W12 isolated. No R2 work performed.')
    print('R1 preparation complete:', manifest['development'])


if __name__ == '__main__':
    main()
