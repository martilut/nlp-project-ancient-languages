"""Verify partition arithmetic against CPU-04's original public summary."""
import json
from pathlib import Path
base = Path(__file__).resolve().parent
s = json.loads((base/'summary.json').read_text())["hit5_counts"]
published = json.loads((base.parent/'CPU-04/summary.json').read_text())
assert s["all"]["n"] == published["queries"]
assert s["all"]["n"] == s["seen"]["n"] + s["unseen"]["n"]
assert s["unseen"]["exact"] == 0 and s["seen"]["exact"] == s["seen"]["n"]
for method in ("exact", "bm25", "word", "char", "normalized", "masked", "hybrid"):
    assert all(0 <= g[method] <= g["n"] for g in s.values())
    assert s["seen"][method] + s["unseen"][method] == s["all"][method]
    assert round(s["all"][method]/s["all"]["n"],5)==published[method]["hit5"]
print("Query partition check passed")
