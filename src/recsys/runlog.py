"""Small reproducible run records; never pass held-out results to this logger."""

from datetime import datetime
from importlib.metadata import version
import json
from pathlib import Path
import platform
import shlex
import sys
from zoneinfo import ZoneInfo


def log_run(root: Path, title: str, config: dict, results: dict, decision: str) -> None:
    timestamp = datetime.now(ZoneInfo('Asia/Kolkata')).isoformat(timespec='seconds')
    versions = {name: version(name) for name in ('pandas', 'numpy', 'pyarrow', 'matplotlib')}
    entry = (f'\n## {title} — {timestamp}\n\n'
             f'Command: `{shlex.join(["python", *sys.argv])}`\n\n'
             f'Python {platform.python_version()} / {platform.system()} {platform.machine()}\n\n'
             f'Configuration and versions:\n\n```json\n{json.dumps({"config": config, "versions": versions}, indent=2)}\n```\n\n'
             f'Measured results:\n\n```json\n{json.dumps(results, indent=2, allow_nan=False)}\n```\n\n'
             f'Decision: {decision}\n')
    with (root / 'docs/log.md').open('a') as handle:
        handle.write(entry)
