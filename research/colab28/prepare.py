from pathlib import Path
import sys
import json

sys.path.insert(0, str(next(Path("research/runs").glob("TERM-FT-Angry*"))))
import design as d

root = Path(sys.argv[1])
tr = d.train(root)
dev = d.dev(root)
bank = root / "CPU-03-replay/counterfactuals.json"
assert d.sha(bank) == "3e86094a65774a35869456f3d4c23e5b8c596c8f7d43750a6f23620c4e99eb15"
edits = json.loads(bank.read_text())
arms = {}
for k in ("oberhau", "ochs", "sterck", "winden", "schwach"):
    p = d.match(tr, k)
    arms["full"] = p["ids"]["full"]
    for j in ("excluded", "matched"):
        arms[k + "-" + j] = p["ids"][j]
    print(k, len(p["pairs"]), p["metrics"]["excluded"]["substring_only"])
sources = {r["id"]: r["de"] for r in dev}
assert all(sources[e["id"]] == e["original"] for e in edits)
payload = dict(
    train={r["id"]: [r["de"], r["en"]] for r in tr},
    dev=sources,
    cf={str(i): e["modified"] for i, e in enumerate(edits)},
    arms=arms,
)
f = root / "colab28/input.json"
f.write_text(json.dumps(payload, ensure_ascii=False))
print(d.sha(f))
