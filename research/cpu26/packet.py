"""Generate private reviewer worksheets after all four runs."""

import random
from common import Run, json
from collections import defaultdict


def main():
    run = Run()
    seed = random.Random(42)

    def load(n, f):
        return json.loads((run.root / f"CPU-0{n}-replay" / (f + ".json")).read_text())

    train = {r["id"]: r["de"] for r in run.train}
    dev = {r["id"]: r["de"] for r in run.dev}
    groups = load(2, "clusters")
    cases = []
    for k in sorted(groups):
        rows = groups[k]
        seen = set()
        if len(rows) < 10:
            continue
        order = seed.sample(rows, len(rows))
        for row in sorted(order, key=lambda r: r["cluster"]):
            if row["id"] not in seen and row["cluster"] == len(seen):
                cases.append(
                    dict(
                        term=k,
                        id=row["id"],
                        position=row["position"],
                        source=train[row["id"]],
                        sense=None,
                        evidence=None,
                    )
                )
                seen.add(row["id"])
    edits = defaultdict(list)
    for r in load(3, "counterfactuals"):
        edits[r["category"]].append(r)
    contrast = []
    used = set()
    for k in sorted(edits, key=lambda k: len(edits[k])):
        for r in seed.sample(edits[k], len(edits[k])):
            if r["id"] in used:
                continue
            used.add(r["id"])
            contrast.append(
                dict(
                    id=r["id"],
                    original=r["original"],
                    modified=r["modified"],
                    valid=None,
                    change=None,
                )
            )
            if len(contrast) % 4 == 0:
                break
    frames = [
        dict(id=i, source=dev[i], actions=[], evidence=None)
        for i in seed.sample(sorted(dev), 20)
    ]
    queries = []
    for q in seed.sample(load(4, "retrieval"), 20):
        ids = sorted(
            {
                i
                for method in ("masked", "exact", "hybrid")
                for i in q[method + "_ids"][:1]
            }
        )
        seed.shuffle(ids)
        queries.append(
            dict(
                query=q["q"],
                term=q["token"],
                dev_id=q["id"],
                candidates=[
                    dict(train_id=i, source=train[i], relevant=None, same_sense=None)
                    for i in ids
                ],
            )
        )
    for k, r in [
        ("contexts", cases),
        ("changes", contrast),
        ("actions", frames),
        ("evidence", queries),
    ]:
        run.save(k, r)
        print(k, len(r))


if __name__ == "__main__":
    main()
