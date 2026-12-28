"""Generate one self-contained local review file. No public text or answer key."""

import sys
import json
import hashlib
import re
import os
from pathlib import Path
from study import HASH, sha, HERE


def span(s, i, j):
    return [len(s[:n].encode("utf-16-le")) // 2 for n in (i, j)]


def focus(s, i):
    m = list(re.finditer(r"[^\W\d_]+", s))[i]
    return span(s, m.start(), m.end())


def highlight(a, b):
    i = len(os.path.commonprefix([a, b]))
    j = len(os.path.commonprefix([a[i:][::-1], b[i:][::-1]]))
    return span(a, i, len(a) - j)


def build(root):
    def read(name):
        key = "CPU-26-review-final/" + name + ".json"
        if sha(root / key) != HASH[key]:
            raise ValueError(key)
        return json.loads((root / key).read_text())

    items = []

    def add(group, title, sources, guide, fields):
        items.append(
            dict(
                group=group,
                label=title,
                sources=sources,
                guide=guide,
                fields=fields + [["Evidence or uncertainty"]],
            )
        )

    choices = ["Same meaning", "Different meaning", "Insufficient context"]

    def pair(group, k, rows):
        parts = [
            [f"{letter} · {r['id']}", r["source"], focus(r["source"], r["position"])]
            for letter, r in zip("AB", rows, strict=True)
        ]
        add(
            group,
            k,
            parts,
            "Describe each highlighted use. Separate a change of grammatical form from a change of fencing sense.",
            [["Interpretation A"], ["Interpretation B"], ["Comparison", choices]],
        )

    ctx = read("contexts")
    for a, b in zip(ctx[::2], ctx[1::2], strict=True):
        assert a["term"] == b["term"]
        pair("Contexts", a["term"], [a, b])
    for r in read("changes"):
        a, b = r["original"], r["modified"]
        add(
            "Changes",
            str(r["id"]),
            [["Original", a, highlight(a, b)], ["Proposed edit", b, highlight(b, a)]],
            "Check grammar and technical plausibility. Describe the affected instruction and any unintended changes.",
            [
                ["Single plausible change?", ["Yes", "No", "Uncertain"]],
                ["Effect on technique"],
            ],
        )
    for r in read("actions"):
        add(
            "Actions",
            str(r["id"]),
            [["German source", r["source"]]],
            "Number events in order. Write unstated for missing information.",
            [
                ["Actor, action and target"],
                ["Direction, weapon and edge"],
                ["Count, timing and negation"],
                ["Tactical purpose"],
            ],
        )
    for i, r in enumerate(read("evidence")):
        parts = [["Query · " + r["term"], " ".join(r["query"])]]
        fields = []
        for j, c in enumerate(r["candidates"]):
            label = "Candidate " + chr(65 + j)
            parts.append([label, c["source"]])
            fields.extend(
                [
                    [label + " relevance", ["Useful", "Unhelpful", "Uncertain"]],
                    [label + " sense", choices],
                ]
            )
        add(
            "Evidence",
            f"{i + 1} · {r['term']}",
            parts,
            "Judge each passage against the query. A shared spelling need not imply the same meaning.",
            fields,
        )
    train = {
        r["id"]: r["de"] for r in map(json.loads, (root / "meyer-train.jsonl").open())
    }
    for r in json.loads((root / "CPU-27-replay/contrasts.json").read_text()):
        rows = []
        for letter in "ab":
            i, j, *_ = r[letter][1]
            rows.append(dict(id=i, source=train[i], position=j))
        pair("Same spelling", r["form"], rows)
    return items


def render(items):
    key = hashlib.sha256(json.dumps(items, sort_keys=True).encode()).hexdigest()[:16]
    data = json.dumps(dict(items=items, id=key), ensure_ascii=False).replace(
        "<", "\\u003c"
    )
    return (HERE / "reviewer.html").read_text().replace("PACKET_JSON", data)


if __name__ == "__main__":
    root = Path(sys.argv[1])
    os.umask(0o077)
    items = build(root)
    with (root / "CPU-27-replay" / "review.html").open("x") as f:
        f.write(render(items))
    print(len(items))
