"""Archived output relations and synthetic German interventions."""

from common import Run, words, tf, mean, np, re, json
from evaluation.translation_metrics import read
from sacrebleu.metrics import CHRF
from scipy.stats import spearmanr

BODY = "hand|arm|foot|leg|ear|shoulder|side|knee|eye|elbow|thigh|cheek|hip"
EDIT = {
    "height": {"oben": "unden", "unden": "oben", "unten": "oben"},
    "number": {"zwey": "drey", "drey": "zwey", "zwei": "drei", "drei": "zwei"},
    "edge": {
        a + s + " schneid" + t: b + s + " schneid" + t
        for a, b in [("lang", "kurtz"), ("kurtz", "lang")]
        for s in ("", "er", "e", "en")
        for t in ("", "t", "e", "en")
    },
    "time": {"zuvor": "hernach", "hernach": "zuvor"},
    "negation": {"nicht": ""},
    "action": {"hauw": "stich", "stich": "hauw"},
}


def slots(s):
    s = " ".join(words(s))
    out = set()
    for side, target in re.findall(r"\b(left|right) (" + BODY + r")\b", s):
        out.add(("side", side, target))
    for edge in re.findall(r"\b(long|short) edge\b", s):
        out.add(("edge", edge, "edge"))
    for num, act in re.findall(
        r"\b(two|three|four) (cuts?|thrusts?|strikes?|steps?)\b", s
    ):
        out.add(("count", num, act.rstrip("s")))
    for act in re.findall(r"\b(?:not|never) (cut|strike|thrust|step|parry)\b", s):
        out.add(("negation", "not", act))
    for act, target in re.findall(
        r"\b(cut|strike|thrust) (?:to |at |against )?(?:the |their |his |your )?(?:left |right )?(head|hand|arm|chest|face)\b",
        s,
    ):
        out.add(("action", act, target))
    return out


def evaluate(rows, system):
    per = []
    metric = CHRF()
    for r in rows:
        p = system[r["id"]]["prediction"]
        a, b = slots(r["en"]), slots(p)
        per.append(
            dict(
                id=r["id"],
                reference=sorted(a),
                output=sorted(b),
                matched=sorted(a & b),
                chrf=metric.sentence_score(p, [r["en"]]).score,
            )
        )
    scores = {}
    for cat in ["all", "side", "edge", "action", "negation", "count"]:

        def select(k):
            return sum(sum(cat == "all" or x[0] == cat for x in r[k]) for r in per)

        a, b, c = map(select, ["reference", "output", "matched"])
        scores[cat] = dict(
            gold_proxy=a,
            found=b,
            matched=c,
            f1=round(2 * c / (a + b), 4) if a + b else None,
        )
    pairs = [
        (r["chrf"], 2 * len(r["matched"]) / (len(r["reference"]) + len(r["output"])))
        for r in per
        if r["reference"]
    ]
    rho = spearmanr(*zip(*pairs)).statistic
    scores.update(
        eligible=len(pairs), rho=round(float(rho), 4) if np.isfinite(rho) else None
    )
    return scores, per


def main():
    run = Run()
    refs = {r["id"]: r for r in run.dev}
    result = {}
    for model in ["F1", "F3"]:
        for stage in ["base", "tuned"]:
            name = model + "_" + stage
            csv = run.check("colab02/" + model + "/" + stage + ".csv")
            result[name], per = evaluate(run.dev, read(csv, refs))
            run.save(name, per)
    pairs = json.loads(run.check("P3-local-02/minimal_pairs.json").read_text())
    for p in pairs:
        assert refs[p["id"]]["de"] == p["original"]
        p["category"] = "direction"
    for r in run.dev:
        for cat, mapping in EDIT.items():
            m = re.search(r"\b(" + "|".join(mapping) + r")\b", r["de"], re.I)
            if m:
                pairs.append(
                    dict(
                        id=r["id"],
                        category=cat,
                        original=r["de"],
                        offset=m.start(),
                        modified=r["de"][: m.start()]
                        + mapping[m[0].lower()]
                        + r["de"][m.end() :],
                    )
                )
    result["edits"] = {}
    for char in [False, True]:
        method = "char" if char else "word"
        v = tf(char)
        index = v.fit_transform([r["de"] for r in run.train])
        a = v.transform([p["original"] for p in pairs])
        b = v.transform([p["modified"] for p in pairs])
        A = (a @ index.T).toarray()
        B = (b @ index.T).toarray()
        for i, p in enumerate(pairs):
            p[method] = dict(
                sim=float(a[i].multiply(b[i]).sum()),
                same=bool(A[i].argmax() == B[i].argmax()),
                evidence=[run.train[j]["id"] for j in [A[i].argmax(), B[i].argmax()]],
            )
        for cat in ["direction", *EDIT]:
            sub = [p for p in pairs if p["category"] == cat]
            rec = result["edits"].setdefault(
                cat, dict(n=len(sub), ids=len({p["id"] for p in sub}))
            )
            rec[method] = dict(
                sim=mean(p[method]["sim"] for p in sub),
                unchanged=mean(p[method]["same"] for p in sub),
            )
    run.save("counterfactuals", pairs)
    run.finish(result)


if __name__ == "__main__":
    main()
