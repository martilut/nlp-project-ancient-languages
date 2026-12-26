from pathlib import Path
import tempfile
import unittest
from p2_audit import splits, verify


class BoundaryTests(unittest.TestCase):
    def test_interrupted_word(self):
        self.assertEqual(splits('abc(a3r)de xyz-\n(c1v)rest'), ['a3r','c1v'])

    def test_normal_boundary(self):
        self.assertEqual(splits('abc (a3r)de\nxyz (c1v) rest'), [])

    def test_drift(self):
        with tempfile.TemporaryDirectory() as d:
            p = Path(d)/'data'
            p.write_bytes(b'changed')
            with self.assertRaises(ValueError):
                verify(p, '0'*64)
