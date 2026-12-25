"""Rescore all eight prediction CSVs and regenerate scores.csv without a GPU."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(ROOT))
from evaluation.translation_metrics import DEV, DIGEST, compare, evaluate, matches, read

F1 = json.loads((HERE.parent / "Meyer-01/results.json").read_text())["models"]["F1"]
RUNS = [f"QDUEL-0{i}" for i in range(1, 5)]
COLUMNS = ("run stage exclude_overlap_words n chrF chrFpp BLEU flagged "
           "vs_base vs_base_low95 vs_base_high95 vs_F1_unpaired "
           "vs_01 vs_01_low95 vs_01_high95").split()


def check(condition, message):
    if not condition:
        raise ValueError(message)


def verify_files(fits, adapters):
    """The original results and adapters can reside in separate private archives."""
    expected = {"base.csv", "tuned.csv", "config.json", "metrics.json", "tokens.json", "loss.csv",
                "fit/adapter_model.safetensors", "fit/adapter_config.json"}
    seen = set()
    for line in (HERE / "artifacts.sha256").read_text().splitlines():
        digest, filename = line.split()
        name, relative = filename.split("/", 1)
        check(name in RUNS and filename not in seen and ".." not in Path(filename).parts, filename)
        seen.add(filename)
        folder = adapters if relative.startswith("fit/") else fits
        if folder is not None:
            with (folder / filename).open("rb") as stream:
                check(hashlib.file_digest(stream, "sha256").hexdigest() == digest, filename)
    check(all(f"{r}/{p}" in seen for r in RUNS for p in expected), "Incomplete artifact index")


def paired(rows, left, right):
    def texts(system):
        return [system[r["id"]]["prediction"] for r in rows]
    return compare(texts(left), texts(right), [r["en"] for r in rows], [r["chapter"] for r in rows])


def interval(row, label, result):
    row[label] = result["delta_chrF"]
    row[label + "_low95"], row[label + "_high95"] = result["interval95"]


def rescore(fits, published):
    check(hashlib.sha256(DEV.read_bytes()).hexdigest() == DIGEST, "Development hash mismatch")
    rows = list(map(json.loads, DEV.read_text().splitlines()))
    index = {r["id"]: r for r in rows}
    panels = {"": rows}
    for k in (8, 10):
        drop = matches(k)
        panels[str(k)] = [r for r in rows if r["id"] not in drop]
    check([len(p) for p in panels.values()] == [98, 89, 97], "Coverage mismatch")
    table, systems = [], {}
    for run in RUNS:
        folder = fits / run
        cfg = json.loads((folder / "config.json").read_text())
        public = json.loads((HERE.parent / run / "aggregate.json").read_text())
        check(cfg["args"] == dict(F1["config"]["args"], run=run)
              and all(cfg[k] == F1["config"][k] for k in ("dev", "train", "subset"))
              and cfg["script"] == public["training_script_sha256"], f"{run} configuration")
        with (folder / "loss.csv").open(newline="") as stream:
            log = list(csv.DictReader(stream))
        check(len(log) == (121 if run == RUNS[3] else 484)
              and all(r["epoch"] == "0" and int(r["step"]) == i and math.isfinite(float(r["loss"]))
                      for i, r in enumerate(log)), f"{run} incomplete training log")
        logged = json.loads((folder / "metrics.json").read_text())
        if published:
            check(logged == public["measurements"], f"{run} published metrics")
            check(json.loads((folder / "tokens.json").read_text()) == public["token_counts"], run)
        for stage in ("base", "tuned"):
            system = systems[run, stage] = read(folder / (stage + ".csv"), index)
            scores, flags, _ = evaluate(rows, system)
            check(scores["flags"] == logged[stage]["flags"], f"{run} {stage} flags")
            for cutoff, panel in panels.items():
                values = scores["excluding_overlap"][cutoff] if cutoff else scores
                stored = logged[stage]["excluding_overlap"][cutoff] if cutoff else logged[stage]
                row = dict(run=run, stage=stage, exclude_overlap_words=cutoff)
                for key in ("n", "chrF", "chrFpp", "BLEU"):
                    check(abs(values[key] - stored[key]) < 1e-8, f"{run} {stage} {key}")
                    row[key] = values[key]
                if not cutoff:
                    row["flagged"] = sum(bool(v) for v in flags.values())
                if stage == "tuned":
                    interval(row, "vs_base", paired(panel, systems[run, "base"], system))
                    if not cutoff:
                        row["vs_F1_unpaired"] = row["chrF"] - F1["tuned"]["chrf"]
                    if run != RUNS[0]:
                        result = paired(panel, systems[RUNS[0], "tuned"], system)
                        interval(row, "vs_01", result)
                        if published:
                            check(result == public["paired_vs_01"][cutoff or "all"], f"{run} paired")
                table.append(row)
    control = [systems[r, "base"] for r in (RUNS[0], RUNS[3])]
    same = all(control[0][i]["prediction"] == control[1][i]["prediction"] for i in index)
    print("Identical 01/04 controls:", same, file=sys.stderr)
    if published:
        check(same, "Published control mismatch")
    contrast = paired(rows, systems[RUNS[1], "tuned"], systems[RUNS[2], "tuned"])
    print("03 minus 02:", json.dumps(contrast), file=sys.stderr)
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("fits", type=Path, help="Parent of the four QDUEL-XX directories")
    parser.add_argument("--published", action="store_true", help="Require original results and scores")
    parser.add_argument("--adapters", type=Path, help="Also verify original adapters under this fits root")
    args = parser.parse_args()
    if args.adapters and not args.published:
        parser.error("--adapters requires --published")
    if args.published:
        verify_files(args.fits, args.adapters)
    table = rescore(args.fits, args.published)
    if args.published:
        with (HERE / "scores.csv").open(newline="") as stream:
            reference = list(csv.DictReader(stream))
        for row, expected in zip(table, reference, strict=True):
            for key in COLUMNS:
                value = row.get(key, "")
                ok = expected[key] == value if isinstance(value, str) else abs(float(expected[key]) - value) < 1e-8
                check(ok, f"{row['run']} {row['stage']} {key} mismatch")
        print("Verified 24 rows. Adapter checks:", bool(args.adapters), file=sys.stderr)
    writer = csv.DictWriter(sys.stdout, COLUMNS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(table)


if __name__ == "__main__":
    main()
