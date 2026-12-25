"""Rescore archived QDUEL-01 and B2 predictions on the same frozen dev IDs."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))
from evaluation.translation_metrics import DIGEST, read, evaluate, matches, compare, score
from sacrebleu.metrics import CHRF

RUNS = ROOT / "research/runs"


def checked(path, expected):
    if hashlib.sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError(f"Digest mismatch: {path.name}")
    return path


def analyze(dev, fit, b2):
    rows = list(map(json.loads, checked(dev, DIGEST).read_text().splitlines()))
    index = {r["id"]: r for r in rows}
    qhash = {name: h for h, name in (line.split() for line in
             (RUNS / "QDUEL-01/artifacts.sha256").read_text().splitlines())}
    ghash = dict(re.findall(r"\| (predictions-glm(?:-retry)?\.csv) \| `([a-f0-9]{64})`",
                            (RUNS / "B2-AngrySigma-20261223-01/artifacts.md").read_text()))
    systems = {}
    for name in ("base", "tuned"):
        systems[name] = read(checked(fit / (name+".csv"), qhash["QDUEL-01/"+name+".csv"]), index)
    for name, file in (("glm", "predictions-glm.csv"), ("retry", "predictions-glm-retry.csv")):
        systems[name] = read(checked(b2 / file, ghash[file]), index)
    if any(systems["glm"][i]["prediction"].strip() and
           systems["glm"][i]["prediction"] != systems["retry"][i]["prediction"] for i in index):
        raise ValueError("A nonempty first-pass answer changed")
    result = {"systems": {}, "panels": {}}
    for key, system in systems.items():
        values, flags, _ = evaluate(rows, system)
        result["systems"][key] = {k: values[k] for k in ("n", "chrF", "chrFpp", "BLEU", "flags")}
        result["systems"][key]["flagged"] = sum(bool(v) for v in flags.values())
    panels = {"all": rows, "glm_nonempty": [r for r in rows if systems["glm"][r["id"]]["prediction"].strip()]}
    for k in (8, 10):
        drop = matches(k)
        panels[f"exclude_{k}"] = [r for r in rows if r["id"] not in drop]
    for name, panel in panels.items():
        entry = result["panels"][name] = {"n": len(panel)}
        refs = [r["en"] for r in panel]
        chapters = [r["chapter"] for r in panel]
        pred = {key: [s[r["id"]]["prediction"] for r in panel] for key, s in systems.items()}
        entry["chrF"] = {key:score(panel,s)["chrF"] for key,s in systems.items()}
        for a,b in (("glm","tuned"),("glm","base"),("retry","tuned"),("base","tuned")):
            entry[b+"_minus_"+a] = compare(pred[a], pred[b], refs, chapters)
        metric = CHRF()
        delta = [metric.sentence_score(q,[r]).score-metric.sentence_score(g,[r]).score
                 for q,g,r in zip(pred["tuned"],pred["glm"],refs,strict=True)]
        entry["tuned_vs_glm_wtl"] = [sum(x>0 for x in delta),sum(x==0 for x in delta),sum(x<0 for x in delta)]
    return result


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    for name in ("dev","fit","b2"):
        p.add_argument(name, type=Path)
    args = p.parse_args()
    print(json.dumps(analyze(args.dev,args.fit,args.b2),indent=2,allow_nan=False))
