"""MR3 uses only invented data, including the development CLI smoke test."""

import contextlib
import csv
import hashlib
import io
import json
import sys
import unittest
from functools import cache
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

import numpy as np
from sacrebleu.metrics import CHRF

from . import multi_reference as mr
from . import translation_metrics as c4
from .panel_demo import fixture
from .panel_report import render
from .statistical_tests import compare


def records(path):
    with path.open(newline="") as stream:
        return list(csv.reader(stream))


def write(path, rows):
    with path.open("w", newline="") as stream:
        csv.writer(stream).writerows(rows)


class Panels(unittest.TestCase):
    def setUp(self):
        temp = TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.args = fixture(self.root)
        self.rows = self.args["rows"]
        self.second = self.args["second"]

    def run_panel(self, **changes):
        return mr.evaluate(**{**self.args, "draws": 41, **changes})

    def test_file_order_and_digests(self):
        original = self.run_panel()
        self.rows.reverse()
        for key in ("baseline", "candidate", "second"):
            path = self.args[key]
            header, *rows = records(path)
            write(path, [header, *reversed(rows)])
        self.assertEqual(self.run_panel(), original)
        header, *rows = records(self.second)
        rows[0][-1] += " Again."
        write(self.second, [header, *rows])
        edited = self.run_panel()
        self.assertNotEqual(edited["panel_sha256"], original["panel_sha256"])
        self.assertEqual(edited["ids_sha256"], original["ids_sha256"])
        self.assertEqual(edited["systems"], original["systems"])

    def test_rankings_scoped_by_panel_and_order(self):
        def keys(result):
            return {c["ranking_key"] for c in result["conditions"].values()}

        original = keys(self.run_panel())
        self.assertEqual(len(original), 4)
        self.assertEqual(original, keys(self.run_panel(candidate=self.args["baseline"])))
        self.assertTrue(original.isdisjoint(keys(self.run_panel(second=None))))
        header, *rows = records(self.second)
        for row in rows:
            row[4] = "v2"
        write(self.second, [header, *rows])
        self.assertTrue(original.isdisjoint(keys(self.run_panel())))

    def test_anchor_is_independent_of_sort_order(self):
        default = self.run_panel()["conditions"]
        header, *rows = records(self.second)
        for row in rows:
            row[3] = "aardvark"
        write(self.second, [header, *rows])
        swapped = self.run_panel()["conditions"]
        self.assertEqual(swapped["primary"]["order"], ["aardvark", "alpha"])
        self.assertEqual(swapped["primary"]["paired"], default["reversed"]["paired"])
        self.assertEqual(swapped["only:alpha"]["change_from_first"]["interval95"], [0, 0])
        self.assertEqual(
            swapped["primary"]["change_from_first"], default["reversed"]["change_from_first"]
        )

    def test_corrupt_panel(self):
        header, first, *rest = records(self.second)
        cases = [
            [header, *rest],
            [header, first, first, *rest],
            [header, first[:-1], *rest],
            [header, first + ["more"], *rest],
            [header + ["id"], first, *rest],
        ]
        for col, value in [
            (0, "99999"),
            (0, "1_2"),
            (1, "wrong"),
            (2, "wrong"),
            (3, "alpha"),
            (3, "mixed"),
            (4, "v2"),
            (5, "  "),
        ]:
            row = first.copy()
            row[col] = value
            cases.append([header, row, *rest])
        for i, rows in enumerate(cases):
            with self.subTest(case=i), self.assertRaises(ValueError):
                write(self.second, rows)
                self.run_panel()

    def test_same_wording_allowed_and_lineage_collision_rejected(self):
        header, *rows = records(self.second)
        source = {r["id"]: r["en"] for r in self.rows}
        rows[0][-1] = source[int(rows[0][0])]
        write(self.second, [header, *rows])
        self.assertEqual(self.run_panel()["n"], 8)
        for row in rows:
            row[3] = "alpha"
        write(self.second, [header, *rows])
        with self.assertRaises(ValueError):
            self.run_panel()

    def test_explicit_matched_subset_only(self):
        full = self.run_panel()
        subset = self.root / "subset.json"
        eligible = [11, 31, 32]
        for ids in [[], [11, 11], [11, 12345], ["11"], eligible]:
            with self.subTest(ids=ids), self.assertRaises(ValueError):
                subset.write_text(json.dumps({"name": "pilot", "ids": ids}))
                self.run_panel(subset=subset)
        # Even a valid subset requires exact prediction and reference coverage.
        subset.write_text(json.dumps({"name": "pilot", "ids": eligible}))
        for key in ("second", "baseline", "candidate"):
            path = self.args[key]
            header, *rows = records(path)
            write(path, [header] + [r for r in rows if int(r[0]) in eligible])
        result = self.run_panel(subset=subset)
        self.assertEqual((result["n"], result["excluded"]), (3, 5))
        self.assertNotEqual(result["ids_sha256"], full["ids_sha256"])
        self.assertNotEqual(result["panel_sha256"], full["panel_sha256"])
        self.assertEqual(result["chapters"], {"East": 1, "North": 2})
        for row in result["conditions"].values():
            self.assertEqual(set(row["paired"]["without_chapter"]), {"East", "North"})

    def test_35_of_98_named_subset(self):
        # Invented text and IDs, with the development chapter sizes. No real panel.
        rows = []
        sizes = [26, 4, 5, 3, 22, 23, 15]
        weapons = ["Sword"] * 3 + ["Dusack"] * 2 + ["Rapier"] * 2
        for chapter, (weapon, size) in enumerate(zip(weapons, sizes, strict=True)):
            for _ in range(size):
                i = 5000 + len(rows)
                rows.append(
                    {
                        "id": i,
                        "chapter": f"{weapon}_Ch{chapter}",
                        "de": f"fixture {i}",
                        "en": f"Train number {i} is late.",
                    }
                )
        subset = self.root / "sword.json"
        ids = [r["id"] for r in rows[:35]]
        subset.write_text(json.dumps({"name": "sword-pilot", "ids": ids}))
        header = records(self.second)[0]
        write(
            self.second,
            [header]
            + [
                [
                    r["id"],
                    r["chapter"],
                    hashlib.sha256(r["de"].encode()).hexdigest(),
                    "beta",
                    "v1",
                    f"Train {r['id']} was delayed.",
                ]
                for r in rows[:35]
            ],
        )
        for key in ("baseline", "candidate"):
            write(
                self.args[key],
                [["id", "prediction"]]
                + [[r["id"], r["en"] if key == "baseline" else "Delayed."] for r in rows[:35]],
            )
        with self.assertRaises(ValueError):
            self.run_panel(rows=rows)
        result = self.run_panel(rows=rows, synthetic=False, subset=subset)
        self.assertEqual(
            (result["selection"], result["n"], result["excluded"]), ("sword-pilot", 35, 63)
        )
        self.assertEqual(result["weapons"], {"Sword": 35})
        self.assertEqual(sorted(result["chapters"].values()), [4, 5, 26])
        self.assertEqual(len(result["conditions"]), 4)

    def test_single_reference_parity(self):
        r = self.run_panel(second=None)
        single = r["conditions"]["only:alpha"]
        for key in ("scores", "gap", "signatures", "paired"):
            self.assertEqual(single[key], self.run_panel()["conditions"]["only:alpha"][key])
        index = {x["id"]: x for x in self.rows}
        systems = []
        for key in ("baseline", "candidate"):
            p = c4.read(self.args[key], index)
            systems.append([p[i]["prediction"] for i in index])
            expected = c4.score(self.rows, p)
            for metric in mr.METRICS:
                self.assertAlmostEqual(single["scores"][key][metric], expected[metric])
            self.assertEqual(single["signatures"], expected["signatures"])
        self.assertEqual(
            single["paired"],
            compare(
                *systems, [x["en"] for x in self.rows], [x["chapter"] for x in self.rows], draws=41
            ),
        )
        self.assertIn("Single reference", render(r))

    def test_empty_output_reversals_and_identical_systems(self):
        r = self.run_panel()
        self.assertEqual(r["systems"]["candidate"]["empty"], 1)
        for metric in ("chrF", "chrFpp"):
            self.assertIn("translator reversal", r["sensitivity"][metric])
            self.assertIn("order reversal", r["sensitivity"][metric])
        self.assertIn("nw:2", r["conditions"]["primary"]["signatures"]["chrFpp"])
        self.assertIn("nrefs:2", r["conditions"]["primary"]["signatures"]["chrF"])
        self.assertLess(r["conditions"]["primary"]["paired"]["without_chapter"]["West"], 0)
        tied = self.run_panel(candidate=self.args["baseline"])
        self.assertIn("tie", tied["sensitivity"]["chrF"])
        for c in tied["conditions"].values():
            self.assertEqual(c["paired"]["interval95"], [0, 0])
            self.assertEqual(c["gap"]["chrF"], 0)

    def test_against_materialized_chapters(self):
        # Independent slow path. Expand whole chapters and call the public
        # scorer directly. Cache only repeated multisets of identical rows.
        result = self.run_panel(draws=10000)
        sources = {r["id"]: r for r in self.rows}
        chapters = sorted({r["chapter"] for r in self.rows})
        texts = {
            k: {int(row[0]): row[-1] for row in records(self.args[k])[1:]}
            for k in ("second", "baseline", "candidate")
        }
        metric = CHRF()

        @cache
        def gaps(counts):
            ids = [
                i
                for chapter in np.repeat(chapters, counts)
                for i, r in sources.items()
                if r["chapter"] == chapter
            ]
            a = [sources[i]["en"] for i in ids]
            b = [texts["second"][i] for i in ids]

            def score(key, refs):
                return metric.corpus_score([texts[key][i] for i in ids], refs).score

            return np.array(
                [
                    score("candidate", refs) - score("baseline", refs)
                    for refs in ([a], [b], [a, b], [b, a])
                ]
            )

        full = np.ones(4, dtype=int)
        draws = np.random.default_rng(42).multinomial(4, [0.25] * 4, size=10000)
        weights = np.vstack([full, full - np.eye(4, dtype=int), draws])
        direct = np.stack([gaps(tuple(w)) for w in weights]).T

        def verify(summary, values):
            self.assertAlmostEqual(summary["delta_chrF"], values[0], delta=1e-9)
            np.testing.assert_allclose(
                summary["interval95"], np.percentile(values[5:], [2.5, 97.5]), atol=1e-9, rtol=0
            )
            for chapter, expected in zip(chapters, values[1:5], strict=True):
                self.assertAlmostEqual(summary["without_chapter"][chapter], expected, delta=1e-9)

        for key, values in zip(
            ("only:alpha", "only:beta", "primary", "reversed"), direct, strict=True
        ):
            c = result["conditions"][key]
            verify(c["paired"], values)
            verify(c["change_from_first"], values - direct[0])
        verify(result["conditions"]["reversed"]["change_from_primary"], direct[3] - direct[2])

    def test_private_cli_and_no_overwrite(self):
        dev = self.root / "fixture.jsonl"
        dev.write_text("".join(json.dumps(r) + "\n" for r in self.rows))
        args = [
            "multi_reference",
            "trial",
            "--second",
            str(self.second),
            "--baseline",
            str(self.args["baseline"]),
            "--candidate",
            str(self.args["candidate"]),
        ]
        with (
            patch.object(c4, "DEV", dev),
            patch.object(sys, "argv", args),
            contextlib.redirect_stdout(io.StringIO()),
            contextlib.redirect_stderr(io.StringIO()),
        ):
            with self.assertRaises(SystemExit):
                mr.main()  # Unrecognized development digest
            with patch.object(c4, "DIGEST", hashlib.sha256(dev.read_bytes()).hexdigest()):
                mr.main()
                with self.assertRaises(SystemExit):
                    mr.main()
            folder = self.root / "multi-reference" / "trial"
            raw = (folder / "summary.json").read_text()
            report = (folder / "report.html").read_text()
            self.assertEqual(json.loads(raw)["first"], "garber")
            for text in ("Snow fell", "Our train", "Ring the bell", str(self.root)):
                self.assertNotIn(text, raw + report)
            self.assertIn("garber", report)
