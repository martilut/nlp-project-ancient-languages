"""Synthetic edge cases for trajectory accounting."""
import json
import tempfile
import unittest
from pathlib import Path

import numpy as np
from replay import HERE, SIZES, grams, interval, read_csv, stats, transition


class TestArchive(unittest.TestCase):
    def test_retention_and_return(self):
        def event(gold, bits):
            first, sustained = transition(bits, SIZES)
            return dict(gold=gold, hits=bits, first=first, sustained=sustained)

        a = event(True, [1, 0, 1, 0, 1, 1])
        b = event(True, [0, 1, 1, 1, 0, 0])
        c = event(False, [1] * 6)
        self.assertEqual((a["first"], a["sustained"]), (0, 75))
        self.assertEqual((b["first"], b["sustained"]), (10, None))
        v = stats([a, b, c])
        self.assertEqual((v["ever_lost"], v["recovered"]), (2, 1))
        self.assertEqual(v["unmatched"], [1]*6)
        self.assertEqual(v["lost"], [1, 0, 1, 1, 0])
        self.assertEqual(transition([0, 0], [0, 100]), (None, None))
        self.assertEqual(transition([1, 1], [0, 100]), (0, 0))

    def test_ratio_after_pooling(self):
        rows = [dict(chapter=i, hits=[0, i]) for i in [0, 0, 1]]
        bounds = interval(rows, 0, 1, [0, 1], np.array([[1, 1]]))
        self.assertEqual(bounds["bounds"], [1/3, 1/3])
        self.assertEqual(bounds["leave_one"], [0, 1])

    def test_normalization_and_window(self):
        self.assertEqual(grams({"de": "A b c D E f g h!"}), grams({"de": "a b c d e f g h"}))
        self.assertEqual(len(grams({"de": "a b c d e f g"})), 0)

    def test_csv_coverage(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d) / "fixture.csv"
            header = "id,prediction,hit_limit\n"
            for bad in ["", "1,,0\n1,,0\n", "2,,0\n", "1,,unknown\n", "1,,0,x\n"]:
                p.write_text(header + bad)
                with self.assertRaises(ValueError):
                    read_csv(p, {1: "A"})
            p.write_text(header + "1,,1\n")
            self.assertEqual(read_csv(p, {1: "A"})[1]["prediction"], "")

    def test_conservation(self):
        for curve in json.loads((HERE / "summary.json").read_text())["curves"].values():
            v = curve["overall"]
            self.assertEqual(sum(v["first"].values()), 325)
            self.assertEqual(sum(v["sustained"].values()), 325)
            self.assertLessEqual(v["recovered"], v["ever_lost"])
            for i, (gain, loss) in enumerate(zip(v["gained"], v["lost"], strict=True)):
                self.assertEqual(v["hits"][i+1]-v["hits"][i], gain-loss)


if __name__ == "__main__":
    unittest.main()
