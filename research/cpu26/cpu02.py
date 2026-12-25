"""Context clusters and held-chapter English rendering probes."""

from collections import Counter, defaultdict
from common import Run, words, family, mean, tf, np
from sklearn.cluster import KMeans, AgglomerativeClustering
from sklearn.metrics import adjusted_rand_score, balanced_accuracy_score
from sklearn.svm import LinearSVC
from sklearn.model_selection import GroupKFold

CUES = {
    "sterck": ["strong", "strongly", "strength", "strongest"],
    "winden": ["twist", "twisting", "twists"],
    "stueck": ["device", "devices", "technique", "techniques", "piece", "pieces"],
    "hau": ["cut", "cuts", "cutting"],
    "schneide": ["edge", "edges", "slice", "slicing"],
    "klinge": ["blade", "blades"],
    "versetzen": ["parry", "parrying", "parries", "displace", "displacing"],
    "schlag": ["strike", "strikes", "striking", "blow", "blows"],
    "zucken": ["pull", "pulling", "jerk", "jerking"],
    "bloss": ["opening", "openings"],
    "binden": ["bind", "binding"],
    "ort": ["point", "points"],
    "fechten": ["fence", "fencing", "fight", "fighting"],
}


def features(w, i, k):
    masked = ["target" if family(x) == k else x for x in w]
    context = " ".join(masked[max(0, i - 6) : i + 7])
    return dict(
        form=w[i],
        context=context,
        char=context,
        full=" ".join(masked),
        combined=w[i] + " " + context,
    )


def probe(samples):
    y = np.array([r["label"] for r in samples])
    groups = [r["chapter"] for r in samples]
    metrics = {}
    for mode in ["majority", "form", "context", "char", "full", "combined"]:
        docs = [r[mode] if mode != "majority" else "fixed" for r in samples]
        pred = y.copy()
        for a, b in GroupKFold(n_splits=min(5, len(set(groups)))).split(
            docs, y, groups
        ):
            vec = tf(mode in ("form", "char"))
            X = vec.fit_transform([docs[i] for i in a])
            if mode == "majority" or len(set(y[a])) == 1:
                pred[b] = Counter(y[a]).most_common(1)[0][0]
            else:
                model = LinearSVC(random_state=42, class_weight="balanced").fit(X, y[a])
                pred[b] = model.predict(vec.transform([docs[i] for i in b]))
        metrics[mode] = dict(
            accuracy=mean(pred == y),
            balanced=round(balanced_accuracy_score(y, pred), 4),
        )
        for s, v in zip(samples, pred):
            s.setdefault("prediction", {})[mode] = str(v)
    # Rendering-held-out open-set proxy: rank by cosine distance from known contexts.
    from sklearn.metrics import roc_auc_score

    auc = []
    for label in sorted(set(y)):
        for chapter in sorted(set(groups)):
            a = [s for s in samples if s["chapter"] != chapter and s["label"] != label]
            b = [s for s in samples if s["chapter"] == chapter]
            if not a or len({s["label"] == label for s in b}) < 2:
                continue
            vec = tf()
            X = vec.fit_transform([s["context"] for s in a])
            sim = (vec.transform([s["context"] for s in b]) @ X.T).toarray()
            auc.append(
                roc_auc_score([s["label"] == label for s in b], 1 - sim.max(axis=1))
            )
    return dict(n=len(samples), folds=len(auc), novel_auc=mean(auc), models=metrics)


def main():
    run = Run()
    groups = defaultdict(list)
    for r in run.train:
        w = words(r["de"])
        en = set(words(r["en"]))
        for i, t in enumerate(w):
            k = family(t)
            if k:
                matches = en.intersection(CUES.get(k, []))
                groups[k].append(
                    dict(
                        id=r["id"],
                        position=i,
                        chapter=r["chapter"],
                        label=next(iter(matches)) if len(matches) == 1 else None,
                        **features(w, i, k),
                    )
                )
    result = {}
    for k, rows in groups.items():
        if len(rows) < 10:
            continue
        X = tf().fit_transform([r["context"] for r in rows])
        km = KMeans(n_clusters=2, random_state=42, n_init=10).fit_predict(X)
        ward = AgglomerativeClustering(n_clusters=2).fit_predict(X.toarray())
        for s, c, d in zip(rows, km, ward):
            s.update(cluster=int(c), ward=int(d))
        rec = result[k] = dict(
            n=len(rows), agreement=round(adjusted_rand_score(km, ward), 4)
        )
        # One occurrence per passage avoids duplicating a passage-level label.
        ids = Counter(r["id"] for r in rows)
        unique = [r for r in rows if ids[r["id"]] == 1 and r["label"]]
        cnt = Counter(r["label"] for r in unique)
        eligible = [r for r in unique if cnt[r["label"]] >= 5]
        if (
            len({r["label"] for r in eligible}) >= 2
            and len({r["chapter"] for r in eligible}) >= 3
        ):
            rec["probe"] = probe(eligible)
            rec["proxy_ari"] = round(
                adjusted_rand_score(
                    [r["cluster"] for r in eligible], [r["label"] for r in eligible]
                ),
                4,
            )
    run.save("clusters", groups)
    run.finish(result)


if __name__ == "__main__":
    main()
