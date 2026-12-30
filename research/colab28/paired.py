"""Descriptive event counts, paired by passage. No independence assumption."""

from score import dev, d, load, bank
from collections import Counter, defaultdict
import json


def compare(k, model):
    a, b = [load(model + "-" + k + "-" + j) for j in ("excluded", "matched")]
    rows = Counter()
    ids = []
    for r in dev:
        if k not in d.hits(r["de"]) or not d.cue(r["en"], k):
            continue
        i = str(r["id"])
        hits = tuple(bool(d.cue(v[i][0], k)) for v in (a, b))
        label = {
            (False, False): "neither",
            (True, True): "both",
            (False, True): "lost",
            (True, False): "gained",
        }[hits]
        rows[label] += 1
        if label in ("lost", "gained"):
            ids.append(i)
    return dict(paired=rows, review_ids=ids)


def direction():
    pairs = []
    changes = defaultdict(list)
    for arm in ["base", "full"]:
        orig = load("qwen-" + arm)
        pred = load("qwen-" + arm + "-cf")
        for i, e in enumerate(bank):
            if e["category"] != "direction":
                continue
            old, new = (
                ("left", "right")
                if e["original"][e["offset"] :].lower().startswith("lin")
                else ("right", "left")
            )
            x, y = d.words(orig[str(e["id"])][0]), d.words(pred[str(i)][0])
            changes[i].append(
                int(x.count(old) > y.count(old) and x.count(new) < y.count(new))
            )
    grouped = defaultdict(list)
    for i, (before, after) in changes.items():
        grouped[bank[i]["id"]].append(after - before)
        pairs.append(
            ("both", "lost", "gained", "neither")[(1 - before) * 2 + (1 - after)]
        )
    assert len(pairs) == 272
    return dict(
        paired=Counter(pairs),
        sources=len(grouped),
        source_weighted_delta=sum(sum(g) / len(g) for g in grouped.values())
        / len(grouped),
    )


if __name__ == "__main__":
    import sys

    out = {
        k: compare(k, sys.argv[2])
        for k in (
            ["oberhau"]
            if sys.argv[2] == "qwen"
            else ["oberhau", "ochs", "sterck", "winden", "schwach"]
        )
    }
    if sys.argv[2] == "qwen":
        out["direction"] = direction()
    print(json.dumps(out, indent=2))
