"""Populate the private cache. No credentials or GitHub writes."""

import csv
import json
import subprocess
import time
from pathlib import Path
from urllib.parse import urlencode

ROOT = Path(__file__).resolve().parent
RAW = ROOT / "private/raw"
DATA = ROOT.parents[2] / "data"
API = "https://www.wiktenauer.com/api.php?"


def fetch(name, url):
    path = RAW / name
    if not path.exists():
        tmp = path.with_suffix(path.suffix + ".part")
        subprocess.run(
            ["curl", "-fsSL", "--max-time", "65", "--retry", "2", url, "-o", str(tmp)], check=True
        )
        if path.suffix == ".json":
            data = json.loads(tmp.read_bytes())
            if "error" in data or "continue" in data:
                raise ValueError(str(data.get("error", data.get("continue"))))
        tmp.replace(path)
        time.sleep(0.6)
    return path


def page_revisions():
    with (ROOT / "results/page_revisions.csv").open(encoding="utf-8") as f:
        return {int(r["page"]): int(r["revision"]) for r in csv.DictReader(f)}


def main():
    RAW.parent.mkdir(mode=0o700, exist_ok=True)
    RAW.mkdir(mode=0o700, parents=True, exist_ok=True)
    fetch("meyer.json", API + "action=parse&oldid=168318&prop=text&format=json")
    pinned = page_revisions()
    pages = sorted(pinned)
    for i in range(0, len(pages), 25):
        batch = pages[i : i + 25]
        query = {
            "action": "query",
            "prop": "revisions",
            "rvprop": "ids|content",
            "rvslots": "main",
            "formatversion": 2,
            "format": "json",
        }
        query["revids"] = "|".join(str(pinned[n]) for n in batch)
        path = fetch(f"sections-{batch[0]}.json", API + urlencode(query))
        print(path.name, len(json.loads(path.read_bytes())["query"]["pages"]), flush=True)
    fetch("lund.json", API + "action=parse&oldid=164492&prop=text%7Crevid&format=json")


if __name__ == "__main__":
    main()
