"""Rebuild both private QDUEL workspaces in one fresh, ignored directory."""
import argparse
import csv
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
OVERLAP = Path("research/runs/A1-yaiiov-20261223-01/results/overlap.csv")


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def stage(name):
    if not re.fullmatch(r"[a-zA-Z0-9][a-zA-Z0-9_-]*", name):
        raise ValueError("Choose a fresh directory name under data/local")
    work = ROOT / "data/local" / name
    frozen = json.loads((HERE.parent / "Meyer-01/results.json").read_text())["models"]["F1"]
    for part in ("train", "dev"):
        if digest(ROOT / f"data/local/meyer-{part}.jsonl") != frozen["config"][part]:
            raise ValueError(f"Frozen {part} split mismatch")
    for run in range(1, 5):
        public = json.loads((HERE.parent / f"QDUEL-{run:02}/aggregate.json").read_text())
        script = "baseline.py" if run == 1 else "fit.py"
        if digest(HERE / "replay" / script) != public["training_script_sha256"]:
            raise ValueError(f"Training script mismatch for {script}")
    work.mkdir(mode=0o700, exist_ok=False)
    for file in ("baseline.py", "fit.py", "prepare.py", "validate.py", "smoke.py",
                 "requirements.txt", "launch.sh", "views.sha256"):
        shutil.copyfile(HERE / "replay" / file, work / file)
    # Copy only the scorer and the train/dev overlap metadata used for this study.
    for module in ("__init__", "expert_annotation", "failure_detection", "terminology",
                   "overlap_analysis", "statistical_tests", "translation_metrics"):
        dest = work / "evaluation" / (module + ".py")
        dest.parent.mkdir(exist_ok=True)
        shutil.copyfile(ROOT / "evaluation" / dest.name, dest)
    (work / OVERLAP).parent.mkdir(parents=True)
    with (ROOT / OVERLAP).open(newline="") as src, (work / OVERLAP).open("w", newline="") as dst:
        out = csv.DictWriter(dst, ["b", "group_a", "group_b", "strict_words"], extrasaction="ignore")
        out.writeheader()
        out.writerows(r for r in csv.DictReader(src) if (r["group_a"], r["group_b"]) == ("train", "dev"))
    (work / "data/local").mkdir(parents=True)
    for path in ("data/phase1.md", "data/local/meyer-train.jsonl", "data/local/meyer-dev.jsonl"):
        shutil.copyfile(ROOT / path, work / path)
    (work / "f1.json").write_text(json.dumps({k: frozen[k] for k in ("config","base","tuned")}, indent=2))
    subprocess.run([sys.executable, "-B", "prepare.py"], cwd=work, check=True)
    for line in (work / "views.sha256").read_text().splitlines():
        expected, file = line.split()
        if digest(work / file) != expected:
            raise ValueError(f"Rebuilt input differs from original: {file}")
    files = sorted(p for p in work.rglob("*") if p.is_file())
    with (work / "SHA256SUMS").open("x") as out:
        for path in files:
            print(digest(path), path.relative_to(work), file=out)
    print("Verified both runners, both splits and all seven generated inputs in", work)


if __name__ == "__main__":
    os.umask(0o077)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("name", help="New folder name inside data/local")
    stage(parser.parse_args().name)
