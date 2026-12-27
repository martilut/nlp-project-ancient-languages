"""CPU-06 to CPU-12 exploratory studies. Frozen P3 families, CPU-03 slots and CPU-05 cues."""

import hashlib
import json
import re
import sys
import time
import unicodedata

from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

from collections import Counter, defaultdict
from difflib import SequenceMatcher
from functools import lru_cache
import csv
import math
import resource
from sacrebleu.metrics import CHRF, BLEU, TER
from sklearn.metrics import roc_auc_score

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
from evaluation.translation_metrics import read  # noqa: E402

HASH = {
    p: h
    for h, p in (s.split() for s in (HERE / "inputs.sha256").read_text().splitlines())
}
# Frozen family definitions from P3-local-01 at 9101f14
PAT = dict(
    sterck="st[aeä]r[cg]?k.*",
    schwach="schw[aeä]ch.*",
    ochs="ochs.*",
    winden="wind.*",
    binden="bind.*",
    versetzen="ver[sz]etz.*",
    abnehmen="abne[h]?m.*",
    zucken="zuck.*",
    stueck="st[uü]ck.*",
    bloss="bl[oö]ss.*",
    hau="ha[uw]+[e]?[nst]*",
    oberhau="oberha[uw].*",
    unterhau="un[dt]erha[uw].*",
    ort="ort(e|en|s)?",
    klinge="kling.*",
    schneide="schneid.*",
    hut="h[uü]t.*",
    schwert="schwer[dt]+.*",
    zufechten="zuf[eä]cht.*",
    stoss="st[oö]ss.*",
    schlag="schl[aä]g.*",
    vor="[vf]or",
    nach="nach",
    indes="inde[sz]+",
    fechten="fecht.*",
    zwerch="(uber|über)?zwerch.*",
    dolch="dolch.*",
    stange="stang.*",
    pflug="pflu[gk].*",
    alber="alber.*",
    schnitt="schnitt.*",
)
PAT = {k: re.compile(v) for k, v in PAT.items()}


def words(s):
    return re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", s).casefold())


def family(w):
    return next((k for k, p in PAT.items() if p.fullmatch(w)), None)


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
BODY = "hand|arm|foot|leg|ear|shoulder|side|knee|eye|elbow|thigh|cheek|hip"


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


family = lru_cache(maxsize=100000)(family)
cue = {k: set(v.split()) for k, v in CUES.items()}
lex = set.union(*cue.values())


def avg(values):
    seq = list(values)
    return round(float(np.mean(seq)), 6) if seq else None


def save(path, data):
    with path.open("x") as f:
        json.dump(data, f, ensure_ascii=False, indent=2, allow_nan=False)
        f.write("\n")


def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()


def subset(rows, n):
    return sorted(
        rows, key=lambda r: hashlib.sha256(f"42:{r['id']}".encode()).hexdigest()
    )[:n]


def families(r):
    return Counter(family(w) for w in words(r["de"]) if family(w))


def score06(train, dev, systems, out):
    budgets = {}
    for info in json.loads(
        (HERE.parent / "runs/S4-Op26/subsets.json").read_text()
    ).values():
        n = info["n"]
        rows = subset(train, n)
        if (
            hashlib.sha256(json.dumps([r["id"] for r in rows]).encode()).hexdigest()
            != info["sha256"]
        ):
            raise ValueError("S4 subset")
        budgets[n] = sum((families(r) for r in rows), Counter())
    events = []
    for r in dev:
        i = r["id"]
        for k in sorted(families(r)):

            def hit(s):
                return bool(cue[k].intersection(words(s)))

            events.append(
                dict(
                    id=i,
                    k=k,
                    gold=hit(r["en"]),
                    **{a: hit(b[i]) for a, b in systems.items()},
                )
            )

    def stats(rows):
        result = {"n": len(rows), "positive": sum(r["gold"] for r in rows)}
        for name in ["F1", "F3"]:
            a, b = name + "_base", name + "_tuned"
            pos = [r for r in rows if r["gold"]]
            result[name] = dict(
                before=sum(r[a] for r in pos),
                after=sum(r[b] for r in pos),
                gained=sum(not r[a] and r[b] for r in pos),
                lost=sum(r[a] and not r[b] for r in pos),
                unmatched=sum(r[b] and not r["gold"] for r in rows),
            )
        return result

    save(out / "cue_events.json", events)
    return dict(
        all=stats(events),
        families={
            k: dict(
                exposure={n: c[k] for n, c in budgets.items()},
                **stats([r for r in events if r["k"] == k]),
            )
            for k in sorted({r["k"] for r in events})
        },
        by_exposure={
            str(lo): stats([r for r in events if lo <= budgets[484][r["k"]] < hi])
            for lo, hi in [(0, 50), (50, 150), (150, 100000)]
        },
    )


PRON = {"he": "they", "him": "them", "his": "their"}


def transform(s, mode):
    if "pronoun" in mode:
        s = re.sub(
            r"\b(he|him|his)\b",
            lambda m: PRON[m[0].lower()].capitalize()
            if m[0][0].isupper()
            else PRON[m[0].lower()],
            s,
            flags=re.I,
        )
    if "remove" in mode:
        s = re.sub(r"[^\W\d_]+", lambda m: "" if m[0].casefold() in lex else m[0], s)
    return s


def score07(dev, systems):
    result = {}
    for mode in ["raw", "pronoun", "remove", "pronoun_remove"]:
        refs = [transform(r["en"], mode) for r in dev]
        result[mode] = {
            name: round(
                CHRF()
                .corpus_score([transform(pred[r["id"]], mode) for r in dev], [refs])
                .score,
                5,
            )
            for name, pred in systems.items()
        }
    return result


def score08(train, out):
    groups = defaultdict(list)
    for r in train:
        w = words(r["de"])
        cnt = families(r)
        en = set(words(r["en"]))
        for i, t in enumerate(w):
            k = family(t)
            if k and cnt[k] == 1 and len(en & cue[k]) == 1:
                groups[k, t].append(
                    (r["id"], i, next(iter(en & cue[k])), w[max(i - 4, 0) : i + 5])
                )
    pairs = []
    for (k, t), g in groups.items():
        labels = Counter(a[2] for a in g)
        if sum(n >= 2 for n in labels.values()) < 2:
            continue

        def contexts(row):
            a = row[3]
            j = a.index(t)
            return set([(i - j, v) for i, v in enumerate(a) if i != j])

        def support(a):
            return sum(
                bool(contexts(a) & contexts(b)) and b[2] == a[2] and a != b for b in g
            )

        ranked = sorted([(support(a), a) for a in g if labels[a[2]] >= 2], reverse=True)
        a = ranked[0]
        b = next(x for x in ranked if x[1][2] != a[1][2])
        pairs.append(
            dict(family=k, form=t, n=len(g), a=a, b=b, minimum_support=min(a[0], b[0]))
        )
    pairs.sort(key=lambda p: -p["minimum_support"])
    save(out / "contrasts.json", pairs)
    return dict(
        forms=len(pairs),
        pairs_with_repeated_context=sum(r["minimum_support"] > 0 for r in pairs),
        families=Counter(r["family"] for r in pairs),
    )


def protect(src, dst):
    # Align word spans and retain target punctuation outside a changed block.
    def tokens(s):
        return list(re.finditer(r"[^\W\d_]+", s))

    a, b = tokens(src), tokens(dst)

    def key(m):
        return unicodedata.normalize("NFC", m[0]).casefold()

    changes = []
    count = Counter()
    for op, i, j, u, v in SequenceMatcher(
        None, list(map(key, a)), list(map(key, b)), autojunk=False
    ).get_opcodes():
        if op == "equal":
            continue
        for m in a[i:j]:
            if family(key(m)):
                count["changed"] += 1
        if not any(family(key(m)) for m in a[i:j]):
            continue
        if j - i == v - u:
            for x, y in zip(a[i:j], b[u:v]):
                if family(key(x)):
                    changes.append((y.start(), y.end(), x[0]))
                    count["restored"] += 1
        else:
            count["unresolved"] += sum(bool(family(key(x))) for x in a[i:j])
    for i, j, text in reversed(changes):
        dst = dst[:i] + text + dst[j:]
    return dst, count


def score09(dev, load, out):
    result = {}
    for source in ["N1", "N2"]:
        rows = load(source + "-local-01/meyer-normalized.jsonl")
        if [r["id"] for r in dev] != [r["id"] for r in rows]:
            raise ValueError("IDs")
        counts = Counter()
        candidates = []
        for r, q in zip(dev, rows):
            new, c = protect(r["de"], q["de"])
            counts.update(c)
            counts["passages_changed"] += int(new != q["de"])
            candidates.append(dict(id=r["id"], de=new))
        save(out / (source + "_protected.json"), candidates)
        result[source] = counts
    return result


RULES = {
    "direction": r"recht(?:e|en|er|em|es)?|lin[c]?k(?:e|en|er|em|es)?",
    "height": "oben|unden|unten",
    "number": "zwey|drey|zwei|drei",
    "action": "hauw|stich",
    "edge": "lang(?:e|en|er)?|kurtz(?:e|en|er)?",
    "negation": "nicht",
    "time": "zuvor|hernach",
}


def features(s):
    return Counter(
        (k, t) for t in words(s) for k, p in RULES.items() if re.fullmatch(p, t)
    )


def score10(train, dev, edits, out):
    refs = {r["id"]: r["de"] for r in dev}
    rec = []
    for p in edits:
        s = p["original"]
        if refs[p["id"]] != s:
            raise ValueError("Counterfactual source mismatch")
        # Case/long-s control, and a one-word change elsewhere in the passage.
        for mode, t in [
            ("edit", p["modified"]),
            ("case", s.upper()),
            ("spelling", re.sub(r"\bund\b", "unnd", s, count=1, flags=re.I)),
        ]:
            if t == s:
                continue
            rec.append(
                dict(
                    id=p["id"],
                    kind=p["category"],
                    mode=mode,
                    a=s,
                    b=t,
                    flag=features(s) != features(t),
                )
            )
    for mode in ["word", "char"]:
        v = TfidfVectorizer(
            **(
                dict(ngram_range=(1, 2))
                if mode == "word"
                else dict(analyzer="char_wb", ngram_range=(3, 5))
            )
        )
        v.fit([r["de"] for r in train])
        a = v.transform([r["a"] for r in rec])
        b = v.transform([r["b"] for r in rec])
        for r, d in zip(rec, 1 - a.multiply(b).sum(axis=1).A1):
            r[mode] = float(d)
    save(out / "german_edits.json", rec)
    result = {}
    for mode in ["edit", "case", "spelling"]:
        rows = [r for r in rec if r["mode"] == mode]
        result[mode] = dict(
            n=len(rows),
            passages=len(set(r["id"] for r in rows)),
            **{k: avg(r[k] for r in rows) for k in ["word", "char", "flag"]},
        )
    paired = [
        r
        for r in rec
        if r["mode"] != "case"
        and any(a["id"] == r["id"] and a["mode"] == "spelling" for a in rec)
    ]
    result["spelling_auc"] = {
        k: round(
            float(
                roc_auc_score(
                    [r["mode"] == "edit" for r in paired], [r[k] for r in paired]
                )
            ),
            5,
        )
        for k in ["word", "char", "flag"]
    }
    return result


def score11(train, load, out):
    meta = {
        (r["id"], r["group"]): r["date"]
        for r in csv.DictReader((HERE.parents[1] / "data/ref-sources.csv").open())
    }
    contexts = defaultdict(Counter)
    docs = defaultdict(set)
    counts = Counter()
    for source, rows in [
        ("meyer", train),
        ("augsburg", load("ringeck-review.jsonl")),
        ("krakow", load("danzig-review.jsonl")),
        ("ref", load("ref-core-train.jsonl")),
    ]:
        for r in rows:
            groups = [source]
            if source == "ref":
                year = meta.get((r["id"], r["layer"]), "")
                if re.fullmatch(r"\d{4}", year):
                    groups.append("before1500" if int(year) < 1500 else "from1500")
            w = words(r["de"])
            for g in groups:
                counts[g] += 1
            for i, t in enumerate(w):
                k = family(t)
                if k:
                    for g in groups:
                        docs[g, k].add(r["id"])
                        contexts[g, k].update(
                            x for x in w[max(0, i - 4) : i + 5] if family(x) != k
                        )
    result = {}
    for a, b in [
        ("meyer", "augsburg"),
        ("meyer", "krakow"),
        ("meyer", "ref"),
        ("before1500", "from1500"),
    ]:
        scores = {}
        for k in PAT:
            if min(len(docs[a, k]), len(docs[b, k])) < 3:
                continue
            x, y = contexts[a, k], contexts[b, k]
            denom = math.sqrt(
                sum(t * t for t in x.values()) * sum(t * t for t in y.values())
            )
            if denom:
                scores[k] = dict(
                    cosine=round(
                        sum(x[t] * y[t] for t in x.keys() & y.keys()) / denom, 4
                    ),
                    support=[len(docs[a, k]), len(docs[b, k])],
                )
        result[a + "_" + b] = dict(
            n=len(scores),
            mean=avg(r["cosine"] for r in scores.values()),
            families=scores,
        )
    save(
        out / "neighbors.json",
        {g + "_" + k: c.most_common(20) for (g, k), c in contexts.items()},
    )
    return dict(records=counts, comparisons=result)


def signature(s):
    signal = set(
        "right left above below long short head hand arm cut thrust twice thrice two three not before after".split()
    )
    c = Counter(("word", t) for t in words(s) if t in signal)
    for slot in slots(s):
        c[slot] += 2
    return c


def fidelity(a, b):
    x, y = signature(a), signature(b)
    n = x.total() + y.total()
    return 2 * (x & y).total() / n if n else None


def score12(dev, systems, edits, out):
    metrics = {"chrF": CHRF(), "BLEU": BLEU(effective_order=True), "TER": TER()}
    refs = {r["id"]: r["en"] for r in dev}
    outcomes = []
    for r in edits:
        s = refs[r["id"]]

        def compare(p):
            ans = {
                k: (-1 if k == "TER" else 1) * m.sentence_score(p, [s]).score
                for k, m in metrics.items()
            }
            ans["fidelity"] = fidelity(s, p)
            return ans

        a, b = compare(r["technical"]), compare(r["style"])
        outcomes.append(
            dict(
                id=r["id"],
                kind=r["category"],
                delta={
                    k: round(b[k] - a[k], 8)
                    if b[k] is not None and a[k] is not None
                    else None
                    for k in b
                },
            )
        )
    save(out / "english_edits.json", outcomes)

    def tally(rows):
        return {
            k: Counter(
                "missing"
                if d is None
                else "style"
                if d > 0
                else "technical"
                if d < 0
                else "tie"
                for d in [r["delta"][k] for r in rows]
            )
            for k in ["chrF", "BLEU", "TER", "fidelity"]
        }

    preds = {
        name: {i: fidelity(s, p[i]) for i, s in refs.items()}
        for name, p in systems.items()
    }
    save(out / "agreement.json", preds)
    common = [i for i in refs if all(p[i] is not None for p in preds.values())]
    return dict(
        all=tally(outcomes),
        categories={
            k: tally([r for r in outcomes if r["kind"] == k])
            for k in sorted({r["kind"] for r in outcomes})
        },
        paired_n=len(common),
        predictions={name: avg(p[i] for i in common) for name, p in preds.items()},
    )


def main():
    root = Path(sys.argv[1])
    out = root / sys.argv[2]
    if out.parent != root:
        raise ValueError("private output only")
    out.mkdir(mode=0o700)

    def check(name):
        p = root / name
        if sha(p) != HASH[name]:
            raise ValueError(name)
        return p

    def load(name):
        return list(map(json.loads, check(name).read_text().splitlines()))

    train, dev = load("meyer-train.jsonl"), load("meyer-dev.jsonl")
    refs = {r["id"]: r for r in dev}
    systems = {}
    for m in ["F1", "F3"]:
        for stage in ["base", "tuned"]:
            rows = read(check(f"colab02/{m}/{stage}.csv"), refs)
            systems[m + "_" + stage] = {i: r["prediction"] for i, r in rows.items()}
    jobs = [
        lambda: score06(train, dev, systems, out),
        lambda: score07(dev, systems),
        lambda: score08(train, out),
        lambda: score09(dev, load, out),
        lambda: score10(
            train,
            dev,
            json.loads(check("CPU-03-replay/counterfactuals.json").read_text()),
            out,
        ),
        lambda: score11(train, load, out),
        lambda: score12(
            dev,
            systems,
            json.loads(check("P3-local-02/mutations.json").read_text()),
            out,
        ),
    ]
    times = {}
    for n, job in enumerate(jobs, 6):
        start = time.process_time()
        result = job()
        save(out / f"CPU-{n:02}.json", result)
        times[n] = round(time.process_time() - start, 3)
        print(n, times[n], flush=True)
    save(
        out / "manifest.json",
        dict(
            cpu_seconds=times,
            peak_kib=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss,
            outputs={p.name: sha(p) for p in out.iterdir()},
        ),
    )


if __name__ == "__main__":
    main()
