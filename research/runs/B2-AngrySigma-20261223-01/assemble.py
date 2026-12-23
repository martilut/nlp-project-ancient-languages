"""Combine frozen 12 and 86 disjoint translations into the evaluator's private CSV."""

import csv
import hashlib
import json
import sys
from functools import cache
from pathlib import Path

from fetch_models import repos
from setup_data import DEV, SHA, P


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def verified(pilot, file, manifest):
    checks = {
        p: h
        for h, p in (
            s.split(maxsplit=1) for s in (pilot / manifest).read_text().splitlines()
        )
    }
    path = pilot / file
    assert checks[file] == sha(path)
    return path


def glm_rows(pilot, new, first, remaining):
    old = verified(pilot, "private/glm-mt/translations.jsonl", "full.sha256")
    parsed = {}
    for ids, path in [(first, old), (remaining, new)]:
        rows = list(map(json.loads, path.read_text().splitlines()))
        assert len(rows) == len(ids) and {r["id"] for r in rows} == ids
        for r in rows:
            text = r["translation"]
            assert isinstance(text, str)
            parsed[r["id"]] = [
                {
                    "translation": text,
                    "limit": r["finish_reason"] in ("length", "max_tokens"),
                    "eos": r["finish_reason"] == "stop",
                }
            ]
    return parsed


def local_rows(pilot, root, name, first, remaining):
    from evaluation.fragmentation import measure
    from transformers import FSMTTokenizer, MarianTokenizer

    import local_mt

    pieces = local_mt.prepare(root)
    assert set(pieces) == remaining
    parsed = {}
    for i in first:
        rec = json.loads(
            verified(
                pilot, f"private/validated/{name}-{i}.json", "SHA256SUMS"
            ).read_text()
        )
        assert rec["id"] == i
        parsed[i] = [rec]
    for i, parts in pieces.items():
        parsed[i] = []
        for k, part in enumerate(parts):
            r = json.loads((P / name / f"{i}-{k}.json").read_text())
            assert (r["id"], r["part"], r["parts"]) == (i, k, len(parts))
            assert r["source_hash"] == hashlib.sha256(part.encode()).hexdigest()
            parsed[i].append(r)
    for records in parsed.values():
        for r in records:
            assert r["model"] == name and r["revision"] == repos[name][1]
    tok = (
        MarianTokenizer if name == "opus-mt-de-en" else FSMTTokenizer
    ).from_pretrained(root / name, local_files_only=True)

    @cache
    def encode(s):
        return tok.encode(s, add_special_tokens=False)

    return parsed, lambda s: measure(s, encode)["split_pct"]


def assemble(name, pilot, path):
    assert sha(DEV) == SHA
    dev = list(map(json.loads, DEV.read_text().splitlines()))
    sources = json.loads((P / "sources.json").read_text())
    first = {r["id"] for r in sources if r["pilot"]}
    remaining = {r["id"] for r in sources if not r["pilot"]}
    assert len(first) == 12 and len(remaining) == 86 and not first & remaining
    assert [(r["id"], r["source"]) for r in sources] == [
        (r["id"], r["de"]) for r in dev
    ]
    if name in ("glm", "glm-retry"):
        pred = glm_rows(pilot, path, first, remaining)
        split = None
    else:
        pred, split = local_rows(pilot, path, name, first, remaining)
    rows = []
    for r in dev:
        i = r["id"]
        parts = pred[i]
        result = {
            "id": i,
            "prediction": " ".join(s["translation"] for s in parts),
            "chapter": r["chapter"],
            "hit_limit": str(any(s["limit"] for s in parts)).lower(),
            "empty_part": str(any(not s["translation"].strip() for s in parts)).lower(),
        }
        if split:
            result["split_pct"] = split(r["de"])
        rows.append(result)
    file = P / f"predictions-{name}.csv"
    temp = file.with_suffix(".tmp")
    with temp.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    if file.exists():
        assert file.read_bytes() == temp.read_bytes()
        temp.unlink()
    else:
        temp.rename(file)
    print(
        file,
        sha(file),
        len(rows),
        "rows",
        "non-EOS IDs",
        [i for i, v in pred.items() if not all(p["eos"] for p in v)],
    )


if __name__ == "__main__":
    assemble(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
