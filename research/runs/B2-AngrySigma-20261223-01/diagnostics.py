"""Recount the source check offline. Private verification uses the archived inputs."""

import csv
import hashlib
import json
import re
import sys
import unicodedata
import zipfile
from collections import Counter
from difflib import SequenceMatcher
from pathlib import Path

from handoff import request
from setup_data import DEV, P, SHA

FOLDER = P / "source-check"
BASE = "Meyer-GLM-source-check-48"
REF = "GLM 5.3 Flash"


def read(path, delimiter=","):
    with open(path, encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream, delimiter=delimiter))


def words(text):
    return re.findall(r"[^\W_]+", unicodedata.normalize("NFC", text).casefold())


def longest(a, b):
    return (
        SequenceMatcher(None, words(a), words(b), autojunk=False)
        .find_longest_match()
        .size
    )


def totals(rows):
    for group in ("side", "target", "detail", "all"):
        sub = [r for r in rows if group == "all" or r["category"] == group]
        print(
            group,
            len(sub),
            {
                k: sum(int(r[k]) for r in sub)
                for k in ("paired", "reverted", "stable_detail", "unchanged_text")
            },
        )


def by_id(rows, key="id"):
    result = {int(r[key]): r for r in rows}
    assert len(result) == len(rows)
    return result


def archive(suffix, member):
    with zipfile.ZipFile(FOLDER / (BASE + suffix + ".zip")) as z:
        assert z.namelist().count(member) == 1 and z.testzip() is None
        return by_id(list(map(json.loads, z.read(member).splitlines())))


def verify(dev, prior):
    jobs = archive("", "requests.jsonl")
    answers = archive("-results", "translations.jsonl")
    key = by_id(json.loads((FOLDER / "key.json").read_text()), "job")
    blind = by_id(
        list(map(json.loads, (FOLDER / "blind.jsonl").read_text().splitlines())), "job"
    )
    observations = by_id(read(FOLDER / "observations.tsv", "\t"), "item")
    before = by_id(read(FOLDER / "prior.tsv", "\t"))
    checks = by_id(read("source-checks.csv"))
    assert (
        len(jobs) == len(observations) == 48
        and jobs.keys() == answers.keys() == key.keys() == blind.keys()
    )
    assert {r["item"] for r in blind.values()} == observations.keys()
    assert len(checks) == 24 and checks.keys() == before.keys()
    assert list(jobs) == list(key)
    assert len({k["source_sha256"] for k in key.values()}) == 48
    assert sum(k["arm"] == "edit" for k in list(key.values())[:24]) == 12
    pairs = {i: {} for i in checks}
    for pos, (job, k) in enumerate(key.items()):
        i = k["source_id"]
        arm = k["arm"]
        assert k["category"] == checks[i]["category"] and arm not in pairs[i]
        s = jobs[job]["body"]["messages"][1]["content"]
        assert jobs[job] == request(job, s)
        assert hashlib.sha256(s.encode()).hexdigest() == k["source_sha256"]
        result = answers[job]
        t = result["translation"]
        assert t.strip() and result["finish_reason"] == "stop"
        assert t == blind[job]["translation"] and k["slot"] == blind[job]["slot"]
        obs = observations[blind[job]["item"]]
        assert t.count(obs["evidence"]) == 1 and obs["observation"] in obs["evidence"]
        pairs[i][arm] = (pos, s, t, obs["observation"], k["expected"].split(" or "))
    for i, arms in pairs.items():
        a, s, t, x, original = arms["original"]
        b, u, v, y, changed = arms["edit"]
        assert min(a, b) < 24 <= max(a, b)
        assert abs(b - a) > 8 and s == dev[i]["de"]
        assert (
            len(s.split()) == len(u.split())
            and sum(j != k for j, k in zip(s.split(), u.split())) == 1
        )
        assert prior[i].count(before[i]["evidence"]) == 1
        assert before[i]["reading"].casefold() in before[i]["evidence"].casefold()
        flags = dict(
            original=x in original,
            edited=y in changed,
            paired=x in original and y in changed,
            reverted=x in original and y in original,
            stable_detail=x == before[i]["reading"],
            unchanged_text=t == prior[i],
        )
        assert all(int(checks[i][k]) == int(vv) for k, vv in flags.items())
        if i == 1455:
            ref = dev[i]["en"]
            # The original reference is used only to trace an unchanged phrase.
            m = SequenceMatcher(
                None, words(prior[i]), words(ref), autojunk=False
            ).find_longest_match()
            phrase = words(ref)[m.b : m.b + m.size]

            def contains(text):
                tok = words(text)
                return any(
                    tok[j : j + len(phrase)] == phrase
                    for j in range(len(tok) - len(phrase) + 1)
                )

            print(
                "1455 original B2 match length / present in fresh control / edit",
                m.size,
                contains(t),
                contains(v),
            )
    print("Verified 48 linked answers and 24 comparisons with B2")


def audit():
    from sacrebleu.metrics import CHRF

    assert hashlib.sha256(DEV.read_bytes()).hexdigest() == SHA
    dev = by_id(list(map(json.loads, DEV.read_text().splitlines())))
    models = {"OPUS-MT": "opus-mt-de-en", "WMT19": "wmt19-de-en", REF: "glm"}
    texts = {}
    matches = {}
    for model, suffix in models.items():
        items = by_id(read(P / f"predictions-{suffix}.csv"))
        assert items.keys() == dev.keys()
        texts[model] = {i: r["prediction"] for i, r in items.items()}
        lens = {i: longest(t, dev[i]["en"]) for i, t in texts[model].items()}
        matches[model] = lens
        print(
            model,
            "max",
            max(lens.values()),
            "full matches",
            sum(words(t) == words(dev[i]["en"]) for i, t in texts[model].items()),
        )
        print(
            "At least",
            {n: sum(k >= n for k in lens.values()) for n in (6, 8, 10, 12, 15, 20)},
        )
    ids = [i for i in dev if texts[REF][i]]
    for label, lines in [
        ("Reference", [dev[i]["en"] for i in ids]),
        (REF, [texts[REF][i] for i in ids]),
    ]:
        counts = Counter(w for t in lines for w in words(t))
        print(
            label,
            "bracketed rows",
            sum("[" in t for t in lines),
            "their",
            counts["their"],
            "his",
            counts["his"],
        )
    # Keep the same rows for all systems, selected by GLM overlap.
    for n in (8, 10, 12, 15):
        keep = [i for i in dev if matches[REF][i] < n]
        refs = [[dev[i]["en"] for i in keep]]
        print(
            "Below",
            n,
            len(keep),
            {
                k: round(CHRF().corpus_score([v[i] for i in keep], refs).score, 2)
                for k, v in texts.items()
            },
        )
    verify(dev, texts[REF])


if __name__ == "__main__":
    totals(read("source-checks.csv"))
    if sys.argv[1:] == ["--private"]:
        audit()
