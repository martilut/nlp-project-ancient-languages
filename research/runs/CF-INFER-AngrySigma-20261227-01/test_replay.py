"""Synthetic fixtures only. No private records required."""
import unittest
from functools import partial
from replay import check_resume, contrasts, evaluate, FORMS, SYSTEMS


def row(text, **extra):
    return {"out": text, "error": None, "cap": False, **extra}


class TestPairs(unittest.TestCase):
    def setUp(self):
        self.score = partial(evaluate, patterns={"amber": "amber", "green": "green"})
        self.case = dict(old="amber", new="green", fixed="anchor")

    def test_exclusive_and_fixed(self):
        a = row("AMBER, anchor!")
        b = row("green anchor")
        self.assertTrue(self.score(self.case, a, b)["joint"])
        self.assertFalse(self.score(self.case, a, row("amber green anchor"))["switch"])
        self.assertFalse(self.score(self.case, a, row("green"))["joint"])
        self.assertFalse(self.score(self.case, row("amber"), b)["preserved"])
        self.assertFalse(self.score(self.case, a, row("bgreen anchor"))["edited"])

    def test_failures(self):
        for bad in (row("  "), row("green anchor", cap=True), row("green anchor", error="x")):
            z = self.score(self.case, row("amber anchor"), bad)
            self.assertTrue(z["failed"])
            self.assertTrue(z["original"])
            self.assertFalse(z["joint"])
            self.assertFalse(z["preserved"])

    def test_id_before_chapter(self):
        rows = [(dict(id=i, chapter=j), dict(joint=False), dict(joint=bool(x)))
                for i, j, x in [(1, "a", 1), (1, "a", 0), (2, "b", 1)]]
        d = contrasts(rows, "joint")
        self.assertEqual(d["id_weighted_delta"], .75)
        self.assertEqual(d["leave_range"], [.5, 1])

    def test_recovery(self):
        cases = [dict(index=i, id=i+1) for i in range(7)]
        records = [row("mock", system=s, index=c["index"], form=f, id=c["id"],
                       seconds=1, tokens=2, source=1)
                   for s in SYSTEMS for c in cases for f in FORMS]
        records[17].update(error="interrupted", out="", seconds=None)
        a, b = records[:17], records[18:]
        check_resume(cases, a, b, records)
        for damaged in (records[:-1], records[::-1], records[:17]+[records[16]]+b,
                        [{**records[0], "out": "changed"}] + records[1:]):
            with self.assertRaises(ValueError):
                check_resume(cases, a, b, damaged)


if __name__ == "__main__":
    unittest.main()
