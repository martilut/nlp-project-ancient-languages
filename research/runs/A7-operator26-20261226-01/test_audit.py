import unittest
from lxml import html
from audit import component_groups, page_match, pieces, ranks, section_boundaries


class Checks(unittest.TestCase):
    def test_fragment_markers(self):
        src = '<section begin="5"/>a{{dec|u|b}}c<section end="15"/>'
        self.assertEqual(page_match(src, 'X.5', 'abc'), 'page_only')
        self.assertEqual(section_boundaries(src, 'abc'), '5-15')
        self.assertEqual(page_match(src, 'X.5', 'd'), 'missing')
        self.assertEqual(page_match(src.replace('15', '5'), 'X.5', 'abc'), 'section')

    def test_inline_text(self):
        cell = html.fromstring('<td><small><a href="/wiki/Page:X">1</a></small>a'
                               '<sup>b</sup>c<sup><a href="#cite_note-2">2</a></sup>d</td>')
        self.assertEqual(pieces(cell), [('Page:X', '1', 'abcd')])
        self.assertEqual(pieces(cell, drop_sup=True), [('Page:X', '1', 'acd')])

    def test_transitive_family(self):
        pairs = {1: ('abc','xy'), 2: ('xy','pq'), 3: ('pq','efg'), 5: ('op','xz')}
        self.assertEqual(component_groups(pairs, 2), {1:1, 2:1, 3:1, 5:5})

    def test_only_unique_winner_counts(self):
        results = list(ranks({1: ('abcd','abcd'), 2: ('abcd','abcd')}))
        self.assertEqual(sum(a>b for _,a,_,b in results), 0)
