"""Public aggregate and synthetic checks of the chapter resampling arithmetic."""
import json
from pathlib import Path
import unittest

import numpy as np
from relations import NAMES, paired, pins, chapter_counts


class RelationsCheck(unittest.TestCase):
    def test_micro(self):
        before = np.array([[0, 0], [1, 4], [3, 6]])
        after = np.array([[0, 0], [2, 4], [4, 8]])
        draws = np.array([[3, 0, 0], [0, 1, 2]])
        result = paired(before, after, draws)
        self.assertAlmostEqual(result["delta"], 1 - 8/10)
        self.assertEqual(result["undefined_draws"], 1)
        self.assertEqual(result["interval95"], [1-14/16, 1-14/16])

    def test_no_reference(self):
        row = dict(id=1, matched=[], reference=[], output=[1])
        self.assertEqual(chapter_counts([row], {1:dict(chapter="A")}, ["A"]).tolist(), [[0, 1]])

    def test_aggregate(self):
        x = json.loads(Path(__file__).with_name("summary.json").read_text())
        self.assertEqual(set(x["systems"]), set(NAMES))
        expected = pins()
        self.assertEqual(len(x["inputs"]), 18)
        for k, h in x["inputs"].items():
            self.assertEqual(h, expected[k])
        for r in x["systems"].values():
            values = []
            for stage in ("base", "tuned"):
                a = r[stage]["all"]
                self.assertEqual(a["gold_proxy"], 140)
                self.assertEqual(r[stage]["eligible"], 61)
                values.append(2*a["matched"] / (a["found"] + a["gold_proxy"]))
            self.assertAlmostEqual(r["paired"]["delta"], values[1] - values[0])
            self.assertEqual(r["paired"]["undefined_draws"], 2)


if __name__ == "__main__":
    unittest.main()
