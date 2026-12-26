import unittest
from audit import counts, credit


class Checks(unittest.TestCase):
    def test_denominators(self):
        def edge(a, b, g, n):
            return dict(a=a, b=b, group_a=g, group_b='outside', k=n)
        hits = counts({4, 5}, [edge(1, 4, 'train', 8), edge(2, 4, 'test', 9),
                                edge(3, 5, 'dev', 7), edge(4, 6, 'outside', 8),
                                edge(6, 5, 'outside', 9), edge(9, 5, 'nested', 22)], 'k', 8)
        self.assertEqual(hits, dict(train=1, dev=0, test=1, any_core=1, internal=2))

    def test_layer_isolation(self):
        boxes = ['A Translation | license = copyrighted', 'B 1570 Transcription | license = attribution']
        self.assertEqual(credit(boxes, 'A', 'Translation'), 'copyrighted')
        with self.assertRaises(ValueError):
            credit(boxes, 'A', '1570 Transcription')
        with self.assertRaises(ValueError):
            credit(boxes * 2, 'A', 'Translation')
