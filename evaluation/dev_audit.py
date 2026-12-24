"""E1/A4. Only aggregate counts and review IDs leave private storage."""
import hashlib
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import median

from .translation_metrics import DEV, DIGEST, read, evaluate, score, compare, matches
from .failure_detection import tokens, flags


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def profile(rows):
    lengths = [len(tokens(r['de'])) for r in rows]
    return dict(n=len(rows), chapters=Counter(r['chapter'] for r in rows),
                words=sum(lengths), median=median(lengths) if rows else None)


def audit(paths):
    if digest(DEV) != DIGEST:
        raise ValueError('Unexpected dev file')
    rows = list(map(json.loads, DEV.read_text().splitlines()))
    refs = {r['id']: r for r in rows}
    systems = [read(p, refs) for p in paths]
    output = dict(dev=DIGEST, systems=[], subsets={})
    clean = set(refs)
    for path, system in zip(paths, systems):
        _, reasons, _ = evaluate(rows, system)
        for i, rec in system.items():
            n = len(tokens(refs[i]['en']))
            if len(tokens(rec['prediction'])) < n / 2:
                reasons[i].append('under_half_reference')
        alerts = {i: v for i, v in reasons.items() if v}
        clean.difference_update(alerts)
        output['systems'].append(dict(sha256=digest(path), alerts=alerts,
                                      counts=Counter(x for v in alerts.values() for x in v)))
    output['reference_flags'] = {r['id']: f for r in rows if (f := flags(r['de'], r['en']))}
    for name, ids in [('all', set(refs)), ('unflagged', clean),
                      ('exclude8', refs.keys()-matches(8)), ('exclude10', refs.keys()-matches(10))]:
        keep = [r for r in rows if r['id'] in ids]
        preds = [[s[r['id']]['prediction'] for r in keep] for s in systems]
        paired = compare(preds[1], preds[0], [r['en'] for r in keep], [r['chapter'] for r in keep])
        output['subsets'][name] = dict(kept=profile(keep), removed=profile(
            [r for r in rows if r['id'] not in ids]), chrf=[score(keep, s)['chrF'] for s in systems],
            paired=paired)
    return output


if __name__ == '__main__':
    first, second = map(Path, sys.argv[1:])
    print(json.dumps(audit([first, second]), indent=2))
