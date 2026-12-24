"""Public consistency checks without private data or model weights."""

from collections import Counter
import csv
import json
import unittest
from pathlib import Path

from diagnostics import longest

HERE = Path(__file__).resolve().parent


class SourceCheck(unittest.TestCase):
    def test_overlap(self):
        self.assertEqual(longest("Foo, A-B c", "a b C!"), 3)
        self.assertEqual(longest("one two three", "one extra two three"), 2)
        self.assertEqual(longest("ä", "A\u0308"), 1)
        self.assertEqual(longest("", "empty response"), 0)

    def test_paired_rows(self):
        with (HERE.parents[2] / "data/meyer-splits.csv").open() as f:
            dev = {
                r["id"]: r["chapter"].split("_")[0]
                for r in csv.DictReader(f)
                if r["split"] == "dev"
            }
        with (HERE / "source-checks.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual(len({r["id"] for r in rows}), 24)
        self.assertEqual(
            Counter((r["weapon"], r["category"]) for r in rows),
            {
                (w, c): n
                for w in ("Sword", "Dusack", "Rapier")
                for c, n in (("side", 3), ("target", 3), ("detail", 2))
            },
        )
        for row in rows:
            self.assertEqual(dev[row["id"]], row["weapon"])
            for key in ("original", "edited", "paired", "stable_detail"):
                self.assertEqual(row[key], "1")
            for key in ("reverted", "unchanged_text"):
                self.assertEqual(row[key], "0")


class Registry(unittest.TestCase):
    def test_conditions(self):
        registry = json.loads((HERE.parents[2] / "docs/experiments.json").read_text())
        runs = [r for r in registry if r["id"].startswith(HERE.name + "-")]
        self.assertEqual(len(runs), 4)
        with (HERE / "aggregate.csv").open() as f:
            table = list(csv.DictReader(f))
        names = {
            "opus": "OPUS-MT",
            "wmt": "WMT19",
            "glm": "GLM 5.3 Flash",
            "glm-retry": "GLM 5.3 Flash (selective retries)",
        }
        for row in runs:
            key = row["id"].removeprefix(HERE.name + "-")
            records = [r for r in table if r["system"] == names[key]]
            groups = {r["sample"]: r for r in records}
            self.assertEqual(len(records), len(groups))
            self.assertEqual(
                int(groups["Pilot"]["n"]) + int(groups["New passages"]["n"]), 98
            )
            self.assertEqual(
                sum(int(r["n"]) for r in records if "_Ch" in r["sample"]), 98
            )
            self.assertEqual(int(groups["Unsplit"]["n"]), 95)
            for field in ("chrF", "chrFpp", "BLEU", "flagged", "n"):
                self.assertEqual(
                    float(groups["All development"][field]), round(row[field], 3)
                )
            self.assertEqual(
                int(groups["All development"]["limits"]),
                {"opus": 5, "wmt": 1, "glm": 7, "glm-retry": 3}[key],
            )
            self.assertTrue((HERE.parents[2] / row["evidence"]).is_file())


if __name__ == "__main__":
    unittest.main()
