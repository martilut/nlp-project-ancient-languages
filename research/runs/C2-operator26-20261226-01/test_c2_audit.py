from unittest import TestCase
import c2_audit as audit


class Audit(TestCase):
    def test_strict_shape(self):
        for row in ("x", "x\ty\tz", "x\t", "\ty"):
            with self.assertRaises(ValueError):
                audit.read_pairs(row)

    def test_alignment_and_macro_average(self):
        rows = [("a", "a"), ("k", "abcde")]
        self.assertEqual(audit.score(rows, ["b", "abcde"])["mean_word_cer"], 50)
        with self.assertRaises(ValueError):
            audit.score(rows, ["b"])

    def test_tie_and_unknown(self):
        data = audit.baseline([("x", "b"), ("x", "a")], [("x", "b"), ("z", "z")])
        self.assertEqual(data["majority"]["correct"], 2)

    def test_punctuation_and_boundary(self):
        raw, kept, info = audit.filtered("abc\n\nx\ty \n¶\ta\na\t!\n,\t.\n", {"ascii": set("!,.")})
        self.assertEqual(len(raw), 4)
        self.assertEqual(kept, [("x", "y")])
        self.assertEqual(info["short_lines"], [1])
        self.assertEqual(info["rule_sensitivity"]["ascii"]["change_keep"], 1)

    def test_convert(self):
        self.assertEqual(audit.convert(("X1 Y", "x1 y")), ("x0÷y", "x0÷y"))
        self.assertEqual(audit.convert(("X1", "b1")), ("x1", "b1"))
        self.assertEqual(audit.convert(("U\u0308", "Ü")), ("ü", "ü"))

    def test_pin(self):
        with self.assertRaises(ValueError):
            audit.verify(b"changed", "0" * 64)

    def test_tie_bounds(self):
        rows = [("x", "a"), ("x", "a"), ("x", "b"), ("z", "z")]
        data = audit.baseline([("x", "b"), ("x", "a")], rows)["bounds"]
        self.assertEqual((data["minimum_correct"], data["maximum_correct"]), (2, 3))
