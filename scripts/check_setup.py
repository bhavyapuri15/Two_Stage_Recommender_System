"""Verify R0 and optionally append measured results to docs/log.md."""

import argparse
import csv
from datetime import datetime
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
import platform
import shlex
import subprocess
import sys
import tomllib
from zoneinfo import ZoneInfo

from recsys.setup_check import check_csv_header

ROOT = Path(__file__).resolve().parents[1]
DEPENDENCIES = ("numpy", "pandas", "pyarrow", "scipy", "pytest", "kaggle", "six")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--allow-missing-data", action="store_true",
                        help="Verify the environment while reporting absent CSVs as pending.")
    parser.add_argument("--log", action="store_true", help="Append actual results to docs/log.md.")
    args = parser.parse_args()
    config_text = (ROOT / "configs/setup.toml").read_text()
    config = tomllib.loads(config_text)
    results = [f"Python {platform.python_version()} / {platform.system()} {platform.machine()}"]
    failures = 0
    if sys.version_info[:2] != (3, 12) or sys.prefix == sys.base_prefix:
        results.append("FAIL: use a Python 3.12 virtual environment")
        failures += 1
    for name in DEPENDENCIES:
        try:
            results.append(f"{name}=={version(name)}")
        except PackageNotFoundError:
            results.append(f"FAIL: missing dependency {name}")
            failures += 1

    # Fixed commands only: credentials and arbitrary shell commands are never logged.
    for command in ([sys.executable, "-m", "pip", "--no-cache-dir", "check"],
                    [sys.executable, "-m", "pytest", "-q"]):
        result = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, check=False)
        results.extend([f"$ python {' '.join(command[1:])}",
                        result.stdout.strip(), result.stderr.strip(),
                        f"exit status: {result.returncode}"])
        failures += result.returncode != 0

    missing_files = 0
    for filename, required_columns in config["files"].items():
        path = ROOT / config["raw_dir"] / filename
        try:
            results.append(check_csv_header(path, required_columns))
        except FileNotFoundError:
            results.append(f"PENDING: {filename} is absent")
            missing_files += 1
        except (OSError, ValueError, csv.Error, StopIteration) as exc:
            results.append(f"FAIL: {filename}: {exc}")
            failures += 1
    if missing_files and not args.allow_missing_data:
        failures += 1
    if failures:
        decision = "FAIL: resolve reported issues; R0 is not fully verified."
    elif missing_files:
        decision = "Environment verified; dataset preparation remains BLOCKED/PENDING."
    else:
        decision = "Environment and CSV headers verified; row integrity is deferred to R1."
    exit_code = int(failures > 0)
    results.extend([decision, f"Overall exit status: {exit_code}"])
    output = "\n".join(line for line in results if line)
    print(output)
    if args.log:
        timestamp = datetime.now(ZoneInfo("Asia/Kolkata")).isoformat(timespec="seconds")
        command = shlex.join(["python", "scripts/check_setup.py", *sys.argv[1:]])
        entry = (f"\n## R0 verification — {timestamp}\n\n"
                 f"Command: `{command}`\n\nConfiguration (`configs/setup.toml`):\n\n"
                 f"```toml\n{config_text.rstrip()}\n```\n\nMeasured output:\n\n"
                 f"```text\n{output}\n```\n\nDecision: {decision}\n")
        with (ROOT / "docs/log.md").open("a") as log:
            log.write(entry)
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
