"""Export frozen serving artifacts, or an explicitly synthetic data-free demo."""
import argparse
import json
from pathlib import Path

from recsys.runlog import log_run
from recsys.serving_artifacts import export_final,export_demo

ROOT=Path(__file__).resolve().parents[1]

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output',type=Path,default=ROOT/'outputs/r8/serving-bundle')
    parser.add_argument('--demo',action='store_true',help='Explicit synthetic fixture; not a trained H&M model')
    args=parser.parse_args()
    result=export_demo(ROOT/'configs/final.yaml',args.output) if args.demo else export_final(ROOT,args.output)
    log_run(ROOT,'R8 serving artifact export',{'demo':args.demo,'output':str(args.output)},result,
        'Standalone checksum-validated inference bundle; no W12 outcome access. Synthetic role explicitly labelled if requested.')
    print(json.dumps(result,indent=2))

if __name__=='__main__':main()
