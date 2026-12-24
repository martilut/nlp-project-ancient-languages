"""Public C4 fixtures. No development data or model weights required."""

import contextlib
import csv
import hashlib
import io
import json
import sys
import tempfile
import unittest
from functools import cache
from pathlib import Path
from unittest.mock import patch

import numpy as np
from sacrebleu.metrics import CHRF

from . import translation_metrics as tm
from .statistical_tests import compare

# Deliberately interleave chapters of sizes 1, 2, 3 and 1. Never use row position
# as a passage ID. The strings are invented and unrelated to the study corpus.
IDS = [81, 24, 65, 17, 93, 46, 55]
GROUPS = ["C", "A", "B", "C", "D", "B", "C"]
REFS = [
    "Blue birds fly past the gate.",
    "At noon, ring the bell twice!",
    "A café by the old station.",
    "The red door is on the left.",
    "Wait.",
    "The last train arrives on Friday.",
    "Seven stars shine above the town.",
]
BASE = [
    REFS[0],
    "At noon, ring the bell.",
    "A cafe by the new station.",
    "The door is on the right.",
    "Go.",
    REFS[5],
    "The stars shine.",
]
CAND = [
    REFS[0],
    REFS[1],
    "A café by the station.",
    REFS[3],
    REFS[4],
    "",
    "seven stars shine above the town.",
]
ROWS = [
    {"id": i, "chapter": g, "de": "example", "en": r}
    for i, g, r in zip(IDS, GROUPS, REFS)
]
INDEX = {row["id"]: row for row in ROWS}


def write_csv(path, values, order):
    with path.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.writer(stream)
        writer.writerow(["id", "chapter", "prediction", "hit_limit"])
        for j in order:
            writer.writerow([IDS[j], GROUPS[j], values[j], values[j] == ""])


class TestJoin(unittest.TestCase):
    def test_bad_rows(self):
        cases = {
            "invalid id": "id,prediction\n8_1,alpha",
            "missing header": "81,alpha",
            "missing id": "prediction\nalpha",
            "missing prediction": "id\n81",
            "duplicate header": "id,prediction,prediction\n81,alpha,beta",
            "short row": "id,prediction\n81",
            "unquoted comma": "id,prediction\n81,alpha, beta",
            "unclosed quote": 'id,prediction\n81,"alpha',
            "missing row": "id,prediction\n",
            "duplicate id": "id,prediction\n81,alpha\n81,beta",
            "unknown id": "id,prediction\n123,alpha",
            "wrong chapter": "id,prediction,chapter\n81,alpha,B",
            "invalid flag": "id,prediction,hit_limit\n81,alpha,ture",
            "missing trailing field": "id,prediction,empty_part\n81,alpha",
        }
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "input.csv"
            for name, text in cases.items():
                with self.subTest(case=name), self.assertRaises(ValueError):
                    path.write_text(text + "\n")
                    tm.read(path, {81: INDEX[81]})

    def test_quoted_text_and_empty_answer(self):
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "input.csv"
            path.write_text(
                'id,prediction,extra\n24,,ok\n81,"one, ""two""\nthree",ok\n'
            )
            rows = tm.read(path, {i: INDEX[i] for i in [81, 24]})
            self.assertEqual(rows[81]["prediction"], 'one, "two"\nthree')
            self.assertEqual(rows[24]["prediction"], "")


class TestPaired(unittest.TestCase):
    def test_invalid_inputs(self):
        for groups, draws in [
            (["A"] * 7, 10),
            (GROUPS[:-1], 10),
            (GROUPS, 0),
            (GROUPS, -1),
            (GROUPS, 1.5),
            (GROUPS, True),
        ]:
            with (
                self.subTest(groups=groups, draws=draws),
                self.assertRaises(ValueError),
            ):
                compare(BASE, CAND, REFS, groups, draws=draws)
        with self.assertRaises(ValueError):
            compare(BASE[:-1], CAND, REFS, GROUPS)

    def test_empty_and_reversal(self):
        empty = [""] * len(REFS)
        perfect = compare(empty, REFS, REFS, GROUPS, draws=40)
        self.assertAlmostEqual(perfect["delta_chrF"], 100, delta=1e-9)
        self.assertAlmostEqual(perfect["interval95"][0], 100, delta=1e-9)
        a = compare(BASE, CAND, REFS, GROUPS, draws=71, seed=8)
        b = compare(CAND, BASE, REFS, GROUPS, draws=71, seed=8)
        self.assertAlmostEqual(a["delta_chrF"], -b["delta_chrF"], delta=1e-9)
        for x, y in zip(a["interval95"], reversed(b["interval95"])):
            self.assertAlmostEqual(x, -y, delta=1e-9)

    def test_chapter_bootstrap(self):
        # Independent slow path: materialize each corpus with repeated rows.
        # Cache only identical chapter multisets. No private SacreBLEU methods.
        chapters = sorted(set(GROUPS))
        metric = CHRF()

        @cache
        def delta(sample):
            indices = [
                j for chapter in sample for j, g in enumerate(GROUPS) if g == chapter
            ]
            refs = [[REFS[j] for j in indices]]

            def score(values):
                return metric.corpus_score([values[j] for j in indices], refs).score

            return score(CAND) - score(BASE)

        result = compare(BASE, CAND, REFS, GROUPS)
        self.assertEqual((result["seed"], result["draws"]), (42, 10000))
        self.assertAlmostEqual(result["delta_chrF"], delta(tuple(chapters)), delta=1e-9)
        self.assertEqual(set(result["without_chapter"]), set(chapters))
        for omitted in chapters:
            retained = tuple(c for c in chapters if c != omitted)
            self.assertAlmostEqual(
                result["without_chapter"][omitted], delta(retained), delta=1e-9
            )

        # Replay the specified seeded chapter counts and independently expand
        # and rescore them. Include a short run with interpolated endpoints.
        short = compare(BASE, CAND, REFS, GROUPS, seed=17, draws=43)
        for seed, draws, observed in [(42, 10000, result), (17, 43, short)]:
            rng = np.random.default_rng(seed)
            counts = rng.multinomial(4, [0.25] * 4, size=draws)
            scores = sorted(delta(tuple(np.repeat(chapters, w))) for w in counts)
            for endpoint, q in zip(observed["interval95"], [0.025, 0.975], strict=True):
                pos = q * (draws - 1)
                i = int(pos)
                expected = scores[i] + (pos - i) * (scores[i + 1] - scores[i])
                self.assertAlmostEqual(endpoint, expected, delta=1e-9)

    def test_cli_shuffled_and_blind(self):
        # Isolate all paths. The actual development file is never opened.
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            dev = root / "fixture.jsonl"
            dev.write_text("".join(json.dumps(r) + "\n" for r in ROWS))
            digest = hashlib.sha256(dev.read_bytes()).hexdigest()
            a, b = root / "a.csv", root / "b.csv"
            write_csv(a, BASE, [1, 5, 0, 3, 4, 2, 6])
            write_csv(b, CAND, [6, 4, 2, 0, 5, 3, 1])
            args = [
                "translation_metrics",
                "fixture",
                str(b),
                "--baseline",
                str(a),
                "--blind",
            ]
            with (
                patch.object(tm, "DEV", dev),
                patch.object(tm, "DIGEST", digest),
                patch.object(sys, "argv", args),
                contextlib.redirect_stdout(io.StringIO()),
            ):
                tm.main()
            folder = root / "evaluation/fixture"
            report = json.loads((folder / "summary.json").read_text())
            self.assertEqual(report["split_sha256"], digest)
            # Pinned with the standalone SacreBLEU 2.5.1 CLI, one reference.
            for name, expected in [
                ("baseline", (69.533027315256, 69.444445300497, 58.864041599969)),
                ("candidate", (79.388797622869, 79.935829652089, 73.895647396728)),
            ]:
                result = report[name]
                self.assertEqual((result["n"], result["chapters"]), (7, 4))
                for metric, value in zip(("chrF", "chrFpp", "BLEU"), expected):
                    self.assertAlmostEqual(result[metric], value, delta=1e-9)
                self.assertIn("nw:2", result["signatures"]["chrFpp"])
                self.assertIn("tok:13a", result["signatures"]["BLEU"])
            paired = report["paired"]
            self.assertAlmostEqual(paired["delta_chrF"], 9.855770307613, delta=1e-9)
            self.assertEqual(paired["outcomes"], {"win": 5, "tie": 1, "loss": 1})
            flags = json.loads((folder / "flags.json").read_text())
            self.assertEqual(flags["candidate"]["46"], ["empty", "hit_limit"])
            with (
                (folder / "key.csv").open() as key,
                (folder / "blind.csv").open() as blind,
            ):
                models = {r["item"]: r["model"] for r in csv.DictReader(key)}
                reader = csv.DictReader(blind)
                self.assertNotIn("model", reader.fieldnames)
                observed = [
                    (models[r["item"]], int(r["id"]), r["prediction"]) for r in reader
                ]
            expected = [
                (k, i, s)
                for k, v in [("candidate", CAND), ("baseline", BASE)]
                for i, s in zip(IDS, v)
            ]
            self.assertCountEqual(observed, expected)
