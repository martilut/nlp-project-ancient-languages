import json
import unittest
from collections import Counter, defaultdict

from infer import prompt
from prepare import MANIFEST, P, digest, heldout, read_csv
from summarize import outcomes, pairs, points, totals


class Audit(unittest.TestCase):
    def test_metadata_only(self):
        manifest = [
            {k: r[k] for k in ("id", "chapter", "pages", "split")}
            for r in read_csv(MANIFEST)
        ]
        picked = heldout(manifest)
        self.assertEqual(picked, read_csv("selection.csv"))
        self.assertEqual(len({r["id"] for r in picked}), 24)
        self.assertEqual(len({r["chapter"] for r in picked}), 10)
        self.assertTrue(
            {r["id"] for r in picked}
            <= {r["id"] for r in manifest if r["split"] == "test"}
        )
        self.assertEqual(
            Counter(r["chapter"].split("_")[0] for r in picked),
            {"Sword": 8, "Dusack": 8, "Rapier": 8},
        )

    def test_coverage(self):
        manifest = {r["id"]: r for r in read_csv(MANIFEST)}
        spans = read_csv("spans.csv")
        self.assertEqual(len(spans), 12)
        self.assertEqual(
            Counter(r["chapter"].split("_")[0] for r in spans),
            {"Sword": 4, "Dusack": 4, "Rapier": 4},
        )
        windows = defaultdict(list)
        for w in read_csv("retrieval.csv"):
            self.assertEqual(manifest[w["train_id"]]["split"], "train")
            self.assertLess(int(w["start"]), int(w["end"]))
            windows[w["id"]].append(w)
        self.assertEqual(set(windows), {s["id"] for s in spans})
        for r in spans:
            i = r["id"]
            self.assertEqual(manifest[i]["split"], "dev")
            self.assertEqual(r["chapter"], manifest[i]["chapter"])
            self.assertEqual([w["rank"] for w in windows[i]], ["1", "2", "3"])
            self.assertEqual(len({w["train_id"] for w in windows[i]}), 3)

    def test_counts(self):
        q, g = [m.values() for m in pairs().values()]
        self.assertEqual(totals(q), [(3, 1, 4, 1, 11), (1, 3, 6, 3, 7)])
        self.assertEqual(totals(g), [(12, 11, 12, 10, 11)] * 2)
        self.assertEqual(outcomes(q), (5, 4, 3))
        self.assertEqual(outcomes(g), (2, 8, 2))
        for d, expected in zip(pairs().values(), [(9, 10), (41, 41)]):
            del d[1446]
            self.assertEqual(tuple(map(points, totals(d.values()))), expected)

    @unittest.skipUnless(
        (P / "inputs.json").exists(), "optional private reconstruction"
    )
    def test_inputs(self):
        rows = json.loads((P / "inputs.json").read_text())
        self.assertEqual(len(rows), 12)
        for case, s in zip(rows, read_csv("spans.csv")):
            self.assertEqual(set(case), {"id", "weapon", "source", "focus", "context"})
            self.assertEqual(case["id"], int(s["id"]))
            self.assertEqual(digest(case["source"]), s["source_sha256"])
            self.assertEqual(
                case["source"][int(s["start"]) : int(s["end"])], case["focus"]
            )
            self.assertTrue(all("en" not in w for w in case["context"]))
            a, b = prompt(case, "A"), prompt(case, "B")
            self.assertEqual(a[0], b[0])
            self.assertEqual(
                a[1]["content"],
                "\n".join(
                    line
                    for line in b[1]["content"].splitlines()
                    if not line.startswith("German parallel:")
                ),
            )
            self.assertEqual(b[1]["content"].count("German parallel:"), 3)


if __name__ == "__main__":
    unittest.main()
