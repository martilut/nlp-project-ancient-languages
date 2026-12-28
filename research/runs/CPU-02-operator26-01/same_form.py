"""Rescore held-chapter CPU-02 predictions within fixed spellings."""
from collections import Counter, defaultdict
from pathlib import Path
import hashlib
import json
from statistics import mean
import sys

def load_private(path):
    if (path/'summary.json').read_bytes() != Path(__file__).resolve().parents[1].joinpath('CPU-02/summary.json').read_bytes():
        raise ValueError("Unexpected CPU-02 summary")
    manifest = json.loads((path/'manifest.json').read_text())
    file = Path(__file__).resolve().parents[2] / "cpu26/inputs.sha256"
    pinned = {k:h for h,k in (row.split() for row in file.read_text().splitlines())}
    if manifest["inputs"] != {k:pinned[k] for k in ("meyer-train.jsonl", "meyer-dev.jsonl")}:
        raise ValueError("Frozen split mismatch")
    raw = (path/'clusters.json').read_bytes()
    if hashlib.sha256(raw).hexdigest() != manifest['sha256']['clusters.json']:
        raise ValueError("Private output hash mismatch")
    return json.loads(raw), manifest

def main(folder, output):
    groups, manifest = load_private(folder)
    strata = []
    eligible = 0
    for family, rows in groups.items():
        by_form = defaultdict(list)
        for row in rows:
            if "prediction" in row:
                by_form[row["form"]].append(row)
                eligible += 1
        for items in by_form.values():
            labels = Counter(row["label"] for row in items)
            if len(items) < 5 or len(labels) < 2:
                continue
            if len({r["id"] for r in items}) != len(items):
                raise ValueError("Repeated passage within spelling")
            scores = {}
            for mode in ("form", "context"):
                hits = Counter(r["label"] for r in items if r["label"] == r["prediction"][mode])
                scores[mode] = dict(correct=sum(hits.values()), balanced=mean(hits[k]/n for k,n in labels.items()))
            strata.append(dict(family=family, n=len(items), min_count=min(labels.values()), scores=scores))
    summary = dict(eligible=eligible, selected=sum(r['n'] for r in strata), forms=len(strata),
                   families=len({r['family'] for r in strata}), inputs=manifest['inputs'])
    for mode in ("form", "context"):
        summary[mode] = dict(macro_balanced=mean(r['scores'][mode]['balanced'] for r in strata),
                             pooled_correct=sum(r['scores'][mode]['correct'] for r in strata))
    robust = [r for r in strata if r["min_count"] > 1]
    summary["without_singleton_classes"] = dict(
        forms=len(robust), selected=sum(r["n"] for r in robust),
        **{mode:mean(r["scores"][mode]["balanced"] for r in robust) for mode in ("form", "context")}
    )
    diffs = [r["scores"]["context"]["balanced"]-r["scores"]["form"]["balanced"] for r in strata]
    summary["context_outcomes"] = dict(wins=sum(x>0 for x in diffs),ties=sum(x==0 for x in diffs),losses=sum(x<0 for x in diffs))
    output.mkdir(mode=0o700)
    (output/'summary.json').write_text(json.dumps(summary, indent=2, allow_nan=False)+'\n')

if __name__ == "__main__":
    main(*map(Path,sys.argv[1:]))
