"""Audit frozen Meyer IDs and German reuse. Keep all source text in private/."""

import re
import unicodedata
from collections import Counter, defaultdict

from corpus import extract, save
from evidence import lund, near, notes
from extra import extra

RANK = {"train": 0, "dev": 1, "test": 2, "nested": 3, "outside": 4}


def words(s, fold=False):
    s = unicodedata.normalize("NFC", s).casefold()
    if fold:
        # Exploratory historical spelling sensitivity, never amend the source.
        s = "".join(c for c in unicodedata.normalize("NFD", s) if not unicodedata.combining(c))
        s = s.translate(str.maketrans("vj", "ui"))
    return re.findall(r"[^\W_]+", s)


def runs(tokens, k=6):
    """Longest common contiguous token span per pair with length >= k."""
    prev = defaultdict(list)
    best = {}
    for i, t in tokens.items():
        for p in range(len(t) - k + 1):
            gram = tuple(t[p : p + k])
            for j, q in prev[gram]:
                if i == j or (p and q and tokens[j][q - 1] == t[p - 1]):
                    continue
                n = k
                while p + n < len(t) and q + n < len(tokens[j]) and tokens[j][q + n] == t[p + n]:
                    n += 1
                if n > best.get((j, i), (0,))[0]:
                    best[j, i] = n, q, p
            prev[gram].append((i, p))
    return best


def overlaps(core, more):
    data = {
        r["id"]: r
        for r in sorted(core + more, key=lambda x: (RANK[x.get("split") or x["category"]], x["id"]))
    }
    tokens = {i: words(r["de"]) for i, r in data.items()}
    loose = {i: words(r["de"], True) for i, r in data.items()}
    exact, folded = runs(tokens), runs(loose)
    pairs = []
    for a, b in sorted(exact.keys() | folded.keys()):
        x, y = data[a], data[b]
        sa, sb = x.get("split", x.get("category")), y.get("split", y.get("category"))
        n, p, q = exact.get((a, b), (0, None, None))
        m, u, v = folded.get((a, b), (0, None, None))
        pairs.append((a, b, sa, sb, n, p, q, m, u, v))
    columns = "a b group_a group_b strict_words start_a start_b folded_words folded_a folded_b"
    save("runs.csv", columns, pairs)
    save(
        "overlap.csv",
        columns,
        (r for r in pairs if r[2] == "train" and r[3] in ("dev", "test") and max(r[4], r[7]) >= 8),
    )
    summary = []
    for ga, gb in [
        ("train", "dev"),
        ("train", "test"),
        ("dev", "test"),
        ("train", "train"),
        ("dev", "dev"),
        ("test", "test"),
        ("train", "nested"),
        ("dev", "nested"),
        ("test", "nested"),
        ("train", "outside"),
        ("dev", "outside"),
        ("test", "outside"),
    ]:
        for idx, mode in [(4, "strict"), (7, "folded")]:
            for n in (6, 8, 10, 12, 16, 20):
                hit = [r for r in pairs if r[2:4] == (ga, gb) and r[idx] >= n]
                summary.append(
                    (
                        ga,
                        gb,
                        mode,
                        n,
                        len(hit),
                        len({r[0] for r in hit}),
                        len({r[1] for r in hit}),
                        max((r[idx] for r in hit), default=0),
                    )
                )
    save(
        "sensitivity.csv", "group_a group_b mode min_words pairs unique_a unique_b longest", summary
    )


# Transparent screen only. Capitalized technical terms are translatable in various ways.
ANCHORS = {
    "left": (r"\blin[ck]", r"\bleft\b"),
    "right": (r"\brecht(?:en|e|er|em|s)\b", r"\bright\b"),
    "foot": (r"\bf[uü]s", r"\b(?:foot|feet)\b"),
    "head": (r"\bkop[f]", r"\bheads?\b"),
    "hand": (r"\bh[aeä]nd", r"\bhands?\b"),
    "face": (r"\bgesicht", r"\bfaces?\b"),
    "arm": (r"\barm(?:en|e|s)?\b", r"\barms?\b"),
    "ear": (r"\bohr", r"\bears?\b"),
}


def alignment(core):
    out = []
    prev = {}
    for r in core:
        c = r["chapter"]
        label = int(r["en_labels"][0])
        last = prev.get(c)
        prev[c] = label
        gap = label - last - 1 if last is not None else ""
        if r["split"] == "test":
            out.append((r["id"], r["split"], c, label, gap, "", "", "", "", "source_only"))
            continue
        a, b = r["de"], r["en"]
        ratio = len(b.split()) / len(a.split())
        mismatches = {}
        for tag, (de, en) in ANCHORS.items():
            n, m = len(re.findall(de, a.casefold())), len(re.findall(en, b.casefold()))
            if bool(n) != bool(m):
                mismatches[tag] = "de" if n else "en"
        flags = []
        if ratio < 0.8 or ratio > 1.5:
            flags.append("length")
        if len(mismatches) >= 2:
            flags.append("anchors")
        if gap:
            flags.append("label_gap")
        sides = [" ".join(k for k, v in mismatches.items() if v == side) for side in ("de", "en")]
        out.append(
            (
                r["id"],
                r["split"],
                c,
                label,
                gap,
                round(ratio, 4),
                *sides,
                len(re.findall(r"\[[^\]]+\]", b)),
                " ".join(flags),
            )
        )
    save(
        "alignment.csv",
        "id split chapter english_label label_gap en_per_de de_only en_only brackets flags",
        out,
    )
    print("Pair flags", Counter(row[-1] for row in out))


if __name__ == "__main__":
    if not __debug__:
        raise RuntimeError("Run with verification enabled")
    inventory = extract()
    add = extra({r["id"]: r for r in inventory})
    core = [r for r in inventory if r["split"] != "excluded"]
    alignment(core)
    rows = {r["id"]: r for r in core}
    notes(rows)
    lund(rows)
    groups = {i: r["split"] for i, r in rows.items()}
    fuzzy = near({i: words(r["de"], True) for i, r in rows.items()}, groups)
    save(
        "near.csv",
        "a b group_a group_b substitutions start_a start_b",
        ((a, b, groups[a], groups[b], *hit) for (a, b), hit in sorted(fuzzy.items())),
    )
    print("Near repeats", len(fuzzy))
    overlaps(core, [r for r in add if r["category"] != "short"])
