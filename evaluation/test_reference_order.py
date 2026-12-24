import unittest

from sacrebleu.metrics import CHRF
from .reference_order import panel_chrf


class ReferenceOrder(unittest.TestCase):
    def test_empty_output_tie(self):
        predictions = ["Cut left", ""]
        a = ["Cut left", "Parry"]
        b = ["Cut left!", "Step forward on the right foot"]
        for words in (0, 2):
            metric = CHRF(word_order=words)
            result = panel_chrf(predictions, {"a": a, "b": b}, word_order=words)
            self.assertEqual(result, panel_chrf(predictions, {"b": b, "a": a}, word_order=words))
            self.assertEqual(result["primary"], metric.corpus_score(predictions, [a, b]).score)
            self.assertEqual(result["reversed"], metric.corpus_score(predictions, [b, a]).score)
            self.assertNotEqual(result["primary"], result["reversed"])
            self.assertEqual(result["individual"]["a"], metric.corpus_score(predictions, [a]).score)
            self.assertEqual(result["individual"]["b"], metric.corpus_score(predictions, [b]).score)

    def test_single_reference_parity_and_failed_batch(self):
        a = ["Parry", "Strike"]
        for preds in (["Parry", ""], ["", ""]):
            self.assertEqual(panel_chrf(preds, {"a": a})["primary"],
                             CHRF().corpus_score(preds, [a]).score)

    def test_incomplete_streams(self):
        for stream in ([], [" "], [None], ["Parry", "Strike"]):
            with self.assertRaises(ValueError):
                panel_chrf([""], {"a": ["Cut"], "b": stream})
