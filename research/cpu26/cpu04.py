"""Family retrieval and descriptive cross-text measures."""

from collections import Counter, defaultdict
from common import Run, words, family, tf, mean, np
from scipy.spatial.distance import jensenshannon
from sklearn.feature_extraction.text import CountVectorizer


def bm25(docs, queries):
    v = CountVectorizer()
    x = v.fit_transform(docs).astype(float)
    lengths = np.asarray(x.sum(axis=1)).ravel()
    idf = np.log((len(docs) + 1) / ((x > 0).sum(axis=0).A1 + 0.5))
    norm = 1.2 * (0.25 + 0.75 * lengths / lengths.mean())
    x.data = 2.2 * x.data / (x.data + np.repeat(norm, np.diff(x.indptr)))
    return (v.transform(queries).multiply(idf) @ x.T).toarray()


def shift(train, rows, normal):
    base = Counter(w for row in train for w in row)
    vocab = {normal(w) for w in base}

    def tri(w):
        s = "^" + w + "$"
        return [s[i : i + 3] for i in range(len(s) - 2)]

    def count(c):
        return Counter(t for row in c for w in row for t in tri(w))

    a = count(train)
    b = count(rows)
    keys = sorted(a.keys() | b.keys())
    freq = Counter(w for row in rows for w in row)

    def oov(fn, known):
        return round(
            sum(n for w, n in freq.items() if fn(w) not in known) / freq.total(), 5
        )

    prefixes = Counter()
    for t, n in a.items():
        prefixes[t[:2]] += n
    alphabet = len({t[-1] for t in a}) + 1
    loss = (
        -sum(
            n * np.log2((a[t] + 0.1) / (prefixes[t[:2]] + 0.1 * alphabet))
            for t, n in b.items()
        )
        / b.total()
    )
    return dict(
        words=freq.total(),
        oov=oov(str, base),
        normalized=oov(normal, vocab),
        js_distance=round(
            float(jensenshannon([a[t] for t in keys], [b[t] for t in keys], base=2)), 5
        ),
        trigram_perplexity=round(float(2**loss), 4),
    )


def main():
    run = Run()
    counts = defaultdict(Counter)
    for line in run.check("ridges-train.tsv").read_text().splitlines():
        if not line.strip():
            continue
        a, b = line.casefold().split("\t")
        counts[a][b] += 1
    lookup = {w: c.most_common(1)[0][0] for w, c in counts.items()}

    def norm(w):
        return lookup.get(w, w)

    train = [words(r["de"]) for r in run.train]
    dev = [words(r["de"]) for r in run.dev]
    result = {"transfer": {}}
    for name in ["dev", "ringeck-review", "danzig-review", "ref-core-train"]:
        rows = dev if name == "dev" else [words(r["de"]) for r in run.load(name)]
        result["transfer"][name] = shift(train, rows, norm)
    for n in [1, 2]:
        alt = run.load(f"N{n}-local-01/meyer-normalized")
        assert {r["id"] for r in alt} == {r["id"] for r in run.dev}
        result["transfer"][f"N{n}_query_only"] = shift(
            train, [words(r["de"]) for r in alt], norm
        )
    docs = [" ".join(w) for w in train]
    tags = [{family(t) for t in w} for w in train]
    queries = []
    for r, w in zip(run.dev, dev):
        seen = set()
        for i, t in enumerate(w):
            k = family(t)
            if k and k not in seen:
                seen.add(k)
                q = w[max(0, i - 6) : i + 7]
                queries.append(
                    dict(
                        id=r["id"],
                        family=k,
                        q=q,
                        token=t,
                        masked=[a for a in q if family(a) != k],
                    )
                )
    gold = np.array([[r["family"] in s for s in tags] for r in queries])
    assert gold.any(axis=1).all()
    result["queries"] = len(queries)
    from math import comb

    result["random_hit5"] = mean(
        1 - comb(len(train) - int(row.sum()), 5) / comb(len(train), 5) for row in gold
    )
    chars = bm = None
    for mode in ["exact", "bm25", "word", "char", "normalized", "masked", "hybrid"]:
        fn = norm if mode == "normalized" else str
        texts = [
            " ".join(map(fn, r["masked" if mode == "masked" else "q"])) for r in queries
        ]
        if mode == "exact":
            scores = np.array(
                [[float(r["token"] in w) for w in train] for r in queries]
            )
        elif mode == "bm25":
            scores = bm25(docs, texts)
            bm = scores / np.maximum(scores.max(axis=1, keepdims=True), 1e-8)
        elif mode == "hybrid":
            scores = bm + chars
        else:
            v = tf(mode == "char")
            x = v.fit_transform([" ".join(map(fn, w)) for w in train])
            scores = (v.transform(texts) @ x.T).toarray()
            if mode == "char":
                chars = scores
        ranks = []
        for r, good, s in zip(queries, gold, scores):
            order = np.argsort(-s, kind="stable")
            found = [j for j in order if s[j] > 0]
            rank = next((i for i, j in enumerate(found, 1) if good[j]), 0)
            ranks.append(rank)
            r[mode + "_ids"] = [run.train[j]["id"] for j in found[:10]]
        result[mode] = {f"hit{n}": mean(0 < j <= n for j in ranks) for n in (1, 5, 10)}
        result[mode]["mrr"] = mean(1 / j if j else 0 for j in ranks)
    run.save("retrieval", queries)
    run.finish(result)


if __name__ == "__main__":
    main()
