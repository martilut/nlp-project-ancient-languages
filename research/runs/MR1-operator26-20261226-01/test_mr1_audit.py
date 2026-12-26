from pathlib import Path
import tempfile
import unittest
from mr1_audit import verified, coverage


class Tests(unittest.TestCase):
    def test_digest(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d)/'data'
            f.write_bytes(b'changed')
            with self.assertRaises(ValueError):
                verified(f, '0'*64)

    def test_duplicate(self):
        with self.assertRaisesRegex(ValueError,'development IDs'):
            coverage([dict(id=1)]*98)

    def test_ambiguous_lead(self):
        rows = [dict(id=i,chapter='Sword_Ch4',de='Krumphauw.',pages='1') for i in range(98)]
        with self.assertRaisesRegex(ValueError,'heading ambiguous'):
            coverage(rows)
