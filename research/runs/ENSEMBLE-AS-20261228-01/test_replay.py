"""Public fixtures. No project data or model calls required."""
import json
from pathlib import Path
from unittest import TestCase

from replay import agree, select, RUNS


class VoteTests(TestCase):
    def test_symmetric(self):
        a, b = "one word", "one much longer sentence"
        self.assertAlmostEqual(agree(a, b), agree(b, a))

    def test_id_tie_independent_of_order(self):
        candidates = {"03": "green hill", "02": "green hill", "04": "blue lake"}
        self.assertEqual(select(candidates), ("02", True))
        self.assertEqual(select(dict(reversed(candidates.items()))), ("02", True))

    def test_outlier_not_selected(self):
        candidates = {"01": "sun", "02": "red book", "03": "red books", "04": "red book"}
        self.assertEqual(select(candidates), ("02", True))

    def test_empty_and_singleton(self):
        self.assertEqual(select({"02": "", "01": ""}), ("01", True))
        with self.assertRaises(ValueError):
            select({"01": "alone"})

    def test_summary(self):
        d = json.loads(Path(__file__).with_name("aggregates.json").read_text())
        self.assertEqual(set(d["prediction_sha256"]), set(RUNS))
        self.assertEqual(set(d["selection"]), {"consensus", *("without-" + k for k in RUNS)})
        for k, item in d["selection"].items():
            self.assertEqual(sum(item["chosen"].values()), 98)
            if k.startswith("without-"):
                self.assertNotIn(k.removeprefix("without-"), item["chosen"])
        for label, panel in d["panels"].items():
            self.assertEqual(panel["n"], 98 if label == "full" else 89)
            self.assertEqual(len(panel["paired"]), 10)
            for pair, result in panel["paired"].items():
                a, b = pair.split(" minus ")
                diff = panel["scores"][a]["chrF"] - panel["scores"][b]["chrF"]
                self.assertAlmostEqual(diff, result["delta_chrF"])
                self.assertEqual(len(result["without_chapter"]), 7)
                self.assertEqual((result["seed"], result["draws"]), (42, 10000))
                self.assertLessEqual(*result["interval95"])
