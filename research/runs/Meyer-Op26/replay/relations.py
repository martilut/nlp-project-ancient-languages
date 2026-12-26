"""Extract of PR 30, research/cpu26/common.py and cpu03.py at 595854c.
Only the reviewed word, slot and evaluation routines are included.
"""
import unicodedata,re
import numpy as np
from sacrebleu.metrics import CHRF
from scipy.stats import spearmanr
def words(s):
    return re.findall(r"[^\W\d_]+", unicodedata.normalize("NFC", s).casefold())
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
