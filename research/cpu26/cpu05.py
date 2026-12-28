"""English marker prediction with refitted models after each training exclusion."""

from collections import Counter
from common import Run, words, family, tf, mean, np
from sklearn.svm import LinearSVC
from sklearn.metrics import balanced_accuracy_score

CUES = dict(
    sterck="strong strongly strongest strength",
    schwach="weak weakly weakness",
    ochs="ox oxen",
    winden="twist twisting twists wind winding",
    binden="bind binding binds",
    versetzen="parry parries parrying displace displacing",
    abnehmen="remove removing",
    zucken="pull pulling jerk jerking",
    stueck="piece pieces device devices technique techniques",
    bloss="opening openings",
    hau="cut cuts cutting",
    oberhau="high overhead",
    unterhau="low rising",
    ort="point points",
    klinge="blade blades",
    schneide="edge edges",
    hut="guard guards",
    schwert="sword swords",
    zufechten="onset",
    stoss="thrust thrusts thrusting",
    schlag="strike strikes striking blow blows",
    vor="before",
    nach="after",
    indes="meanwhile",
    fechten="fence fencing fight fighting",
    zwerch="crosswise thwart",
    dolch="dagger daggers",
    stange="staff pole",
    pflug="plow plough",
    alber="fool",
    schnitt="slice slicing slices",
)


def masks(tokens, k):
    counts = Counter(t for row in tokens for t in row if family(t) == k)
    form = counts.most_common(1)[0][0]
    surface = np.array([form not in w for w in tokens])
    held = np.array([not counts.keys() & set(w) for w in tokens])
    assert not (held & ~surface).any()
    return dict(
        full=np.ones(len(tokens), dtype=bool),
        surface=surface,
        family=held,
        random=np.random.default_rng(42).permutation(held),
    ), form


def fit(train, y, dev):
    majority = int(y.sum() > len(y) / 2)
    result = {"majority": np.full(len(dev), majority)}
    for char in (False, True):
        v = tf(char)
        X = v.fit_transform(train)
        Z = v.transform(dev)
        name = "char" if char else "word"
        sim = (Z @ X.T).toarray()
        result[name + "_nn"] = y[sim.argmax(axis=1)]
        if len(set(y)) == 1:
            result[name] = result["majority"]
        else:
            result[name] = (
                LinearSVC(class_weight="balanced", random_state=42).fit(X, y).predict(Z)
            )
    return result


def main():
    run = Run()
    train = [words(r["de"]) for r in run.train]
    dev = [words(r["de"]) for r in run.dev]
    docs = np.array([" ".join(w) for w in train], dtype=object)
    queries = [" ".join(w) for w in dev]
    labels = [set(words(r["en"])) for r in run.train + run.dev]
    results = {}
    private = {}
    for k, c in CUES.items():
        relevant = np.array([any(family(t) == k for t in row) for row in dev])
        if not relevant.any():
            continue
        y = np.array([int(bool(en.intersection(c.split()))) for en in labels])
        train_y, test = y[: len(train)], y[len(train) :]
        conditions, form = masks(train, k)
        main_target = (test == 1) & relevant
        surface_target = (test == 1) & np.array([form in row for row in dev])
        rec = results[k] = dict(
            dev=int(relevant.sum()),
            positive=int(test.sum()),
            positives_in_family=int(main_target.sum()),
            surface_positive=int(surface_target.sum()),
        )
        private[k] = {}
        for mode, keep in conditions.items():
            preds = fit(docs[keep], train_y[keep], queries)
            private[k][mode] = {name: arr.tolist() for name, arr in preds.items()}
            row = rec[mode] = dict(n=int(keep.sum()), positive=int(train_y[keep].sum()))
            for name, p in preds.items():
                row[name] = dict(
                    balanced=round(float(balanced_accuracy_score(test, p)), 5)
                    if len(set(test)) == 2
                    else None,
                    recall=mean(p[main_target]),
                    surface_recall=mean(p[surface_target]),
                )
    primary = [r for r in results.values() if 5 <= r["positive"] <= len(dev) - 5]
    macro = {}
    for mode in conditions:
        macro[mode] = {
            name: mean(r[mode][name]["balanced"] for r in primary) for name in preds
        }
    run.save("dev_predictions", dict(ids=[r["id"] for r in run.dev], outputs=private))
    run.finish(dict(primary=len(primary), macro=macro, families=results))


if __name__ == "__main__":
    main()
