"""Recompute the reported full panel and optional sensitivity panels offline."""
import hashlib
import json
from pathlib import Path
import sys

import numpy as np
from sacrebleu.metrics import BLEU, CHRF

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from evaluation.statistical_tests import ChapterSamples


def check(actual, expected, label):
    np.testing.assert_allclose(actual, expected, rtol=0, atol=1e-8, err_msg=label)


def replay(rows, data):
    if len(rows) != 98 or len({r["id"] for r in rows}) != 98:
        raise ValueError("Expected 98 distinct development IDs")
    keys = set(data["plan"])
    if any(set(r["systems"]) != keys for r in rows):
        raise ValueError("Include every completed system, including empty outputs")
    panel = [[r["id"], r["chapter"], r["en"]] for r in rows]
    payload = json.dumps(panel, ensure_ascii=False, separators=(",", ":")).encode()
    if hashlib.sha256(payload).hexdigest() != data["panel_sha256"]:
        raise ValueError("Development IDs, chapters, references or ordering changed")
    for scope, target in data["sets"].items():
        if scope == "full":
            selected = rows
        elif not any("include" in r for r in rows):
            print(scope, "skipped (no private masks supplied)")
            continue
        else:
            flags = [r["include"][scope] for r in rows]
            if any(type(x) is not bool for x in flags):
                raise ValueError("Expected a boolean for each sensitivity mask")
            if hashlib.sha256(bytes(flags)).hexdigest() != data["mask_sha256"][scope]:
                raise ValueError(f"{scope} mask differs from the scored panel")
            selected = [r for r, keep in zip(rows, flags) if keep]
        if len(selected) != target["n"] or len({r["chapter"] for r in selected}) != 7:
            raise ValueError(f"Incorrect panel size or chapter coverage for {scope}")
        samples = ChapterSamples([r["chapter"] for r in selected])
        refs = [[r["en"] for r in selected]]
        scores = {}
        for key in data["plan"]:
            hyp = [r["systems"][key] for r in selected]
            scores[key] = samples.scores(hyp, refs)
            check(scores[key][0], target["scores"][key], key)
            if scope == "full":
                arm = data["arms"][key]
                check(CHRF(word_order=2).corpus_score(hyp, refs).score, arm["chrFpp"], key)
                check(BLEU().corpus_score(hyp, refs).score, arm["BLEU"], key)
        for label, expected in target["paired"].items():
            after, before = label.split(" minus ")
            got = samples.summarize(scores[after] - scores[before])
            for field in ("delta_chrF", "interval95"):
                check(got[field], expected[field], label)
            # The public receipt withholds chapter labels.
            check(sorted(got["without_chapter"].values()), sorted(expected["without_chapter"]), label)
            print(scope, label, round(got["delta_chrF"], 4), got["interval95"])


if __name__ == "__main__":
    with Path(sys.argv[1]).open(encoding="utf-8") as f:
        replay([json.loads(line) for line in f], json.loads((HERE / "aggregates.json").read_text()))
