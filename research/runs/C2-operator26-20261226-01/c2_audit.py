"""Reconcile HistNorm train/dev counts and replay the majority baseline offline."""

from collections import Counter, defaultdict
from hashlib import sha256
import json
from pathlib import Path
import re
import string
import subprocess
import sys
import tempfile
import unicodedata as ud

# Tables 3.1–3.3, Bollmann (2018). Train and dev sizes also in NAACL 2019.
PUBLISHED = {"ridges": (41857, 9712, 9698, 7210), "anselm": (233947, 45996, 24915, 6517)}
PINS = Path(__file__).with_name("sources.json")


def verify(data, expected):
    if sha256(data).hexdigest() != expected:
        raise ValueError("input hash mismatch")
    return data


def distance(a, b):
    if a == b:
        return 0
    prev = list(range(len(b) + 1))
    for i, x in enumerate(a, 1):
        row = [i]
        for j, y in enumerate(b, 1):
            row.append(min(row[-1] + 1, prev[j] + 1, prev[j - 1] + (x != y)))
        prev = row
    return prev[-1]


def score(ref, preds):
    if len(ref) != len(preds) or not ref:
        raise ValueError("empty or unequal streams")
    correct = 0
    total = 0.0
    for (_, gold), pred in zip(ref, preds, strict=True):
        if not gold:
            raise ValueError("empty reference")
        correct += pred == gold
        total += distance(pred, gold) / len(gold)
    return dict(correct=correct, accuracy=round(100 * correct / len(ref), 6),
                mean_word_cer=round(100 * total / len(ref), 6))


def dev_bounds(counts, dev):
    # Endpoints are diagnostics using dev gold and are never used as predictions.
    gold = defaultdict(Counter)
    for x, y in dev:
        gold[x][y] += 1
    low = high = modal = tied_types = tied_tokens = 0
    for x, obs in gold.items():
        modal += max(obs.values())
        dist = counts.get(x, Counter({x: 1}))
        freq = max(dist.values())
        scores = [obs[y] for y, n in dist.items() if n == freq]
        low += min(scores)
        high += max(scores)
        if len(scores) > 1:
            tied_types += 1
            tied_tokens += sum(obs.values())
    return dict(tied_types=tied_types, tied_tokens=tied_tokens, minimum_correct=low,
                maximum_correct=high, dev_modal_correct=modal,
                dev_modal_oracle=round(100 * modal / len(dev), 6))


def baseline(train, dev, official=None):
    counts = defaultdict(Counter)
    for x, y in train:
        counts[x][y] += 1
    memo = {x: c.most_common(1)[0][0] for x, c in counts.items()}
    copy = [x for x, y in dev]
    pred = [memo.get(x, x) for x in copy]
    if official is not None and pred != official:
        raise ValueError("memorizer mismatch")
    modal = sum(max(c.values()) for c in counts.values())
    return dict(train=len(train), dev=len(dev), identity=score(dev, copy),
                bounds=dev_bounds(counts, dev),
                majority=score(dev, pred), source_types=len(counts),
                target_types=len(set(y for _, y in train)),
                train_identity=round(100 * sum(x == y for x, y in train) / len(train), 6),
                train_modal_correct=modal, train_modal=round(100 * modal / len(train), 6))


def convert(fields):
    t = [ud.normalize("NFC", s).lower() for s in fields]
    if len(set(t)) == 1 and re.search("[0-9]", t[0]):
        t = [re.sub(r"\d", "0", s) for s in t]
    return tuple(s.replace(" ", "÷") for s in t)


def read_pairs(text):
    pairs = [tuple(line.split("\t")) for line in text.splitlines()]
    if any(len(p) != 2 or not all(p) for p in pairs):
        raise ValueError("expected exactly two nonempty fields")
    return pairs


def punct_table(text):
    result = set()
    for line in text.splitlines():
        code, name, category, *_ = line.split(";")
        if category.startswith("P"):
            if name.endswith((", First>", ", Last>")):
                raise ValueError("unexpected punctuation range")
            result.add(chr(int(code, 16)))
    return result


def filtered(text, tables):
    rows = text.splitlines()
    raw, kept, bad = [], [], []
    drops = Counter()
    sensitivity = {k: {"retained": 0, "change_keep": 0, "change_drop": 0} for k in tables}
    for line_no, row in enumerate(rows, 1):
        if not row.rstrip():
            drops["boundary"] += 1
            continue
        t = tuple(row.rstrip().split("\t"))
        if len(t) < 2:
            bad.append(line_no)
            continue
        if len(t) != 2 or not all(t) or row.count("\t") != 1:
            raise ValueError("unsupported raw shape at line %d" % line_no)
        raw.append(tuple(row.split("\t")))
        x, y = [all(ud.category(c).startswith("P") for c in token) for token in t]
        for k, table in tables.items():
            remove = any(all(c in table for c in token) for token in t)
            sensitivity[k]["retained"] += not remove
            sensitivity[k]["change_keep"] += bool((x or y) and not remove)
            sensitivity[k]["change_drop"] += bool(remove and not (x or y))
        if x or y:
            drops["both" if x and y else "source" if x else "target"] += 1
        else:
            kept.append(t)
    return (raw, kept, dict(physical=len(rows), short_lines=bad, dropped=drops,
                            trailing_trimmed=sum(p[1] != p[1].rstrip() for p in raw),
                            rule_sensitivity=sensitivity))


def call(path, *args):
    return subprocess.check_output([sys.executable, "-I", "-B", str(path), *args],
                                   encoding="utf-8")


def candidate(root):
    # Execute only pin-verified copies of the two reviewed upstream scripts.
    sources = json.loads(PINS.read_text())
    inputs = {k: verify((root / k).read_bytes(), spec["sha256"]) for k, spec in sources.items()}
    tables = {"ascii": set(string.punctuation)}
    for ver in (10, 11):
        tables[str(ver)] = punct_table(inputs[f"histnorm/UnicodeData-{ver}.txt"].decode())
    results = {}
    with tempfile.TemporaryDirectory() as work:
        d = Path(work)
        prep, memo = d / "preprocess.py", d / "memorizer.py"
        for path in (prep, memo):
            path.write_bytes(inputs["histnorm/" + path.name])
        for corpus, pub in PUBLISHED.items():
            raw, kept, final, info = {}, {}, {}, {}
            for index, split in enumerate(("train", "dev")):
                name = corpus + "." + split
                (d / "source").write_bytes(inputs[name])
                raw[split], kept[split], meta = filtered(inputs[name].decode(), tables)
                out = call(prep, "--all", d / "source")
                final[split] = read_pairs(out)
                if final[split] != list(map(convert, kept[split])):
                    raise ValueError("preprocessing differed")
                (d / split).write_text(out, encoding="utf-8")
                meta["processed_sha256"] = sha256(out.encode()).hexdigest()
                meta["published"] = pub[index]
                meta["delta"] = len(final[split]) - pub[index]
                info[split] = meta
            call(memo, "train", d / "memo", d / "train")
            official = call(memo, "apply", d / "memo", d / "dev").splitlines()
            for k, rows in (("raw", raw), ("filtered_only", kept), ("official", final)):
                info[k] = baseline(rows["train"], rows["dev"], official if k == "official" else None)
            info["published_train_types"] = {"source": pub[2], "target": pub[3]}
            current = info["official"]
            # A deletion reduces the sum of per-source maxima by at most one.
            if corpus == "ridges":
                info["deletion_only_modal_lower_bound"] = current["train_modal_correct"] - info["train"]["delta"]
                # Conservative upper endpoint for 95.55 percent rounded to two decimals.
                info["published_modal_upper_bound"] = (pub[0] * 95555) // 100000
            results[corpus] = info
        (d / "fixture").write_text("one\na\tb\tc\n\ty\n.\ta\tb\n")
        if call(prep, "--all", d / "fixture") != "a\tb\tc\n\ty\n":
            raise ValueError("unexpected upstream fixture result")
    return results


if __name__ == "__main__":
    print(json.dumps(candidate(Path(sys.argv[1])), indent=2, sort_keys=True))
