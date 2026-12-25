"""Public checks using aggregate output and toy data only."""

import json
import unittest
from common import HERE, np, family
from cpu02 import features
from cpu03 import slots
from cpu04 import bm25
from cpu05 import masks, fit


def summary(i):
    return json.loads((HERE.parent / "runs" / f"CPU-0{i}" / "summary.json").read_text())


class Test(unittest.TestCase):
    def test_mask(self):
        r = features(["starck", "ist", "sterck"], 0, "sterck")
        self.assertEqual(r["context"], "target ist target")
        self.assertEqual(family("stercke"), "sterck")

    def test_group(self):
        probes = [r["probe"] for r in summary(2).values() if "probe" in r]
        self.assertEqual(sum(r["n"] for r in probes), 369)
        self.assertEqual(len(probes), 6)

    def test_side(self):
        self.assertEqual(
            slots("left hand, right arm"),
            {("side", "left", "hand"), ("side", "right", "arm")},
        )
        self.assertFalse(slots("left hand") & slots("right hand"))

    def test_relation(self):
        self.assertEqual(
            slots("Never cut with the short edge"),
            {("negation", "not", "cut"), ("edge", "short", "edge")},
        )

    def test_counts(self):
        s = summary(3)
        self.assertEqual(sum(r["n"] for r in s.pop("edits").values()), 443)
        for rec in s.values():
            a = rec["all"]
            self.assertEqual(
                round(2 * a["matched"] / (a["found"] + a["gold_proxy"]), 4), a["f1"]
            )

    def test_rank(self):
        self.assertEqual(bm25(["eins zwei", "drei vier"], ["vier"]).argmax(), 1)
        for r in summary(4).values():
            if isinstance(r, dict) and "hit5" in r:
                self.assertTrue(r["hit1"] <= r["hit5"] <= r["hit10"])

    def test_holdout(self):
        m, _ = masks([["sterck"], ["stercke"], ["sterck"], ["wort"]], "sterck")
        self.assertEqual(m["family"].tolist(), [False, False, False, True])
        self.assertEqual(m["random"].sum(), m["family"].sum())
        self.assertEqual(m["surface"].sum(), 2)

    def test_fallback(self):
        for p in fit(
            ["one word", "other word"], np.zeros(2, dtype=int), ["word"]
        ).values():
            self.assertEqual(p.tolist(), [0])

    def test_macro(self):
        s = summary(5)
        rows = [r for r in s["families"].values() if 5 <= r["positive"] <= 93]
        self.assertEqual(len(rows), s["primary"])
        for m in s["macro"]:
            self.assertEqual(
                round(float(np.mean([r[m]["char"]["balanced"] for r in rows])), 5),
                s["macro"][m]["char"],
            )
        self.assertTrue(all(r["family"]["n"] == r["random"]["n"] for r in rows))


if __name__ == "__main__":
    unittest.main()
