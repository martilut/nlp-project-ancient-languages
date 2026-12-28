# P3 vocabulary via snapshot/pr50 research/terms27/study.py
import re,unicodedata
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
