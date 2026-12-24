"""Score paired development predictions against one or two frozen translations."""

import argparse
import csv
import json
import re
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory

from sacrebleu.metrics import BLEU, CHRF

from . import panel_inputs as inputs
from . import translation_metrics as c4
from .reference_order import panel_chrf
from .statistical_tests import ChapterSamples

METRICS = ("chrF", "chrFpp", "BLEU")


def winner(gap):
    if abs(gap) <= 1e-10:
        return "tie"
    return "candidate" if gap > 0 else "baseline"


def sensitivity(conditions, metric):
    winners = {k: v["winner"][metric] for k, v in conditions.items()}
    if len(winners) == 1:
        return "single reference"
    flags = []
    if "tie" in winners.values():
        flags.append("inconclusive (tie)")
    if {winners["primary"], winners["reversed"]} == {"baseline", "candidate"}:
        flags.append("order reversal")
    if {w for k, w in winners.items() if k.startswith("only:")} == {"baseline", "candidate"}:
        flags.append("translator reversal")
    if not flags and len(set(winners.values())) > 1:
        flags.append("joint and individual rankings differ")
    return ", ".join(flags) or "consistent direction"


def score_panel(systems, references, first, groups, *, draws=10000, seed=42):
    """Keep the original predictions and paired samples fixed across conditions."""
    samples = ChapterSamples(groups, seed, draws)
    points = {}
    for key, predictions in systems.items():
        points[key] = {
            "chrF": panel_chrf(predictions, references),
            "chrFpp": panel_chrf(predictions, references, word_order=2),
        }
    order = points["baseline"]["chrF"]["order"]
    # Each condition ranks the same two systems. Never pool different panels.
    orders = {f"only:{k}": [k] for k in order}
    if len(order) == 2:
        orders.update(primary=order, reversed=order[::-1])
    conditions, gaps = {}, {}
    for label, keys in orders.items():
        streams = [references[k] for k in keys]
        scores, vectors = {}, {}
        bleu = BLEU(tokenize="13a")
        for key, predictions in systems.items():
            scores[key] = {
                name: result["individual"][keys[0]] if len(keys) == 1 else result[label]
                for name, result in points[key].items()
            }
            scores[key]["BLEU"] = bleu.corpus_score(predictions, streams).score
            vectors[key] = samples.scores(predictions, streams)
        gaps[label] = vectors["candidate"] - vectors["baseline"]
        delta = {m: scores["candidate"][m] - scores["baseline"][m] for m in METRICS}
        signatures = {"BLEU": str(bleu.get_signature())}
        for name, word_order in (("chrF", 0), ("chrFpp", 2)):
            metric = CHRF(word_order=word_order)
            metric.corpus_score(systems["baseline"], streams)
            signatures[name] = str(metric.get_signature())
        conditions[label] = {
            "order": keys,
            "scores": scores,
            "signatures": signatures,
            "gap": delta,
            "winner": {m: winner(d) for m, d in delta.items()},
            "paired": samples.summarize(gaps[label]),
        }

    # Subtract *within each draw* before computing the interval for a change.
    anchor = f"only:{first}"
    for label, row in conditions.items():
        row["change_from_first"] = samples.summarize(gaps[label] - gaps[anchor])
    if len(order) == 2:
        conditions["reversed"]["gap_change"] = {
            m: conditions["reversed"]["gap"][m] - conditions["primary"]["gap"][m] for m in METRICS
        }
        conditions["reversed"]["change_from_primary"] = samples.summarize(
            gaps["reversed"] - gaps["primary"]
        )
    return conditions


def evaluate(rows, baseline, candidate, *, second=None, subset=None, synthetic=False, draws=10000):
    name, index = inputs.select(rows, subset)
    first = "alpha" if synthetic else "garber"
    references = {first: [r["en"] for r in index.values()]}
    editions = {first: "fixture" if synthetic else c4.DIGEST}
    if second is not None:
        lineage, edition, texts = inputs.additional(second, index, first)
        references[lineage] = texts
        editions[lineage] = edition
    systems = {}
    for key, path in (("baseline", baseline), ("candidate", candidate)):
        records = c4.read(path, index)
        systems[key] = [records[i]["prediction"] for i in index]
    groups = [r["chapter"] for r in index.values()]
    conditions = score_panel(systems, references, first, groups, draws=draws)
    ids = list(index)
    manifest = [(i, r["chapter"], inputs.source_hash(r["de"])) for i, r in index.items()]
    dataset = "synthetic" if synthetic else "Meyer dev"
    id_hash = inputs.digest(ids)
    panel_hash = inputs.digest([manifest, references, editions])
    for condition in conditions.values():
        condition["ranking_key"] = inputs.digest(
            [dataset, id_hash, panel_hash, condition["order"], condition["signatures"]]
        )
    return {
        "dataset": dataset,
        "selection": name,
        "n": len(ids),
        "excluded": len(rows) - len(ids),
        "chapters": dict(Counter(groups)),
        "weapons": {} if synthetic else dict(Counter(g.split("_")[0] for g in groups)),
        "first": first,
        "editions": editions,
        "ids_sha256": id_hash,
        "panel_sha256": panel_hash,
        "systems": {
            k: {"empty": sum(not p.strip() for p in v), "sha256": inputs.digest([ids, v])}
            for k, v in systems.items()
        },
        "conditions": conditions,
        "sensitivity": {m: sensitivity(conditions, m) for m in METRICS},
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run")
    parser.add_argument("--baseline", type=Path)
    parser.add_argument("--candidate", type=Path)
    parser.add_argument("--second", type=Path, help="Reviewed independent reference CSV")
    parser.add_argument("--subset", type=Path, help="Frozen JSON selection with name and ids")
    parser.add_argument("--demo", action="store_true", help="Use invented examples only")
    args = parser.parse_args()
    if not re.fullmatch(r"[A-Za-z0-9_-]+", args.run):
        parser.error("Invalid run ID")
    folder = c4.DEV.parent / "multi-reference" / args.run
    if folder.exists():
        parser.error("Use a new run ID")
    if args.demo:
        if any((args.baseline, args.candidate, args.second, args.subset)):
            parser.error("Demo accepts no input files")
        from .panel_demo import fixture

        with TemporaryDirectory() as work:
            result = evaluate(**fixture(Path(work)))
    else:
        if not (args.baseline and args.candidate):
            parser.error("Supply --baseline and --candidate or use --demo")
        try:
            result = evaluate(
                inputs.development(),
                args.baseline,
                args.candidate,
                second=args.second,
                subset=args.subset,
            )
        except (ValueError, KeyError, csv.Error) as exc:
            parser.error(str(exc))
    from .panel_report import render

    html = render(result)
    folder.mkdir(parents=True, exist_ok=False)
    (folder / "summary.json").write_text(
        json.dumps(result, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    (folder / "report.html").write_text(html, encoding="utf-8")
    print(folder)


if __name__ == "__main__":
    main()
