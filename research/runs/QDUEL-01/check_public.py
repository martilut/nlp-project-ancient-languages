"""Cross-check the four public reports with no private files or ML dependencies."""
import csv
import hashlib
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]


def require(condition, label):
    if not condition:
        raise ValueError(f"Inconsistent public evidence: {label}")


def main():
    registry = json.loads((ROOT / "docs/experiments.json").read_text())
    reference = json.loads((HERE.parent / "Meyer-01/results.json").read_text())["models"]["F1"]
    with (HERE / "scores.csv").open(newline="") as stream:
        rows = list(csv.DictReader(stream))
    require(len(rows) == 24, "table length")
    configs = json.loads((HERE / "configs.json").read_text())
    for number in range(1, 5):
        name = f"QDUEL-{number:02}"
        report = json.loads((HERE.parent / name / "aggregate.json").read_text())
        entry, = [e for e in registry if e["id"] == name]
        require(report["run"] == name and entry["n"] == 98, name)
        require(entry["evidence"] == f"research/runs/{name}/report.md", name)
        script = HERE / "replay" / ("baseline.py" if number == 1 else "fit.py")
        require(hashlib.sha256(script.read_bytes()).hexdigest() == report["training_script_sha256"], name)
        require(configs[name]["script"] == report["training_script_sha256"], name)
        require(configs[name]["args"] == dict(reference["config"]["args"], run=name), name)
        metrics = report["measurements"]
        for stage in ("base", "tuned"):
            key_id = name if stage == "tuned" else name + "-base"
            entry, = [e for e in registry if e["id"] == key_id]
            require(entry["n"] == 98 and entry["evidence"] == f"research/runs/{name}/report.md", key_id)
            for cutoff, size in (("", 98), ("8", 89), ("10", 97)):
                row, = [r for r in rows if r["run"] == name and r["stage"] == stage
                        and r["exclude_overlap_words"] == cutoff]
                values = metrics[stage]
                if cutoff:
                    values = values["excluding_overlap"][cutoff]
                require(values["n"] == int(row["n"]) == size, name)
                for key in ("chrF", "chrFpp", "BLEU"):
                    require(values[key] == float(row[key]), (name, stage, cutoff, key))
                    if not cutoff:
                        require(entry[key] == values[key], (name, key))
                if not cutoff:
                    require(int(row["flagged"]) == entry["flagged"], key_id)
                if stage != "tuned":
                    continue
                if not cutoff:
                    require(abs(float(row["vs_F1_unpaired"]) - values["chrF"] +
                                reference["tuned"]["chrf"]) < 1e-8, name)
                comparisons = {"vs_base": metrics["sensitivity"][cutoff] if cutoff else metrics["paired"]}
                if number > 1:
                    comparisons["vs_01"] = report["paired_vs_01"][cutoff or "all"]
                for key, result in comparisons.items():
                    observed = [float(row[key + suffix]) for suffix in ("", "_low95", "_high95")]
                    require(observed == [result["delta_chrF"], *result["interval95"]], (name, cutoff, key))
        print(name, "consistent with registry, script hash and six score rows")


if __name__ == "__main__":
    main()
