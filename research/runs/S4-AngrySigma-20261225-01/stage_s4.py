"""Reconstruct the original Qwen training workspace using train/dev only."""
import argparse
import os
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent/'QDUEL-01'))
from stage import digest, stage


def build(name):
    # Reuse the checked QDUEL staging function in a new private workspace.
    stage(name)
    work = ROOT/'data/local'/name
    for filename in ('fit.py','launch.sh','subsets.json'):
        shutil.copyfile(HERE/filename,work/filename)
    if (work/'subsets.json').read_bytes() != (HERE.parent/'DEV-02/subsets.json').read_bytes():
        raise ValueError('Unexpected subset plan')
    # The original S4 package used neither terminology hints nor translation memory.
    # The generated views from QDUEL are never consumed by this runner.
    items = sorted(p for p in work.rglob('*') if p.is_file() and p.name!='SHA256SUMS')
    with (work/'SHA256SUMS').open('w') as out:
        for path in items:
            print(digest(path),path.relative_to(work),file=out)


if __name__=='__main__':
    os.umask(0o077)
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('name',help='Fresh subdirectory name under data/local')
    build(parser.parse_args().name)
