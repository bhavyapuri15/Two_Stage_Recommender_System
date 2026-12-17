"""Export frozen serving artifacts, or an explicitly synthetic data-free demo."""
import argparse
import json
import tomllib
from pathlib import Path

from recsys.runlog import log_run
from recsys.serving_artifacts import export_final,export_demo,export_history_rebuild

ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'outputs/r8/serving-bundle')
    modes=parser.add_mutually_exclusive_group()
    modes.add_argument('--rebuild-history',action='store_true',help='Reproduce from exact W1-W11 history; no private R7 predictions or test labels')
    modes.add_argument('--demo',action='store_true',help='Explicit synthetic fixture; not a trained H&M model')
    args=parser.parse_args()
    if args.demo:result=export_demo(ROOT/'configs/final.yaml',args.output)
    elif args.rebuild_history:
        expected=tomllib.loads((ROOT/'configs/serving.toml').read_text())['expected_history_sha256']
        result=export_history_rebuild(ROOT,args.output,expected)
    else:result=export_final(ROOT,args.output)
    log_run(ROOT,'R8 serving artifact export',{'demo':args.demo,'rebuild_history':args.rebuild_history,'output':str(args.output)},result,
        'Standalone checksum-validated inference bundle; no W12 outcome access. Synthetic role explicitly labelled if requested.')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
