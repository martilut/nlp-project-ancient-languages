import unittest
from registry import check_report


class BoardRegistration(unittest.TestCase):
    def test_require_runs(self):
        for body, rows in [('', set()), ('Board conditions: m1,m2', {'m1'}),
                           ('Board conditions: study', {'m2'}), ('Board conditions: ', set())]:
            with self.assertRaises(ValueError):
                check_report('new-run', body, rows)

    def test_accept_complete(self):
        check_report('new-run', 'Board conditions: m1, m2', {'m1','m2'})
        check_report('new-run', 'Board conditions: study', set())
