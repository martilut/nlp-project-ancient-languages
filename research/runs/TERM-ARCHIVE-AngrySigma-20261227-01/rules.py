"""CPU-06/07 definitions from PR 50, including CPU-03 slots."""
import re
import unicodedata
from collections import Counter
from functools import lru_cache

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


def families(r):
    return Counter(family(w) for w in words(r["de"]) if family(w))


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
