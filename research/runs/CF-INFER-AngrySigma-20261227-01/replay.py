"""Verify the frozen screen, recovery boundary and lexical outcomes offline."""
import argparse
import ast
import hashlib
import json
import random
import re
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

HERE = Path(__file__).resolve().parent
SYSTEMS = ("base", "tuned")
FORMS = ("original", "modified")
FIELDS = ("original", "edited", "switch", "preserved", "joint", "identical", "failed")


def require(ok, label):
    if not ok:
        raise ValueError(label)


def lines(path):
    return list(map(json.loads, path.read_text().splitlines()))


def load(path):
    return json.loads(path.read_text())


def verify(data, study, recovery):
    for name, pin in load(HERE / "inputs.json").items():
        if name.startswith("meyer-"):
            path = data / name
        elif name.startswith("recovery/"):
            path = recovery / Path(name).name
        else:
            path = study / name
        require(hashlib.sha256(path.read_bytes()).hexdigest() == pin, "digest mismatch " + name)
    train = lines(data / "meyer-train.jsonl")
    dev = lines(data / "meyer-dev.jsonl")
    require((len(train), len(dev), len({r["id"] for r in train + dev})) == (484, 98, 582), "split")
    index = {x["id"]: x for x in dev}
    digest = hashlib.sha256(json.dumps(list(index)).encode()).hexdigest()
    require(digest == load(HERE / "provenance.json")["dev_digest"], "ordered development IDs")
    bank = load(study / "rebuilt/counterfactuals.json")
    cases = load(study / "cases.json")
    excluded = load(study / "excluded.json")
    require(len(bank) == len({(e["id"], e["category"], e["offset"]) for e in bank}) == 443, "bank")
    require(all(index[e["id"]]["de"] == e["original"] for e in bank), "source")
    require(sorted([e["index"] for e in cases] + [e[0] for e in excluded]) == list(range(443)), "partition")
    require(all(bank[i]["id"] == rid for i, rid, _ in excluded), "exclusions")
    for x in cases:
        row = bank[x["index"]]
        require(all(row[k] == x[k] for k in ("category", "offset", "id", "original", "modified")), "edit")
        require(index[x["id"]]["chapter"] == x["chapter"], "chapter")
        require(x["screen"] == "AI provisional" and x["old"] != x["new"], "screen")
    require(len(cases) == 7 and len({x["id"] for x in cases}) == 6, "source groups")
    controls = [x for x in bank if re.search(r"\bund\b", x["original"], re.I)]
    eligible = {x["id"] for x in controls}
    require((len(controls), len(eligible)) == (396, 77), "CPU-10 control coverage")
    coverage = dict(bank=len(bank), passages=len({p["id"] for p in bank}),
                    paired=len(controls), paired_sources=len(eligible),
                    selected_with_control=sum(x["id"] in eligible for x in cases),
                    selected_sources_with_control=len({x["id"] for x in cases} & eligible))
    require(len({x["chapter"] for x in cases}) == 3, "chapter coverage")
    old = lines(study / "generations.jsonl")
    new = lines(recovery / "remaining.jsonl")
    merged = lines(recovery / "generations.jsonl")
    check_resume(cases, old, new, merged)
    return cases, merged, coverage, read_patterns(study / "public/measure.py")


def check_resume(cases, old, new, merged):
    expected = [(s, p["index"], form, p["id"]) for s in SYSTEMS for p in cases for form in FORMS]
    actual = [(z["system"], z["index"], z["form"], z["id"]) for z in merged]
    require(len(old) == 17 and len(new) == 10 and actual == expected and len(set(actual)) == 28, "order")
    require(merged[:17] == old and merged[18:] == new, "saved rows changed")
    gap = merged[17]
    require(gap["error"] and gap["out"] == "" and gap["seconds"] is None and not gap["cap"], "gap")
    require(all(z["seconds"] > 0 and z["cap"] == (z["tokens"] >= 896)
                and z["source"] <= 2048 for z in old + new), "generation metadata")


def read_patterns(path):
    """Read the frozen vocabulary as literal data. Never load the archived Python module."""
    pin = load(HERE / "inputs.json")["public/measure.py"]
    source = path.read_bytes()
    require(hashlib.sha256(source).hexdigest() == pin, "scorer hash")
    fn = next(node for node in ast.parse(source).body
              if isinstance(node, ast.FunctionDef) and node.name == "cues")
    mapping = next(n for n in ast.walk(fn)
                   if isinstance(n, ast.Call) and getattr(n.func, "id", None) == "dict")
    patterns = {kw.arg: ast.literal_eval(kw.value) for kw in mapping.keywords}
    require(len(patterns) == 6 and all(isinstance(v, str) for v in patterns.values()), "lexicon")
    return patterns


def normalize(s):
    return " ".join(re.findall(r"[^\W_]+", s.casefold()))


def cues(s, patterns):
    text = normalize(s)
    return {k: bool(re.search(r"\b(?:" + pat + r")\b", text)) for k, pat in patterns.items()}


def evaluate(case, a, b, patterns):
    old, new = case["old"], case["new"]

    def good(row):
        return bool(row["out"].strip()) and not row["cap"] and not row["error"]

    def exclusive(row, want, other):
        flags = cues(row["out"], patterns)
        return good(row) and flags[want] and not flags[other]

    original = exclusive(a, old, new)
    edited = exclusive(b, new, old)
    valid = good(a) and good(b)
    # The per-edit condition is digest-pinned before reading the bank.
    fixed = re.compile(r"\b(?:" + case["fixed"] + r")\b")
    preserved = valid and all(fixed.search(normalize(x["out"])) for x in (a, b))
    return dict(original=original, edited=edited, switch=original and edited, preserved=preserved,
                joint=original and edited and preserved, identical=valid and a["out"] == b["out"],
                failed=not valid)


def contrasts(pairs, label):
    groups = defaultdict(list)
    table = Counter()
    for case, a, b in pairs:
        x, y = int(a[label]), int(b[label])
        table[f"{x}{y}"] += 1
        groups[case["chapter"], case["id"]].append(y-x)
    chapters = defaultdict(list)
    for (chapter, _), v in groups.items():
        chapters[chapter].append(mean(v))
    names = sorted(chapters)

    def estimate(sample):
        return mean(x for name in sample for x in chapters[name])

    rng = random.Random(42)
    dist = sorted(estimate(rng.choices(names, k=len(names))) for _ in range(10000))
    leave = [estimate([k for k in names if k != j]) for j in names]
    return dict(pair_table=dict(table), id_weighted_delta=estimate(names),
                chapter_interval=[dist[249], dist[9749]], leave_range=[min(leave), max(leave)])


def summarize(pairs):
    systems = {s: dict(n=len(pairs), **{field: sum(p[i][field] for p in pairs) for field in FIELDS})
               for i, s in enumerate(SYSTEMS, 1)}
    return dict(by_system=systems, chapters=len({p[0]["chapter"] for p in pairs}),
                sources=len({p[0]["id"] for p in pairs}),
                diagnostic={name: contrasts(pairs, name) for name in ("switch", "preserved", "joint")})


def replay(cases, merged, coverage, patterns, audit=None):
    it = iter(merged)
    arms = [[evaluate(p, next(it), next(it), patterns) for p in cases] for _ in SYSTEMS]
    pairs = list(zip(cases, *arms, strict=True))
    if audit:
        audit(pairs)
    complete = [p for p in pairs if not p[1]["failed"] and not p[2]["failed"]]
    return dict(primary=summarize(pairs), complete=summarize(complete), controls=coverage,
                caps=sum(z["cap"] for z in merged), errors=sum(bool(z["error"]) for z in merged),
                empty=sum(not z["out"].strip() for z in merged))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("data", "study", "recovery"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    print(json.dumps(replay(*verify(args.data, args.study, args.recovery)), indent=2, sort_keys=True))
