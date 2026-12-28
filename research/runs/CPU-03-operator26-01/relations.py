"""Rescore saved CSVs with CPU-03 and paired chapter uncertainty. No inference."""
from pathlib import Path
import argparse
import hashlib
import json
import sys
import time

import numpy as np

RUNS = Path(__file__).resolve().parents[1]
CPU = RUNS.parent / "cpu26"
sys.path.insert(0, str(CPU))
from common import HASH
from cpu03 import evaluate
from evaluation.translation_metrics import read

NAMES = ["QDUEL-0" + str(i) for i in range(1, 5)] + [
    "S4-Q42-" + x for x in ("10", "25", "50", "75")
]


def pins():
    result = {k: HASH[k] for k in ("meyer-train.jsonl", "meyer-dev.jsonl")}
    for run in ("QDUEL-01", "S4-AngrySigma-20261225-01"):
        for line in (RUNS / run / "artifacts.sha256").read_text().splitlines():
            h, k = line.split(maxsplit=1)
            if k.endswith(("/base.csv", "/tuned.csv")):
                if k in result and result[k] != h:
                    raise ValueError("Inconsistent digest")
                result[k] = h
    return result


def chapter_counts(rows, passages, chapters):
    # For each chapter sum TP and the denominator of micro F1 before division.
    sums = np.zeros((len(chapters), 2), dtype=np.int64)
    for row in rows:
        idx = chapters.index(passages[row["id"]]["chapter"])
        sums[idx] += (len(row["matched"]), len(row["reference"]) + len(row["output"]))
    return sums


def f1(counts):
    if (counts[:, 1] == 0).any():
        raise ValueError("Undefined micro F1")
    return 2.0 * counts[:, 0] / counts[:, 1]


def paired(before, after, draws):
    n = len(before)
    weights = np.vstack((np.ones(n, int), 1 - np.eye(n, dtype=int), draws))
    left, right = weights @ before, weights @ after
    valid = (left[:, 1] > 0) & (right[:, 1] > 0)
    if not valid[:n+1].all() or not valid[n+1:].any():
        raise ValueError("Undefined observed, leave-one-out or bootstrap sample")
    delta = f1(right[valid]) - f1(left[valid])
    return dict(
        undefined_draws=int((~valid).sum()),
        delta=float(delta[0]),
        loocv_range=[float(f(delta[1 : n + 1])) for f in (min, max)],
        interval95=np.percentile(delta[n + 1 :], [2.5, 97.5]).tolist(),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("data", type=Path)
    parser.add_argument("archive", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    start = time.process_time()
    expected = pins()
    hashes = {}

    def verify(root, name):
        path = root / name
        hashes[name] = hashlib.sha256(path.read_bytes()).hexdigest()
        if hashes[name] != expected[name]:
            raise ValueError("Input hash mismatch " + name)
        return path

    train, dev = [
        [json.loads(row) for row in verify(args.data, name).read_bytes().splitlines()]
        for name in ("meyer-train.jsonl", "meyer-dev.jsonl")
    ]
    if len(train) != 484 or len(dev) != 98 or len({r["id"] for r in train + dev}) != 582:
        raise ValueError("Frozen split mismatch")
    refs = {r["id"]: r for r in dev}
    chapters = sorted({r["chapter"] for r in dev})
    n = len(chapters)
    draws = np.random.default_rng(42).multinomial(n, np.full(n, 1 / n), size=10000)
    systems, grouped = {}, {}
    for run in NAMES:
        rec = systems[run] = {}
        for stage in ("base", "tuned"):
            path = verify(args.archive, run + "/" + stage + ".csv")
            saved = read(path, refs)
            rec[stage], per = evaluate(dev, saved)
            counts = grouped[run, stage] = chapter_counts(per, refs, chapters)
            if rec[stage]["all"]["f1"] != round(float(f1(counts.sum(0, keepdims=True))[0]), 4):
                raise ValueError("Micro F1 mismatch")
            rec[stage]["empty"] = sum(not r["prediction"].strip() for r in saved.values())
            rec[stage]["limits"] = sum(r["hit_limit"].lower() in ("true", "1") for r in saved.values())
        rec["paired"] = paired(grouped[run, "base"], grouped[run, "tuned"], draws)
    summary = dict(
        inputs=hashes, chapters=n, seed=42, draws=len(draws), ids=len(dev), systems=systems,
        tuned_half_minus_full=paired(grouped["QDUEL-01", "tuned"], grouped["S4-Q42-50", "tuned"], draws),
        tuned_03_minus_01=paired(grouped["QDUEL-01", "tuned"], grouped["QDUEL-03", "tuned"], draws),
    )
    args.output.mkdir(mode=0o700)
    (args.output / "summary.json").write_text(json.dumps(summary, indent=2, allow_nan=False) + "\n")
    print("CPU seconds", round(time.process_time() - start, 2))


if __name__ == "__main__":
    main()
