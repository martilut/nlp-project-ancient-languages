"""Bind a second, reviewed stream to the frozen C4 development rows."""

import csv
import hashlib
import json
import re
from pathlib import Path

from . import translation_metrics as c4


def digest(value):
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"), allow_nan=False)
    return hashlib.sha256(encoded.encode()).hexdigest()


def source_hash(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def development():
    raw = c4.DEV.read_bytes()
    if hashlib.sha256(raw).hexdigest() != c4.DIGEST:
        raise ValueError("Unexpected development file")
    return [json.loads(line) for line in raw.splitlines()]


def select(rows, subset=None):
    """Declare coverage separately from the observed references and outputs."""
    index = {r["id"]: r for r in rows}
    if not index or len(index) != len(rows):
        raise ValueError("Empty manifest or duplicate passage ID")
    if subset is None:
        return "full", dict(sorted(index.items()))
    spec = json.loads(Path(subset).read_text(encoding="utf-8"))
    if not isinstance(spec, dict) or set(spec) != {"name", "ids"}:
        raise ValueError("Expected subset fields name and ids")
    name, ids = spec["name"], spec["ids"]
    if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9_-]+", name) or name == "full":
        raise ValueError("Supply a distinct subset name")
    if (
        not isinstance(ids, list)
        or not ids
        or any(type(i) is not int for i in ids)
        or len(set(ids)) != len(ids)
        or not set(ids) < index.keys()
    ):
        raise ValueError("Expected distinct IDs forming a proper development subset")
    return name, {i: index[i] for i in sorted(ids)}


def additional(path, index, first):
    """Read one complete lineage. Check provenance declarations before scoring."""
    required = {"id", "chapter", "source_sha256", "lineage", "version", "reference"}
    texts = {}
    editions = set()
    with Path(path).open(encoding="utf-8-sig", newline="") as stream:
        reader = csv.DictReader(stream, strict=True)
        fields = reader.fieldnames or []
        if set(fields) != required or len(fields) != len(required):
            raise ValueError("Expected one column each for " + ", ".join(sorted(required)))
        for row in reader:
            if None in row or any(not v or not v.strip() for v in row.values()):
                raise ValueError(f"Missing, extra or blank cell on line {reader.line_num}")
            if not row["id"].isascii() or not row["id"].isdecimal():
                raise ValueError("Invalid reference ID")
            i = int(row["id"])
            if i not in index or i in texts:
                raise ValueError(f"Unknown or duplicate reference ID {i}")
            source = index[i]
            if (
                source["chapter"] != row["chapter"]
                or source_hash(source["de"]) != row["source_sha256"]
            ):
                raise ValueError(f"Reference alignment mismatch at {i}")
            lineage = row["lineage"]
            if not re.fullmatch(r"[a-z0-9][a-z0-9_-]*", lineage) or lineage == first:
                raise ValueError("Expected a distinct lowercase lineage ID")
            editions.add((lineage, row["version"]))
            texts[i] = row["reference"]
    if len(editions) != 1 or texts.keys() != index.keys():
        raise ValueError("Supply a single edition covering all selected IDs")
    lineage, version = editions.pop()
    return lineage, version, [texts[i] for i in index]
