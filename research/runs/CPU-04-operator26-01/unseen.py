"""Rescore CPU-04 family retrieval with and without exact query forms."""
import hashlib
import json
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cpu26"))
from common import Run, words, family

def main():
    run = Run()
    folder = Path(sys.argv[3])
    raw = (folder/"retrieval.json").read_bytes()
    manifest = json.loads((folder/"manifest.json").read_text())
    if hashlib.sha256(raw).hexdigest()!=manifest["sha256"]["retrieval.json"]:
        raise ValueError("Private file hash mismatch")
    targets = json.loads((Path(__file__).resolve().parents[1]/"CPU-04/summary.json").read_text())
    queries = json.loads(raw)
    train = {r["id"]:set(words(r["de"])) for r in run.train}
    for path in ["meyer-train.jsonl","meyer-dev.jsonl","ridges-train.tsv"]:
        run.check(path)
        if run.files[path]!=manifest["inputs"][path]:
            raise ValueError("Corpus hash mismatch")
    expected = {}
    for r in run.dev:
        for t in words(r["de"]):
            if family(t):
                expected.setdefault((r["id"],family(t)),t)
    if len(queries)!=len(expected) or {(r["id"],r["family"]):r["token"] for r in queries}!=expected:
        raise ValueError("Query set mismatch")
    vocab = set().union(*train.values())
    tags = {i:{family(t) for t in w} for i,w in train.items()}
    for q in queries:
        if bool(q["exact_ids"])!=(q["token"] in vocab):
            raise ValueError("Exact-index mismatch")
    result = {}
    for group in ("all","seen","unseen"):
        part = [r for r in queries if group=="all" or (r["token"] in vocab)==(group=="seen")]
        rec = result[group] = dict(n=len(part), passages=len({r["id"] for r in part}),
                                   families=len({r["family"] for r in part}))
        for method in ("exact","bm25","word","char","normalized","masked","hybrid"):
            hits = sum(any(r["family"] in tags[i] for i in r[method+"_ids"][:5]) for r in part)
            rec[method] = hits
            if group=="all" and round(hits/len(part),5)!=targets[method]["hit5"]:
                raise ValueError("Original result mismatch")
    run.finish(dict(inputs=run.files, hit5_counts=result))

if __name__=="__main__":
    main()
