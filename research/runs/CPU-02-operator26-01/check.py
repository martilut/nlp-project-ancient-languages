"""Public aggregate and toy-data check."""
import json
from pathlib import Path
import tempfile
import hashlib
from same_form import main
base = Path(__file__).resolve().parent
s = json.loads((base/'summary.json').read_text())
assert sum(s["context_outcomes"].values()) == s["forms"] == 14
assert s["without_singleton_classes"]["selected"] < s["selected"] <= s["eligible"]
with tempfile.TemporaryDirectory() as tmp:
    folder = Path(tmp)
    (folder/'summary.json').write_bytes((base.parent/'CPU-02/summary.json').read_bytes())
    toy = [dict(id=i, form="fixed", label=x, prediction={"form": "A", "context": x})
           for i,x in enumerate("AAABB")]
    raw = json.dumps({"toy": toy}).encode()
    (folder/'clusters.json').write_bytes(raw)
    (folder/'manifest.json').write_text(json.dumps(
        dict(inputs=s["inputs"], sha256={"clusters.json": hashlib.sha256(raw).hexdigest()})))
    main(folder, folder/'results')
    out = json.loads((folder/'results/summary.json').read_text())
    assert out["form"]["macro_balanced"] == 0.5
    assert out["form"]["pooled_correct"] == 3
    assert out["context"]["macro_balanced"] == 1
print("Fixed spelling check passed")
