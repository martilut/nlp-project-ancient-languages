import csv
from pathlib import Path


def matches(k,split='dev'):
    path=Path(__file__).resolve().parents[1]/'research/runs/A1-yaiiov-20261223-01/results/overlap.csv'
    if k not in (8,10) or split not in ('dev','test'):
        raise ValueError('Unsupported A1 subgroup')
    with path.open() as f:
        return {int(r['b']) for r in csv.DictReader(f) if r['group_a']=='train'
                and r['group_b']==split and int(r['strict_words'])>=k}
