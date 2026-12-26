import json
from pathlib import Path
from unittest import TestCase
import a3_audit as audit


class NumericReview(TestCase):
    def test_exact_precision(self):
        with self.assertRaises(ValueError):
            audit.verify_sequences("89.00 89.01", ["89.0"])
        audit.verify_sequences("∗89.00\n89.01%", ["89.00 89.01"])

    def test_order_and_contiguity(self):
        for text in ("89.01 89.29", "89.29 90.0 89.01"):
            with self.assertRaises(ValueError):
                audit.verify_sequences(text, ["89.29 89.01"])

    def test_disjoint_sequences(self):
        with self.assertRaises(ValueError):
            audit.verify_sequences("1,000, 1.0", ["1,000", "1,000"])
        audit.verify_sequences("1,000 1.0 22 3", ["1,000 1.0", "3"])

    def test_manifest(self):
        pins = json.loads(Path(audit.__file__).with_name("sources.json").read_text())
        self.assertEqual(set(pins), {"histnorm/" + key + ".pdf" for key in audit.CHECKS})
