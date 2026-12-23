"""Generate aggregate tables and check the official paired run independently."""

import csv
import json
import sys
from collections import Counter
from pathlib import Path
from statistics import median

from evaluation.failure_detection import tokens
from evaluation.translation_metrics import DEV, evaluate, read, score
from sacrebleu.metrics import CHRF

P = Path("private")
LABELS = {"opus-mt-de-en": "OPUS-MT", "wmt19-de-en": "WMT19", "glm": "GLM 5.3 Flash"}
SPLIT = {1038, 1217, 1427}


def save(name, rows):
    with open(name, "w", encoding="utf-8", newline="") as f:
        out = csv.DictWriter(f, fieldnames=rows[0].keys(), lineterminator="\n")
        out.writeheader()
        out.writerows(rows)


def max4(s):
    t = tokens(s)
    return max(Counter(zip(t, t[1:], t[2:], t[3:])).values(), default=0)


def main(run):
    ev = DEV.parent / "evaluation" / run
    summary = json.loads((ev / "summary.json").read_text())
    rows = list(map(json.loads, DEV.read_text().splitlines()))
    refs = {r["id"]: r for r in rows}
    pilot = {
        c["id"] for c in json.loads((P / "sources.json").read_text()) if c["pilot"]
    }
    assert len(rows) == len(refs) == 98 and len(pilot) == 12
    labels = dict(LABELS)
    if run.endswith("-wmt"):
        del labels["glm"]
    elif run.endswith("-glm-retry"):
        labels["glm-retry"] = labels.pop("glm")
    else:
        assert run.endswith("-glm")
    systems = {k: read(P / f"predictions-{k}.csv", refs) for k in labels}
    candidate, baseline = list(systems)[-1], list(systems)[-2]
    all_ids = set(refs)
    subsets = {
        "All development": all_ids,
        "New passages": all_ids - pilot,
        "Pilot": pilot,
        "Unsplit": all_ids - SPLIT,
    }
    for weapon in ["Sword", "Dusack", "Rapier"]:
        subsets[weapon] = {
            r["id"] for r in rows if r["chapter"].startswith(weapon + "_")
        }
    for chapter in sorted({r["chapter"] for r in rows}):
        subsets[chapter] = {r["id"] for r in rows if r["chapter"] == chapter}
    inputs = {k: [] for k in systems}
    table = []
    details = []
    reviews = []
    metrics = {}
    for k, data in systems.items():
        metrics[k], flags, _ = evaluate(rows, data)
        if k in (candidate, baseline):
            assert metrics[k] == summary["candidate" if k == candidate else "baseline"]
        for label, ids in subsets.items():
            score_set = score([r for r in rows if r["id"] in ids], data)
            table.append(
                dict(
                    model=labels[k],
                    sample=label,
                    n=len(ids),
                    **{m: round(score_set[m], 3) for m in ["chrF", "chrFpp", "BLEU"]},
                    flagged=sum(bool(flags[i]) for i in ids),
                    limits=sum("hit_limit" in flags[i] for i in ids),
                )
            )
        metric = CHRF()
        for r in rows:
            i = r["id"]
            t = data[i]["prediction"]
            s = metric.sentence_score(t, [r["en"]]).score
            inputs[k].append({"text": t, "score": s, "flags": flags[i]})
            if flags[i]:
                reviews.append(
                    {
                        "model": labels[k],
                        "id": i,
                        "flags": " ".join(flags[i]),
                        "source_max_fourgram": max4(r["de"]),
                        "prediction_max_fourgram": max4(t),
                        "source_words": len(tokens(r["de"])),
                        "prediction_words": len(tokens(t)),
                    }
                )
    for j, r in enumerate(rows):
        details.append(
            dict(
                **r,
                pilot=r["id"] in pilot,
                split=r["id"] in SPLIT,
                systems={labels[k]: inputs[k][j] for k in systems},
            )
        )
    diffs = [
        a["score"] - b["score"] for a, b in zip(inputs[candidate], inputs[baseline])
    ]
    assert (
        abs(
            summary["paired"]["delta_chrF"]
            - (metrics[candidate]["chrF"] - metrics[baseline]["chrF"])
        )
        < 1e-8
    )
    print("Median sentence delta", median(diffs), "wins", sum(x > 0 for x in diffs))
    where = P / run
    where.mkdir(exist_ok=True)
    save(where / "aggregate.csv", table)
    save(where / "flag-review.csv", reviews)
    (where / "reader.json").write_text(
        json.dumps(
            {
                "metrics": {labels[k]: v for k, v in metrics.items()},
                "paired": summary["paired"],
                "rows": details,
                "table": table,
            },
            ensure_ascii=False,
        )
    )
    print(summary["paired"])


if __name__ == "__main__":
    main(sys.argv[1])
