"""Private integrity checks. Run after setup and packaging under the MT environment."""

import csv
import hashlib
import json
import unittest
import zipfile

from handoff import NAME, request
from setup_data import DEV, SHA, P


@unittest.skipUnless((P / "sources.json").exists(), "requires private B2 setup")
class Extension(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.sources = json.loads((P / "sources.json").read_text())
        cls.dev = {r["id"]: r for r in map(json.loads, DEV.read_text().splitlines())}

    def test_splits(self):
        self.assertEqual(hashlib.sha256(DEV.read_bytes()).hexdigest(), SHA)
        self.assertEqual(len(self.sources), 98)
        self.assertEqual(
            {r["id"]: r["source"] for r in self.sources},
            {i: r["de"] for i, r in self.dev.items()},
        )
        self.assertTrue(all(set(r) == {"id", "source", "pilot"} for r in self.sources))
        self.assertEqual(
            [r["id"] for r in self.sources if r["pilot"]],
            [950, 951, 957, 961, 1237, 1241, 1247, 1252, 1428, 1446, 1453, 1457],
        )

    def test_bundle(self):
        with zipfile.ZipFile(P / (NAME + ".zip")) as z:
            self.assertEqual(
                sorted(z.namelist()), ["README.md", "SHA256SUMS", "requests.jsonl"]
            )
            self.assertIsNone(z.testzip())
            for line in z.read("SHA256SUMS").decode().splitlines():
                sha, path = line.split()
                self.assertEqual(hashlib.sha256(z.read(path)).hexdigest(), sha)
            parsed = list(map(json.loads, z.read("requests.jsonl").splitlines()))
            self.assertEqual(len(parsed), 86)
            self.assertEqual(
                parsed,
                [
                    request(r["id"], self.dev[r["id"]]["de"])
                    for r in self.sources
                    if not r["pilot"]
                ],
            )
            for r in self.dev.values():
                self.assertNotIn(r["en"].encode(), z.read("requests.jsonl"))

    def test_csvs(self):
        for name in ("opus-mt-de-en", "wmt19-de-en"):
            with self.subTest(model=name):
                dst = P / f"predictions-{name}.csv"
                if not dst.exists():
                    self.skipTest(f"{name} pending")
                with dst.open() as f:
                    rows = list(csv.DictReader(f))
                self.assertEqual([int(r["id"]) for r in rows], list(self.dev))
                self.assertEqual(len(rows), 98)
                self.assertTrue(all(0 <= float(r["split_pct"]) <= 100 for r in rows))
                for r in rows:
                    i = int(r["id"])
                    self.assertEqual(r["chapter"], self.dev[i]["chapter"])
                    parts = sorted((P / name).glob(f"{i}-*.json"))
                    if i in {c["id"] for c in self.sources if c["pilot"]}:
                        self.assertFalse(parts)
                        continue
                    self.assertEqual(len(parts), 2 if i in (1038, 1217, 1427) else 1)
                    values = [json.loads(p.read_text()) for p in parts]
                    self.assertEqual(
                        r["prediction"], " ".join(x["translation"] for x in values)
                    )
                    self.assertEqual(
                        r["hit_limit"], str(any(x["limit"] for x in values)).lower()
                    )
                    self.assertEqual(
                        r["empty_part"],
                        str(any(not x["translation"].strip() for x in values)).lower(),
                    )


if __name__ == "__main__":
    unittest.main()
