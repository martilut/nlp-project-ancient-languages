"""Diagnostic matched deletion controls for CPU-05, train/dev only."""
from collections import defaultdict
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "cpu26"))
from common import Run, words, family, tf, np
from cpu05 import CUES, masks, LinearSVC, balanced_accuracy_score

SEEDS = list(range(42, 47))


def matched(keep, strata, seed):
    groups = defaultdict(list)
    for i, key in enumerate(strata):
        groups[key].append(i)
    rng = np.random.default_rng(seed)
    alt = keep.copy()
    for ids in groups.values():
        alt[ids] = rng.permutation(keep[ids])
    for ids in groups.values():
        if alt[ids].sum() != keep[ids].sum():
            raise ValueError("Stratum count changed")
    return alt


def main():
    run = Run()
    published = json.loads((Path(__file__).resolve().parents[1] / 'CPU-05/summary.json').read_text())
    tr = [words(r["de"]) for r in run.train]
    docs = np.array([" ".join(w) for w in tr], dtype=object)
    queries = [" ".join(words(r["de"])) for r in run.dev]
    labels = [set(words(r["en"])) for r in run.train + run.dev]
    records = {}
    for k, original in published["families"].items():
        if not 5 <= original["positive"] <= 93:
            continue
        cues = set(CUES[k].split())
        y = np.array([int(bool(en & cues)) for en in labels])
        train_y, dev_y = y[:len(tr)], y[len(tr):]
        if dev_y.sum() != original["positive"]:
            raise ValueError("Label change")
        keep = masks(tr, k)[0]["family"]
        if any(family(token) == k for i, doc in enumerate(tr) if keep[i] for token in doc):
            raise ValueError("Holdout failed")
        groups = [r["chapter"] for r in run.train]
        designs = {
            "size": ["all"] * len(groups),
            "chapter": groups,
            "cue": list(train_y),
            "joint": list(zip(groups, train_y)),
        }
        seen = {}

        def score(mask):
            key = mask.tobytes()
            if key not in seen:
                vec = tf(True)
                X = vec.fit_transform(docs[mask])
                Z = vec.transform(queries)
                yt = train_y[mask]
                if len(set(yt)) == 1:
                    pred = np.full(len(queries), yt[0])
                else:
                    clf = LinearSVC(class_weight="balanced", random_state=42)
                    pred = clf.fit(X, yt).predict(Z)
                seen[key] = round(float(balanced_accuracy_score(dev_y, pred)), 5)
            return seen[key]

        rec = records[k] = dict(family=score(keep), kept=int(keep.sum()),
                                positives_kept=int(train_y[keep].sum()))
        if rec["family"] != original["family"]["char"]["balanced"]:
            raise ValueError("Original family baseline changed")
        for design, strata in designs.items():
            samples = [matched(keep, strata, s) for s in SEEDS]
            rec[design] = dict(scores=[score(mask) for mask in samples],
                               restored=[int((mask & ~keep).sum()) for mask in samples])
        if rec["size"]["scores"][0] != original["random"]["char"]["balanced"]:
            raise ValueError("Size-only control changed")
        print("Verified family", len(records), flush=True)

    baseline = float(np.mean([r["family"] for r in records.values()]))
    if len(records) != 21 or round(baseline, 5) != published["macro"]["family"]["char"]:
        raise ValueError("Eligibility or macro changed")
    result = {}
    for design in designs:
        scores = np.array([r[design]["scores"] for r in records.values()])
        restored = np.array([r[design]["restored"] for r in records.values()])
        result[design] = dict(macro=scores.mean(axis=0).tolist(),
                              mean=float(scores.mean()), gap=float(scores.mean()-baseline),
                              restored=restored.sum(axis=0).tolist())
    run.finish(dict(seeds=SEEDS, primary=len(records), baseline=baseline, controls=result,
                    inputs=run.files, families=records))


if __name__ == "__main__":
    main()
