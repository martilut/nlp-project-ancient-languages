"""Recompute the paired pilot results from binary judgments only."""

from collections import Counter

from prepare import read_csv

FIELDS = ("sense", "actor_action", "direction", "timing", "exact_quote")


def pairs():
    ids = {int(r["id"]) for r in read_csv("spans.csv")}
    out = {}
    for r in read_csv("checks.csv"):
        key = (r["model"], int(r["id"]), r["arm"])
        bits = tuple(int(r[f]) for f in FIELDS)
        if key in out or not set(bits) <= {0, 1}:
            raise ValueError(f"Duplicate or invalid rating {key}")
        out[key] = bits
    if len(ids) != 12 or set(out) != {
        (m, i, a) for m in ("Qwen", "GLM") for i in ids for a in "AB"
    }:
        raise ValueError("Expected complete paired ratings on the 12 development IDs")
    return {
        m: {i: (out[m, i, "A"], out[m, i, "B"]) for i in sorted(ids)}
        for m in ("Qwen", "GLM")
    }


def totals(rows):
    return [tuple(map(sum, zip(*arm))) for arm in zip(*rows)]


def points(bits):
    return sum(bits[:4])


def outcomes(rows):
    changes = Counter()
    for a, b in rows:
        delta = points(b) - points(a)
        changes[(delta > 0) - (delta < 0)] += 1
    return tuple(changes[i] for i in (1, 0, -1))


if __name__ == "__main__":
    for model, d in pairs().items():
        print(model, "checks in order", *FIELDS)
        for arm, bits in zip("AB", totals(d.values())):
            print(arm, bits, "total", points(bits))
        print("B wins, ties, losses", outcomes(d.values()))
        print(
            "Without 1446",
            *map(points, totals([pair for i, pair in d.items() if i != 1446])),
        )
        for weapon in ("Sword", "Dusack", "Rapier"):
            rows = [
                d[int(r["id"])]
                for r in read_csv("spans.csv")
                if r["chapter"].startswith(weapon + "_")
            ]
            print(weapon, *map(points, totals(rows)))
