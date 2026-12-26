"""Verify stratified sampling and all published macros."""
import json
from pathlib import Path
from matched import matched, np
base = Path(__file__).resolve().parent
s = json.loads((base/'summary.json').read_text())
old = json.loads((base.parent/'CPU-05/summary.json').read_text())
x = np.array([True, False, True, True, False, True, False])
for seed in s['seeds']:
    y = matched(x, ["a", "a", "b", "b", "c", "c", "c"], seed)
    assert y[:2].sum() == 1 and y[2:4].all() and y[4:].sum() == 1
assert s["primary"] == len(s["families"]) == old["primary"]
for k, r in s["families"].items():
    assert r["family"] == old["families"][k]["family"]["char"]["balanced"]
    assert r["size"]["scores"][0] == old["families"][k]["random"]["char"]["balanced"]
for design in ["size", "chapter", "cue", "joint"]:
    rows = [r[design]["scores"] for r in s["families"].values()]
    np.testing.assert_allclose(np.mean(rows, axis=0), s["controls"][design]["macro"])
    np.testing.assert_allclose(np.mean(rows) - s["baseline"], s["controls"][design]["gap"])
print("Stratum and macro checks passed")
