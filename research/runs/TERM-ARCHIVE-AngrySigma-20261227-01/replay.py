"""Replay a fixed set of archived development predictions. CPU only."""
import argparse
import csv
import hashlib
import json
from collections import Counter
from pathlib import Path

import numpy as np
from sacrebleu.metrics import CHRF
from scipy.stats import spearmanr

from rules import cue, families, slots, transform, words

HERE = Path(__file__).resolve().parent
SIZES = [0, 10, 25, 50, 75, 100]
Q = ["QDUEL-01/base.csv"] + [f"S4-Q42-{n}/tuned.csv" for n in SIZES[1:-1]] + ["QDUEL-01/tuned.csv"]
CURVES = {"qwen": Q}
for model in ("opus", "nllb"):
    CURVES[model] = [model + "-control"] + [f"{model}-{n}" for n in SIZES[1:]]
for model in ("QDUEL-02", "QDUEL-03", "QDUEL-04"):
    CURVES[model] = [model + "/base.csv", model + "/tuned.csv"]


def require(condition, message):
    if not condition:
        raise ValueError(message)


def digest(ids):
    return hashlib.sha256(json.dumps(ids).encode()).hexdigest()


def read_csv(path, refs):
    records = {}
    with path.open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        fields = reader.fieldnames or []
        require(len(fields) == len(set(fields)), "duplicate column")
        for row in reader:
            require(None not in row and None not in row.values(), "broken CSV")
            require(row["id"].strip().isdecimal(), "invalid ID")
            key = int(row["id"])
            require(key in refs and key not in records, "unknown or duplicate ID")
            require(row.get("chapter", refs[key]) == refs[key], "chapter")
            require(row["hit_limit"].lower() in ("true", "1", "false", "0"), "limit flag")
            records[key] = row
    require(records.keys() == refs.keys(), "incomplete CSV")
    return records


def inputs(data, archive):
    pins = json.loads((HERE / "inputs.json").read_text())
    for name, expected in pins.items():
        path = (data if name.endswith(".jsonl") else archive) / name
        require(hashlib.sha256(path.read_bytes()).hexdigest() == expected, "hash mismatch " + name)
    train, dev = [list(map(json.loads, (data / name).read_text().splitlines()))
                  for name in sorted(pins, reverse=True) if name.endswith(".jsonl")]
    require(len(train) == 484 and len(dev) == 98 and len({r["id"] for r in train + dev}) == 582, "split")
    refs = {r["id"]: r["chapter"] for r in dev}
    systems = {k: read_csv(archive / k, refs) for k in pins if not k.endswith(".jsonl")}
    proof = json.loads((HERE / "provenance.json").read_text())
    require(proof["development_ids"] == digest(list(refs)), "development IDs")
    require(len(proof["training"]) == 18, "fit inventory")
    for run, meta in proof["training"].items():
        pct = 100 if run.startswith("QDUEL") else int(run.split("-")[-1])
        require(meta["rows"] == (484*pct+50)//100, "fit budget")
        require(meta["updates"] == (121 if run == "QDUEL-04" else meta["rows"]), "updates")
        ids = sorted((x["id"] for x in train),
                     key=lambda i: hashlib.sha256(f"42:{i}".encode()).digest())[:meta["rows"]]
        require(digest(ids) == meta["digest"], "subset mismatch " + run)
    require(len(systems) == 28 and len(set(refs.values())) == 7, "coverage")
    require(systems[Q[0]] == systems["QDUEL-04/base.csv"], "changed weighting control")
    for n in SIZES[1:-1]:
        require(systems[Q[0]] == systems[f"S4-Q42-{n}/base.csv"], "changed Qwen base")
    return train, dev, systems


def transition(bits, sizes):
    first = sizes[bits.index(1)] if any(bits) else None
    # The last miss determines the start of the final uninterrupted run.
    start = len(bits) - bits[::-1].index(0) if not all(bits) else 0
    sustained = sizes[start] if start < len(bits) else None
    return first, sustained


def stats(rows):
    pos = [r for r in rows if r["gold"]]
    n = len(rows[0]["hits"])
    sequences = [r["hits"] for r in pos]
    changes = [list(zip(seq, seq[1:])) for seq in sequences]
    return dict(
        n=len(rows), positive=len(pos),
        hits=[sum(seq[i] for seq in sequences) for i in range(n)],
        gained=[sum(c[i] == (0, 1) for c in changes) for i in range(n-1)],
        lost=[sum(c[i] == (1, 0) for c in changes) for i in range(n-1)],
        ever_lost=sum((1, 0) in c for c in changes),
        recovered=sum((1, 0) in c and c.index((1, 0)) < len(c)-1-c[::-1].index((0, 1))
                      for c in changes if (0, 1) in c),
        first=dict(Counter(str(r["first"]) for r in pos)),
        sustained=dict(Counter(str(r["sustained"]) for r in pos)),
        unmatched=[sum(r["hits"][i] for r in rows if not r["gold"]) for i in range(n)],
    )


def interval(pos, i, j, chapters, weights):
    groups = [[x for x in pos if x["chapter"] == ch] for ch in chapters]
    totals = np.array([[sum(z["hits"][j]-z["hits"][i] for z in g), len(g)] for g in groups])
    draws = weights @ totals
    leave = totals.sum(axis=0) - totals
    ratios = [float(a / b) for a, b in leave if b]
    valid = draws[draws[:, 1] > 0]
    return dict(bounds=np.percentile(valid[:, 0] / valid[:, 1], [2.5, 97.5]).tolist(),
                leave_one=[min(ratios), max(ratios)])


def grams(r):
    tokens = words(r["de"])
    return {tuple(tokens[i:i+8]) for i in range(len(tokens)-7)}


def hit(k, text):
    return int(not cue[k].isdisjoint(words(text)))


def exposure(pool, k):
    selected = [r for r in pool if k in families(r)]
    return [sum(families(r)[k] for r in selected), len(selected),
            sum(hit(k, r["en"]) for r in selected)]


def trajectory(events, systems, keys, pools, seen, chapters, draws):
    sizes = SIZES if len(keys) == 6 else [0, 100]
    rows = []
    for r, k, gold in events:
        outputs = [systems[key][r["id"]] for key in keys]
        hits = [hit(k, z["prediction"]) for z in outputs]
        first, sustained = transition(hits, sizes)
        rows.append(dict(id=r["id"], chapter=r["chapter"], family=k, gold=gold,
                         hits=hits, first=first, sustained=sustained,
                         overlap=bool(grams(r) & seen), length=len(r["de"].split()),
                         cap=any(z["hit_limit"].lower() in ("true", "1") for z in outputs)))
    contrasts = [(0, len(keys)-1)]
    if len(keys) == 6:
        contrasts.extend([(3, 5)] + [(h, h+1) for h in range(5)])
    pos = [x for x in rows if x["gold"]]
    intervals = {f"{sizes[j]}-{sizes[i]}": interval(pos, i, j, chapters, draws)
                 for i, j in contrasts}
    groups = {}
    for k in sorted({z["family"] for z in rows}):
        subset = [z for z in rows if z["family"] == k]
        support = [exposure(pools[n], k) for n in sizes[1:]]
        before = sum(z["gold"] and z["first"] not in (0, None)
                     and support[sizes.index(z["first"])-1][1] == 0 for z in subset)
        groups[k] = dict(**stats(subset), exposure=support, first_before_exposure=before)
    masks = {"uncapped": lambda z: not z["cap"], "no_overlap": lambda z: not z["overlap"],
             "long": lambda z: z["length"] > 160, "short": lambda z: z["length"] <= 160}
    checks = {name: stats(part) for name, keep in masks.items() if (part := list(filter(keep, rows)))}
    return dict(budgets=sizes, overall=stats(rows), by_family=groups,
                checks=checks, intervals=intervals), rows


def roles(refs, preds):
    pairs = [(slots(a), slots(b)) for a, b in zip(refs, preds, strict=True)]
    result = {}
    for name in ("all", "side", "edge", "action", "count", "negation"):
        def count(s):
            return sum(name == "all" or x[0] == name for x in s)
        ref = sum(count(a) for a, b in pairs)
        pred = sum(count(b) for a, b in pairs)
        match = sum(count(a & b) for a, b in pairs)
        result[name] = dict(gold_proxy=ref, found=pred, matched=match,
                            f1=round(2 * match / (ref + pred), 4) if ref + pred else None)
    metric = CHRF()
    points = [(metric.sentence_score(x, [y]).score, 2 * len(a & b) / (len(a) + len(b)))
              for x, y, (a, b) in zip(preds, refs, pairs) if a]
    rho = spearmanr(*zip(*points)).statistic
    result.update(eligible=len(points), rho=round(float(rho), 4) if np.isfinite(rho) else None)
    return result


def role_interval(dev, predictions, chapters, draws):
    totals = np.zeros((len(chapters), 2), dtype=int)
    for row, text in zip(dev, predictions, strict=True):
        a, b = slots(row["en"]), slots(text)
        totals[chapters.index(row["chapter"])] += (2 * len(a & b), len(a) + len(b))
    leave = totals.sum(axis=0) - totals
    return np.vstack([leave, draws @ totals])


def role_delta(before, after):
    valid = (before[:, 1] > 0) & (after[:, 1] > 0)
    require(valid[:7].all(), "undefined deletion")
    a, b = before[valid], after[valid]
    delta = b[:, 0] / b[:, 1] - a[:, 0] / a[:, 1]
    return dict(undefined=int((~valid).sum()), bounds=np.percentile(delta[7:], [2.5, 97.5]).tolist(),
                leave_one=[float(min(delta[:7])), float(max(delta[:7]))])


def replay(train, dev, systems, audit=None):
    order = sorted(train, key=lambda x: hashlib.sha256(f"42:{x['id']}".encode()).digest())
    pools = {p: order[:(484*p+50)//100] for p in SIZES[1:]}
    seen = set().union(*(grams(r) for r in train))
    events = [(r, k, hit(k, r["en"])) for r in dev for k in sorted(families(r))]
    require(len(events) == 426 and sum(z[2] for z in events) == 325, "CPU-06 event drift")
    chapters = sorted({r["chapter"] for r in dev})
    draws = np.random.default_rng(42).multinomial(7, np.full(7, 1/7), size=10000)
    curves = {}
    common = {r["id"] for r in dev if all(
        table[r["id"]]["hit_limit"].lower() in ("false", "0") for table in systems.values())}
    for name, keys in CURVES.items():
        curve, rows = trajectory(events, systems, keys, pools, seen, chapters, draws)
        if audit:
            audit(name, curve, rows)
        common_rows = [z for z in rows if z["id"] in common]
        curve["checks"]["common_uncapped"] = stats(common_rows)
        pos = [z for z in rows if z["gold"]]
        counts = [stats([z for z in pos if z["chapter"] == ch]) for ch in chapters]
        curve["chapter_spread"] = {
            "positive_range": [min(g["positive"] for g in counts), max(g["positive"] for g in counts)],
            "hits_range": [[min(x), max(x)] for x in zip(*(g["hits"] for g in counts))],
            "positive_delta_chapters": sum(g["hits"][-1] > g["hits"][0] for g in counts),
        }
        groups = curve["by_family"]
        curve["before_exposure"] = sum(x["first_before_exposure"] for x in groups.values())
        curve["by_family"] = {k: v for k, v in groups.items() if v["positive"] >= 5}
        curves[name] = curve
    styles = {}
    refs = [r["en"] for r in dev]
    guesses = {k: [system[r["id"]]["prediction"] for r in dev] for k, system in systems.items()}
    for mode in ("raw", "pronoun", "remove", "pronoun_remove"):
        targets = [transform(s, mode) for s in refs]
        styles[mode] = {k: round(CHRF().corpus_score([transform(s, mode) for s in seq],
                                                    [targets]).score, 5)
                        for k, seq in guesses.items()}
    totals = {k: role_interval(dev, seq, chapters, draws) for k, seq in guesses.items()}
    secondary = {name: role_delta(totals[keys[0]], totals[keys[-1]]) for name, keys in CURVES.items()}
    return dict(common_uncapped_passages=len(common), curves=curves, styles=styles, role_deltas=secondary,
                roles={k: roles(refs, seq) for k, seq in guesses.items()},
                subsets={p: digest([z["id"] for z in pool]) for p, pool in pools.items()},
                dev_digest=digest([r["id"] for r in dev]),
                coverage={k: dict(caps=sum(z["hit_limit"].lower() in ("true", "1") for z in v.values()),
                                  blank=sum(not z["prediction"].strip() for z in v.values()))
                          for k, v in systems.items()})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("archive", type=Path)
    args = parser.parse_args()
    print(json.dumps(replay(*inputs(args.data, args.archive)), indent=2, sort_keys=True, allow_nan=False))
