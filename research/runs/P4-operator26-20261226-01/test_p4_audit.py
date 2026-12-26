import unittest
from p4_audit import inspect


class Tests(unittest.TestCase):
    def test_intervening_word(self):
        result = inspect('dreÿ X stuck')
        self.assertTrue(result['three_piece_gap01'])
        self.assertFalse(result['three_piece_direct'])
        self.assertFalse(inspect('drey X Y stuck')['three_piece_gap01'])

    def test_wide_window(self):
        r = inspect('drei wunder ' + 'x '*12 + 'wind')
        self.assertFalse(r['three_wind_window'])
        self.assertTrue(r['three_wind_window20'])

    def test_terms_are_distinct(self):
        self.assertFalse(inspect('drei wunder hau hau schnit')['three_actions'])
        self.assertTrue(inspect('drei wunder hau stich schnit')['three_actions'])

    def test_formula(self):
        r = inspect('hebt sich an')
        self.assertTrue(r['incipit'] and r['broad_heb'])
        self.assertFalse(r['exact'])
