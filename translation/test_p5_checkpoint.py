import unittest
from tempfile import TemporaryDirectory
from pathlib import Path
import torch
from .p5_checkpoint import identity, restore


class Resume(unittest.TestCase):
    def setUp(self):
        tmp = TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.p = Path(tmp.name) / "ref.pt"
        self.model = torch.nn.Linear(2, 1)
        self.opt = torch.optim.AdamW(self.model.parameters())
        self.x = torch.ones(1, 2)
        self.key = self.key_for("ref")
        for _ in range(16):
            self.opt.zero_grad()
            self.model(self.x).sum().backward()
            self.opt.step()
        self.state = dict(
            identity=self.key,
            step=16,
            adapter=self.model.state_dict(),
            optimizer=self.opt.state_dict(),
        )

    def key_for(self, arm):
        return identity(self.model, self.x, arm, "recipe", "weights", 42, 64, self.opt)

    def test_partial(self):
        torch.save(self.state, self.p)
        model = torch.nn.Linear(2, 1)
        opt = torch.optim.AdamW(model.parameters())
        self.assertEqual(restore(self.p, self.key, model, opt, 64), 16)
        torch.testing.assert_close(model.weight, self.model.weight)
        self.assertEqual(float(opt.state[model.weight]["step"]), 16)

    def test_invalid(self):
        for key, step in [
            ("foreign", 64),
            (None, 64),
            (self.key, 80),
            (self.key, 32),
            (self.key, 3),
        ]:
            torch.save(dict(self.state, identity=key, step=step), self.p)
            with self.assertRaises(ValueError):
                restore(self.p, self.key, self.model, self.opt, 64)

    def test_identity(self):
        self.assertNotEqual(self.key, self.key_for("ref"))
        self.assertNotEqual(self.key_for("ref"), self.key_for("shuffled"))

    def test_bad_optimizer(self):
        from copy import deepcopy

        for case in ("missing", "rate", "nan", "shape", "negative"):
            with self.subTest(case=case):
                state = deepcopy(self.state)
                opt = state["optimizer"]
                slot = opt["state"][0]
                if case == "missing":
                    del opt["state"][1]
                elif case == "rate":
                    opt["param_groups"][0]["lr"] *= 2
                elif case == "nan":
                    slot["exp_avg"].fill_(float("nan"))
                elif case == "shape":
                    slot["exp_avg"] = torch.zeros(5)
                else:
                    slot["exp_avg_sq"].fill_(-1)
                torch.save(state, self.p)
                with self.assertRaises(ValueError):
                    restore(self.p, self.key, self.model, self.opt, 64)
