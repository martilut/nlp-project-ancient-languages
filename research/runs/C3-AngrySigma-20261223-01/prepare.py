"""Build source-only inputs for the paired pilot. Run from this directory."""

import csv
import hashlib
import json
import math
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

P = Path("private")
MANIFEST = Path("../../../data/meyer-splits.csv")
INPUT_SHA256 = "dbdb1c65146505e58614c872dc2ad101b4ddced3d70c9b8bb2e50c91e0f746b2"
WEAPONS = ("Sword", "Dusack", "Rapier")


def read_csv(path):
    with open(path, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def tokens(text):
    return re.findall(r"[^\W_]+", text)


def fold(word):
    s = unicodedata.normalize("NFD", word.casefold())
    return "".join(c for c in s if not unicodedata.combining(c)).translate(
        str.maketrans("vj", "ui")
    )


def grams(w):
    w = "^" + w + "$"
    return {w[i : i + 3] for i in range(len(w) - 2)}


def retrieve(query, focus, training):
    # Rank individual occurrences. Keep one window per training ID.
    q = list(map(fold, tokens(query)))
    cue = list(map(fold, tokens(focus)))
    assert q.count(cue[0]) >= 1
    pos = next(i for i in range(len(q)) if q[i : i + len(cue)] == cue)
    context = set(q[max(0, pos - 12) : pos + len(cue) + 12]) - set(cue)
    df = Counter(t for _, _, ts in training for t in set(ts))
    weights = {t: math.log((len(training) + 1) / (df[t] + 1)) for t in context}
    focus_grams = grams("".join(cue))
    candidates = []
    for rid, words, ts in training:
        best = None
        for i in range(len(ts)):
            for width in sorted({1, len(cue)}):
                if i + width > len(ts):
                    continue
                g = grams("".join(ts[i : i + width]))
                sim = 2 * len(g & focus_grams) / (len(g) + len(focus_grams))
                if sim < 0.4:
                    continue
                window = set(ts[max(i - 12, 0) : i + width + 12])
                common = sum(weights[t] for t in sorted(context & window))
                score = 0.75 * sim + 0.25 * common / max(
                    sum(weights[t] for t in sorted(weights)), 1
                )
                item = (round(score, 8), -i, width)
                if best is None or item > best:
                    best = item
        if best:
            score, offset, width = best
            start, end = max(0, -offset - 27), min(len(ts), -offset + width + 27)
            candidates.append(
                {
                    "train_id": rid,
                    "start": start,
                    "end": end,
                    "rank_score": score,
                    "de": " ".join(words[start:end]),
                }
            )
    return sorted(candidates, key=lambda x: (-x["rank_score"], x["train_id"]))[:3]


def heldout(manifest):
    # Round-robin by chapter. Use only printed chapter label and source ID.
    selected = []
    for weapon in WEAPONS:
        rows = [
            r
            for r in manifest
            if r["split"] == "test" and r["chapter"].startswith(weapon + "_")
        ]
        order = sorted(rows, key=lambda r: digest("C3-23/" + r["id"]))
        counts = Counter()
        for _ in range(8):
            row = min(order, key=lambda r: counts[r["chapter"]])
            counts[row["chapter"]] += 1
            order.remove(row)
            selected.append({k: row[k] for k in ("id", "chapter", "pages")})
    return selected


def main(source):
    P.mkdir(mode=0o700, exist_ok=True)
    assert (
        hashlib.sha256(MANIFEST.read_bytes()).hexdigest()
        == "69a6f074fc22ba01a0cfb7a7a254646724629ccd96f9cfdce0cb82b24d8e64c3"
    )
    manifest = read_csv(MANIFEST)
    selected = heldout(manifest)
    assert (
        len({r["id"] for r in selected}) == 24
        and len({r["chapter"] for r in selected}) == 10
    )
    assert selected == read_csv("selection.csv")
    data = {}
    for group in ("train", "dev"):
        records = {}
        with (source / f"meyer-{group}.jsonl").open(encoding="utf-8") as f:
            for line in f:
                obj = json.loads(line)
                records[int(obj["id"])] = obj["de"]
        assert set(records) == {int(r["id"]) for r in manifest if r["split"] == group}
        data[group] = records
    training = [
        (i, tokens(t), list(map(fold, tokens(t)))) for i, t in data["train"].items()
    ]
    chapters = {int(r["id"]): r["chapter"] for r in manifest}
    cases, log, spans = [], [], []
    for row in read_csv("spans.csv"):
        i = int(row["id"])
        target = data["dev"][i]
        assert digest(target) == row["source_sha256"]
        term = target[int(row["start"]) : int(row["end"])]
        assert target.count(term) == 1, (i, term, target.count(term))
        start = target.index(term)
        matches = retrieve(target, term, training)
        assert matches, i
        weapon = chapters[i].split("_")[0]
        spans.append(
            {
                "id": i,
                "chapter": chapters[i],
                "start": start,
                "end": start + len(term),
                "source_sha256": digest(target),
            }
        )
        cases.append(
            {
                "id": i,
                "weapon": weapon,
                "source": target,
                "focus": term,
                "context": matches,
            }
        )
        for rank, m in enumerate(matches, 1):
            log.append(
                dict(id=i, rank=rank, **{k: v for k, v in m.items() if k != "de"})
            )
    assert Counter(r["weapon"] for r in cases) == {w: 4 for w in WEAPONS}
    assert len({c["id"] for c in cases}) == 12
    for filename, rows in [("retrieval.csv", log), ("spans.csv", spans)]:
        assert [{k: str(v) for k, v in row.items()} for row in rows] == read_csv(
            filename
        )
    payload = json.dumps(cases, ensure_ascii=False, indent=2)
    assert digest(payload) == INPUT_SHA256
    (P / "inputs.json").write_text(payload, encoding="utf-8")
    print(
        len(cases),
        "development cases",
        len(log),
        "training windows",
        len(selected),
        "held-out IDs",
    )


if __name__ == "__main__":
    main(Path(sys.argv[1]))
