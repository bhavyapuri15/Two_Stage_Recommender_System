"""Export a private subset-only GPU bundle; never traverse or package heldout/."""
import argparse
import json
from pathlib import Path
import zipfile

from recsys.data import development_files, read_manifest


def export_bundle(root: Path, output: Path) -> int:
    manifest = read_manifest(root)
    # Minimal loader metadata only: no heldout row counts or outcome statistics.
    safe = {key:manifest[key] for key in ('format_version','last_date','weeks')}
    safe['development'] = {'subset_weekly_rows':manifest['development']['subset_weekly_rows']}
    files = development_files(root,subset=True,weeks=range(1,12))
    output.parent.mkdir(parents=True,exist_ok=True)
    with zipfile.ZipFile(output,'x',compression=zipfile.ZIP_DEFLATED) as archive:
        archive.writestr('r4-development/manifest.json',json.dumps(safe,indent=2))
        archive.writestr('r4-development/_SUCCESS','R4 subset-only export\n')
        for _,path in files:
            archive.write(path,Path('r4-development')/path.relative_to(root))
    return len(files)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--prepared-dir',type=Path,default=Path('data/processed/r1'))
    parser.add_argument('--output',type=Path,default=Path('outputs/r4-development.zip'))
    args=parser.parse_args()
    print(f'Exported {export_bundle(args.prepared_dir,args.output)} permitted parts to {args.output}; keep private.')


if __name__=='__main__':
    main()
