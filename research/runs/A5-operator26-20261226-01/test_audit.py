import csv
from pathlib import Path
from tempfile import TemporaryDirectory
import unittest
from audit import agreement, blank, clean, read_sheet, span, FIELDS


class Checks(unittest.TestCase):
    def test_initial_and_interior_anchors(self):
        self.assertEqual(span('A, B C. D', 0), (-1, 0, 1))
        self.assertEqual(span('A, B C. D', 2), (1, 1, 3))
        with self.assertRaises(ValueError):
            span('A, B C. D', 5)

    def test_rendered_figure_anchor(self):
        self.assertEqual(clean('[[Title|label]] {{db|G}}<br/>'), 'labelg')

    def test_annotation_checks(self):
        rows = [(1, 101, 2, dict(de='x y', en='ab', split='train'))]
        row, = blank(rows)
        row.update(code='change', de_start=0, de_stop=2, dimension='verb')
        with TemporaryDirectory() as d:
            p = Path(d)/'labels.csv'
            def write(items):
                with p.open('w') as f:
                    writer = csv.DictWriter(f, fieldnames=FIELDS)
                    writer.writeheader()
                    writer.writerows(items)
            write([row])
            a = read_sheet(p, rows)
            self.assertIsNone(agreement(a, a)['kappa'])
            write([row, row])
            with self.assertRaises(ValueError):
                read_sheet(p, rows)
            write([dict(row, de_stop=3)])
            with self.assertRaises(ValueError):
                read_sheet(p, rows)
            write([dict(row, en_token=10)])
            with self.assertRaises(ValueError):
                read_sheet(p, rows)

    def test_conflicting_decision(self):
        a = {1: dict(code='lexical'), 2: dict(code='change')}
        b = {1: dict(code='lexical'), 2: dict(code='lexical')}
        self.assertEqual(agreement(a,b)['focus_disagreement'], 1)
        self.assertEqual(agreement(a,b)['kappa'], 0.0)
