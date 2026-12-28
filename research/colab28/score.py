import sys
import json
import collections
from pathlib import Path
from sacrebleu.metrics import CHRF, BLEU

sys.path.insert(0, str(next(Path("research/runs").glob("TERM-FT-Angry*"))))
import design as d

root = Path(sys.argv[1])
dev = d.dev(root)
bank = json.loads((root / "CPU-03-replay/counterfactuals.json").read_text())
folder = root / "colab28"


def load(key):
    return json.loads((folder / (key + ".json")).read_text())


a = load("input")


def evaluate(key):
    rows = load(key)
    assert set(rows) == set(a["dev"])
    preds = [rows[str(r["id"])][0] for r in dev]
    refs = [[r["en"] for r in dev]]
    out = dict(
        n=len(rows),
        empty=preds.count(""),
        capped=sum(v[2] >= 896 for v in rows.values())
        if all(len(v) == 3 for v in rows.values())
        else None,
        legacy_flags=sum(v[1] for v in rows.values())
        if all(len(v) == 2 for v in rows.values())
        else None,
        BLEU=BLEU().corpus_score(preds, refs).score,
        chrF=CHRF().corpus_score(preds, refs).score,
        chrFpp=CHRF(word_order=2).corpus_score(preds, refs).score,
    )
    for k in ("oberhau", "ochs", "sterck", "winden", "schwach"):
        eligible = [r["id"] for r in dev if k in d.hits(r["de"]) and d.cue(r["en"], k)]
        others = [r["id"] for r in dev if k not in d.hits(r["de"])]
        out[k] = dict(
            n=len(eligible),
            hits=sum(d.cue(rows[str(i)][0], k) > 0 for i in eligible),
            outside=len(others),
            other_hits=sum(d.cue(rows[str(i)][0], k) > 0 for i in others),
        )
    return out


def contrast(key):
    src = load(key)
    edits = load(key + "-cf")
    assert set(edits) == set(a["cf"])
    counts = collections.defaultdict(collections.Counter)
    for i, e in enumerate(bank):
        before, cap, *prev = src[str(e["id"])]
        after, cap2, *post = edits[str(i)]
        c = counts[e["category"]]
        c["n"] += 1
        c["changed"] += before != after
        if prev and post:
            c["capped"] += prev[0] >= 896 or post[0] >= 896
        else:
            c["capped"] = None
            c["legacy_flags"] += cap or cap2
        c["empty"] += not before or not after
        if e["category"] == "direction":
            original = e["original"][e["offset"] :].lower()
            target = e["modified"][e["offset"] :].lower()

            def side(s):
                if s.startswith("lin"):
                    return "left"
                if s.startswith("rech"):
                    return "right"
                raise ValueError("unknown side")

            old, new = side(original), side(target)
            assert old != new
            x, y = d.words(before), d.words(after)
            c["directional_shift"] += x.count(old) > y.count(old) and x.count(
                new
            ) < y.count(new)
    return counts


if __name__ == "__main__":
    result = {}
    for key in ["opus-" + k for k in a["arms"]] + [
        "qwen-base",
        "qwen-full",
        "qwen-oberhau-excluded",
        "qwen-oberhau-matched",
    ]:
        if (folder / (key + ".json")).exists():
            result[key] = evaluate(key)
        if (folder / (key + "-cf.json")).exists():
            result[key + "-cf"] = contrast(key)
    print(json.dumps(result, indent=2))
