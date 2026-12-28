import unittest
from p1_audit import folios, markers


class Markup(unittest.TestCase):
    def test_explicit_and_unmarked_breaks(self):
        self.assertEqual(markers('abc<br />def<br> ghi<br/>j'), 2)
        self.assertEqual(markers('a.<br/>b<br/>\nc'), 0)

    def test_markup(self):
        self.assertEqual(markers('<b>ab</b><br/><i>äc</i>'), 1)
        self.assertEqual(markers('<small>a<br/>b</small>'), 0)
        self.assertEqual(markers('<sup>a<br/>b</sup>'), 0)

    def test_locator_drift(self):
        self.assertEqual(folios('<a href="/wiki/Page:foo">99r.3</a>'), ['99r.3'])
        with self.assertRaises(ValueError):
            folios('<a href="/wiki/Page:foo">bad</a>')
