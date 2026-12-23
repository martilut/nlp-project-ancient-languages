"""Align A1 dev rows with the official serialization, then separate the pilot."""

from pathlib import Path
import json, csv, hashlib, sys, zipfile

P = Path("private")
DEV = Path("../../../data/local/meyer-dev.jsonl")
SHA = "f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72"


def setup(source, pilot):
    rows = [
        {k: r[k] for k in ("id", "chapter", "pages", "de", "en")}
        for r in map(json.loads, source.read_text().splitlines())
    ]
    data = "".join(json.dumps(r, ensure_ascii=False) + "\n" for r in rows).encode()
    assert hashlib.sha256(data).hexdigest() == SHA
    dev = {
        int(r["id"]): r["chapter"]
        for r in csv.DictReader(open("../../../data/meyer-splits.csv"))
        if r["split"] == "dev"
    }
    assert len(rows) == len(dev) == 98 and dev == {r["id"]: r["chapter"] for r in rows}
    if not DEV.exists():
        DEV.write_bytes(data)
    assert DEV.read_bytes() == data
    bundle = pilot / "Meyer-GLM-full-translation-12.zip"
    assert (
        hashlib.sha256(bundle.read_bytes()).hexdigest()
        == "bb2e4ce33e4cc01266683b264aefeae6b3156c60aa449d94e47ffeb1ed656ae1"
    )
    with zipfile.ZipFile(bundle) as z:
        requests = list(map(json.loads, z.read("requests.jsonl").splitlines()))
    first = {r["id"]: r["body"]["messages"][1]["content"] for r in requests}
    assert len(first) == 12 and first == {
        r["id"]: r["de"] for r in rows if r["id"] in first
    }
    src = [dict(id=r["id"], source=r["de"], pilot=r["id"] in first) for r in rows]
    (P / "sources.json").write_text(json.dumps(src, ensure_ascii=False))
    print(len(rows), sum(not r["pilot"] for r in src), len(set(dev.values())))


if __name__ == "__main__":
    setup(*map(Path, sys.argv[1:]))
