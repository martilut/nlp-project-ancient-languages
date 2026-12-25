"""CPU experiments. Invocation: python cpuNN.py PRIVATE_ROOT UNIQUE_RUN_NAME."""

import hashlib
import json
import re
import sys
import time
import unicodedata

from pathlib import Path

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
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


def tf(char=False):
    if char:
        return TfidfVectorizer(
            analyzer="char_wb", ngram_range=(3, 5), sublinear_tf=True
        )
    return TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True)


def mean(xs):
    a = list(xs)
    return round(float(np.mean(a)), 5) if a else None


class Run:
    def __init__(self):
        self.start = time.process_time()
        self.root = Path(sys.argv[1])
        if not re.fullmatch("[a-zA-Z0-9_-]+", sys.argv[2]):
            raise ValueError("Unsafe name")
        self.out = self.root / sys.argv[2]
        self.out.mkdir(mode=0o700)
        self.files = {}
        self.train = self.load("meyer-train")
        self.dev = self.load("meyer-dev")
        if (
            len(self.train) != 484
            or len(self.dev) != 98
            or len({r["id"] for r in self.train + self.dev}) != 582
        ):
            raise ValueError("Split")

    def check(self, name):
        p = self.root / name
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if HASH[name] != h:
            raise ValueError(name)
        self.files[name] = h
        return p

    def load(self, name):
        return list(
            map(json.loads, self.check(name + ".jsonl").read_text().splitlines())
        )

    def save(self, name, rows):
        (self.out / (name + ".json")).write_text(
            json.dumps(rows, ensure_ascii=False, indent=2, allow_nan=False, default=int)
            + "\n"
        )

    def finish(self, summary):
        self.save("summary", summary)
        self.save(
            "manifest",
            dict(
                inputs=self.files,
                cpu_seconds=time.process_time() - self.start,
                sha256={
                    p.name: hashlib.sha256(p.read_bytes()).hexdigest()
                    for p in self.out.iterdir()
                },
            ),
        )
        print(self.out.name, round(time.process_time() - self.start, 2))
