import unittest
import numpy as np
from .cpu_study import features, similarity, tokens, chapter_draws


class StudyTests(unittest.TestCase):
    def test_exact_lexical_match(self):
        for mode in ('word', 'char', 'term'):
            matrix = similarity([['move', 'left'], ['ort', 'right']], [['ort', 'right']], mode)
            self.assertEqual(matrix.shape, (1, 2))
            self.assertGreater(matrix[0, 1], matrix[0, 0])

    def test_context_retains_direction(self):
        self.assertNotEqual(features(tokens("Arm Ort"), 'term'),
                            features(tokens("Ort Arm"), 'term'))
        self.assertFalse(features(['arm', 'point'], 'term'))

    def test_whole_chapter(self):
        idx = next(chapter_draws(np.array(['a', 'a', 'b', 'c'])))
        self.assertEqual(sum(idx == 0), sum(idx == 1))

    def test_no_vocabulary_overlap(self):
        for mode in ('word', 'char', 'term'):
            matrix = similarity([['aaaa']], [['bbbb']], mode)
            self.assertEqual(matrix[0, 0], 0)
