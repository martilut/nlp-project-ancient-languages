"""Aggregate coverage and source warning flags. No predictions or scoring."""
import csv
import hashlib
import json
from pathlib import Path
import re
import sys
from collections import Counter

DEV='f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72'
NOTES='8f6c0a516da93725122636a50470c76c17f09bac1ac5809775b300d0323f4322'
CITATIONS='22ed83118fd1469adbdb23595755dc64962979452cf1a3ff5f62ba63232f9f5b'
HEADINGS={'Krumphauw':'Krumphau', 'Kurtzhauw':'Kurtzhau'}


def check(flag, why):
    if not flag:
        raise ValueError(why)


def verified(p, expected):
    b = p.read_bytes()
    check(hashlib.sha256(b).hexdigest()==expected, 'digest mismatch for '+p.name)
    return b.decode('utf-8').splitlines()


def notes(folder, dev):
    rows = list(map(json.loads,verified(folder/'notes.jsonl', NOTES)))
    citations = list(csv.DictReader(verified(folder/'notes.csv',CITATIONS)))
    check(len(rows)==len(citations)==162, 'annotation count')
    found = []
    for r,c in zip(rows,citations,strict=True):
        check((r['id'],r['note'])==(int(c['id']),c['note']), 'note mismatch')
        check(c['split'] in {'dev','train'} and ((r['id'] in dev)==(c['split']=='dev')),
              'split mismatch')
        names = sorted(set(x.lower() for x in re.findall(
            r'\b(?:Forgeng|Rasmusson|Rasmussen|Thomas|Kiermayer)\b',r['text'],re.I)))
        if names:
            found.append(dict(id=r['id'],split=c['split'],note=r['note'],names=names))
    return dict(count=len(rows), dev_links=sum(r['id'] in dev for r in rows),
                dev_rows=len({r['id'] for r in rows if r['id'] in dev}), mentions=found)


def coverage(dev):
    check(len(dev)==len({r['id'] for r in dev})==98, 'development IDs')
    chapters = Counter(r['chapter'] for r in dev)
    weapons = Counter(r['chapter'].split('_')[0] for r in dev)
    possible = {}
    for heading,label in HEADINGS.items():
        matches = [r for r in dev if r['chapter']=='Sword_Ch4' and
                   r['de'].startswith(heading+'.')]
        check(len(matches)==1, 'heading ambiguous')
        r,=matches
        possible[label] = dict(id=r['id'], source_pages=r['pages'])
    return dict(chapters=chapters, weapons=weapons, sword_candidate_ceiling=weapons['Sword'],
                sword_only_uncovered=len(dev)-weapons['Sword'], thomas_heading_leads=possible)


def run(a1):
    rows = list(map(json.loads,verified(a1/'meyer-dev.jsonl',DEV)))
    return dict(dev_sha256=DEV, coverage=coverage(rows),
                annotation_check=notes(a1,{r['id'] for r in rows}), admitted_second_lineages=0,
                admitted_paired_ids=0)


if __name__ == '__main__':
    print(json.dumps(run(Path(sys.argv[1])),indent=2))
