import csv
import json
import random
import unittest
from collections import Counter

from audit import near, runs, words
from corpus import LOCAL, OUT


def read(name):
    with (OUT / name).open() as f:
        return list(csv.DictReader(f))


class Check(unittest.TestCase):
    def test_strict_fold(self):
        self.assertNotEqual(words("über vnd"), words("uber und"))
        self.assertEqual(words("über vnd", True), words("uber und", True))

    def test_runs(self):
        # Shared seed at the end and repeated seed at the start.
        r = runs({1: list("abcdefXabcdefgh"), 2: list("abcdefgh"), 3: list("acdef")})
        self.assertEqual(r, {(1, 2): (8, 7, 0)})

    def test_near(self):
        random.seed(240)
        for _ in range(25):
            a = [random.choice("abcdefg") for _ in range(25)]
            b = a[3:] + ["q"] * 4
            for j in random.sample(range(20), random.randint(0, 6)):
                b[j] = "z"
            expect = min(
                sum(m != n for m, n in zip(a[i : i + 20], b[j : j + 20]))
                for i in range(len(a) - 19)
                for j in range(len(b) - 19)
            )
            found = near({1: a, 2: b}, {1: "train", 2: "test"})
            self.assertEqual(found.get((1, 2), (None,))[0], expect if expect <= 3 else None)

    @unittest.skipUnless((LOCAL / "meyer-test.jsonl").exists(), "run audit.py first")
    def test_splits(self):
        by_id = {}
        for g, n in [("train", 484), ("dev", 98), ("test", 118), ("excluded", 42)]:
            rows = [
                json.loads(line) for line in (LOCAL / f"meyer-{g}.jsonl").read_text().splitlines()
            ]
            self.assertEqual(len(rows), n)
            for x in rows:
                self.assertEqual(x["split"], g)
                self.assertNotIn(x["id"], by_id)
                self.assertEqual("en" in x, g != "test")
                by_id[x["id"]] = g
        for name in ("notes.csv", "interpretations.csv", "lund.csv"):
            self.assertTrue(all(by_id[int(x["id"])] in ("train", "dev") for x in read(name)))
        self.assertFalse(set(by_id) & {int(x["id"]) for x in read("supplement.csv")})

    def test_overlap_summary(self):
        for row in read("sensitivity.csv"):
            if (
                row["group_a"] != "train"
                or row["group_b"] not in ("dev", "test")
                or int(row["min_words"]) < 8
            ):
                continue
            hits = [
                r
                for r in read("overlap.csv")
                if r["group_b"] == row["group_b"]
                and int(r[row["mode"] + "_words"]) >= int(row["min_words"])
            ]
            self.assertEqual(len(hits), int(row["pairs"]))
            self.assertEqual(len({h["b"] for h in hits}), int(row["unique_b"]))

    @unittest.skipUnless((LOCAL / "meyer-test.jsonl").exists(), "run audit.py first")
    def test_thresholds_against_train_index(self):
        # Independent check of the optimized pair scan using sets of complete n-grams.
        def passages(group):
            with (LOCAL / f"meyer-{group}.jsonl").open(encoding="utf-8") as f:
                return {row["id"]: words(row["de"]) for row in map(json.loads, f)}

        def grams(tokens, size):
            return {tuple(tokens[i : i + size]) for i in range(len(tokens) - size + 1)}

        train = passages("train")
        targets = passages("dev") | passages("test")
        for size in (8, 10, 12):
            index = set().union(*(grams(t, size) for t in train.values()))
            found = {i for i, t in targets.items() if not index.isdisjoint(grams(t, size))}
            reported = {int(r["b"]) for r in read("overlap.csv") if int(r["strict_words"]) >= size}
            self.assertEqual(found, reported)

    @unittest.skipUnless((OUT / "sections.csv").exists(), "run audit.py first")
    def test_reference_cases(self):
        rows = read("sections.csv")
        self.assertEqual(next(x for x in rows if x["id"] == "1127")["matched_section"], "6")
        self.assertEqual(
            Counter(x["status"] for x in rows if x["split"] != "excluded"),
            {"match": 848, "on_page": 5},
        )
        flagged = {x["id"] for x in read("alignment.csv") if x["split"] != "test" and x["flags"]}
        with (OUT.parent / "review.csv").open() as f:
            self.assertEqual(flagged, {r["id"] for r in csv.DictReader(f)})
        self.assertEqual(len(read("lund.csv")), 71)
        self.assertEqual(len(read("near.csv")), 0)
        s = read("sensitivity.csv")
        counts = {
            x["min_words"]: int(x["unique_b"])
            for x in s
            if x["group_a"] == "train" and x["group_b"] == "test" and x["mode"] == "strict"
        }
        self.assertEqual(counts, {"6": 62, "8": 18, "10": 2, "12": 0, "16": 0, "20": 0})


if __name__ == "__main__":
    unittest.main()
