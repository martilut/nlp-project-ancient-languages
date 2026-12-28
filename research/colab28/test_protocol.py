"""Public synthetic tests for the deletion and cue metrics."""

import sys
import unittest
from pathlib import Path

sys.path.insert(
    0, str(next((Path(__file__).parents[1] / "runs").glob("TERM-FT-Angry*")))
)
import design as d


class Protocol(unittest.TestCase):
    def test_equal_counts(self):
        tiny = [
            dict(id=i, chapter="A" if i < 3 else "B", de=s, en=t)
            for i, (s, t) in enumerate(
                [
                    ("Oberhau", "high"),
                    ("Arm", "high"),
                    ("Hand", "hand"),
                    ("Oberhau", "high"),
                    ("Arm", "arm"),
                ]
            )
        ]
        panel = d.match(tiny, "oberhau")
        self.assertEqual(set(panel["ids"]["excluded"]), {1, 2, 4})
        self.assertEqual(set(panel["ids"]["matched"]), {0, 2, 3})
        self.assertEqual(
            panel["metrics"]["excluded"]["chapters"],
            panel["metrics"]["matched"]["chapters"],
        )

    def test_cue(self):
        self.assertEqual(d.cue("High overhead", "oberhau"), 2)
        self.assertEqual(d.cue("highest", "oberhau"), 0)


class Generation(unittest.TestCase):
    def test_endings(self):
        from research.colab28.lengths import generated_length

        self.assertEqual(generated_length([5, 2, 0, 0], 2), 2)
        self.assertEqual(generated_length([5] * 895 + [2], 2), 896)
        self.assertEqual(generated_length([5] * 896, 2), 896)
        self.assertEqual(generated_length([5, 3, 2, 0], [2, 3]), 2)


class MaskedProjection(unittest.TestCase):
    def test_loss_and_gradients(self):
        import torch
        import torch.nn.functional as F

        z = torch.randn(11, 17, requires_grad=True)
        y = torch.tensor([-100] * 7 + [4, 9, 1, 2])
        full = F.cross_entropy(z[:-1], y[1:])
        suffix = int(y.ne(-100).sum()) + 1
        tail = F.cross_entropy(z[-suffix:-1], y[-suffix + 1 :])
        torch.testing.assert_close(full, tail)
        torch.testing.assert_close(
            torch.autograd.grad(full, z)[0], torch.autograd.grad(tail, z)[0]
        )


class Restart(unittest.TestCase):
    def test_existing_predictions_rejected_before_refit(self):
        from tempfile import TemporaryDirectory
        from research.colab28.trial import require_fresh

        for suffix in (".json", "-cf.json", "-loss.json", "-adapter"):
            with self.subTest(suffix=suffix), TemporaryDirectory() as name:
                root = Path(name)
                require_fresh("qwen-full", root)
                (root / ("qwen-full" + suffix)).touch()
                with self.assertRaises(FileExistsError):
                    require_fresh("qwen-full", root)
                require_fresh("qwen-oberhau-excluded", root)
