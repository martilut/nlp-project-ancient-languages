"""Audit the A1 API route using phase 1 text normalization and frozen IDs."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[3]
DATA = ROOT / "data"
sys.path.insert(0, str(DATA))
from meyer_inventory import plain


def require(ok, label):
    if not ok:
        raise ValueError(label)


def extract(parsed):
    require(parsed["revid"] == 168318 and parsed["title"] == "Joachim Meyer", "Wrong revision")
    # At revision 168318 the API fragment lacks two rows of the full HTML (A1).
    for pos, row in enumerate(re.findall(r"<tr\b[^>]*>(.*?)</tr>", parsed["text"]["*"], re.S), 3):
        cells = re.findall(r"<td\b[^>]*>(.*?)</td>", row, re.S)
        de = [c for c in cells if "_1570.pdf/" in c]
        en = [c for c in cells if "Garber_" in c]
        if len(de) != 1 or len(en) != 1 or de == en:
            continue
        chapter = re.search(r"Garber_([A-Za-z0-9_%]+?)_2023", en[0])
        pages = list(dict.fromkeys(re.findall(r"_1570.pdf/(\d+)", de[0])))
        if not (chapter and pages):
            continue
        a, b = plain(de[0]), plain(en[0])
        if min(sum(map(str.isalpha, s)) for s in (a, b)) >= 50:
            yield dict(id=pos, chapter=chapter[1], pages=" ".join(pages), de=a, en=b)


def digest(content):
    return hashlib.sha256(content).hexdigest()


def rebuild(source, out):
    with (DATA / "meyer-splits.csv").open() as f:
        manifest = list(csv.DictReader(f))
    rows = list(extract(json.loads(source.read_bytes())["parse"]))
    require(len(rows) == len(manifest) == 742, "Candidate count")
    pairs = repr([(r["de"], r["en"]) for r in rows]).encode()
    require(digest(pairs) == "dea5d69f6b25225ffec78a90a49a9c53a699c659567535c0327b8f78d9fffeec", "Text drift")
    cfg = json.loads((ROOT / "research/runs/Meyer-01/results.json").read_text())["models"]["F1"]["config"]
    grouped = {"train": [], "dev": []}
    for r, m in zip(rows, manifest, strict=True):
        require((r["id"], r["chapter"], r["pages"]) == (int(m["id"]), m["chapter"], m["pages"]), "Manifest drift")
        if m["split"] in grouped:
            grouped[m["split"]].append(json.dumps(r, ensure_ascii=False) + "\n")
    files = {k: "".join(v).encode() for k, v in grouped.items()}
    for k, content in files.items():
        require(digest(content) == cfg[k], f"Wrong {k} hash")
    out.mkdir(mode=0o700, exist_ok=False)
    for k, content in files.items():
        (out / f"meyer-{k}.jsonl").write_bytes(content)
        print(k, len(grouped[k]), digest(content))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("json", type=Path)
    parser.add_argument("new_private_dir", type=Path)
    args = parser.parse_args()
    rebuild(args.json, args.new_private_dir)
