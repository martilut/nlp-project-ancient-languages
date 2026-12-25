"""Offline B3 evaluation. Reject incomplete archives, retain first-pass failures."""
import argparse
from collections import Counter
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys

from sacrebleu.metrics import CHRF, BLEU

import client
import experiment
from client import HERE, ROOT
sys.path.insert(0, str(ROOT))
from evaluation.statistical_tests import ChapterSamples
from evaluation.failure_detection import flags

BASE = '24ee262ba52eb2fdba7cdf8d1ad1c995bb079ce41fd9c218de66993598c6fb89'
ARMS = ('A', 'B')
USAGE = ('input_tokens', 'cached_input_tokens', 'output_tokens', 'reasoning_output_tokens')


def normalize(text):
    forms = {'he': 'they', 'him': 'them', 'his': 'their'}

    def sub(match):
        word = match[0]
        replacement = forms[word.lower()]
        return replacement.capitalize() if word[0].isupper() else replacement

    return re.sub(r'\b(he|him|his)\b', sub, text, flags=re.I)


def grams(text, k=8):
    words = re.findall(r'[^\W_]+', text.casefold())
    return {tuple(words[i:i+k]) for i in range(len(words)-k+1)}


def baseline(path, rows, expected=BASE):
    if sha256(path.read_bytes()).hexdigest() != expected:
        raise ValueError('Frozen baseline checksum mismatch')
    with path.open(newline='') as f:
        records = list(csv.DictReader(f, strict=True))
    by_id = {int(r['id']): r['prediction'] for r in records}
    if len(records) != len(by_id) or set(by_id) != {r['id'] for r in rows}:
        raise ValueError('Unmatched baseline IDs')
    return [by_id[r['id']] for r in rows]


def archive(folder, pairs):
    expected = {f"dev-{r['id']}.json" for pair in pairs for r in pair}
    if len(expected) != 196 or {p.name for p in folder.glob('dev-*.json')} != expected:
        raise ValueError('Expected both attempts on each of 98 dev IDs')
    records = {arm: [] for arm in ARMS}
    for pair in pairs:
        for task in pair:
            r = json.loads((folder / f"dev-{task['id']}.json").read_text())
            client.validate(r, task)
            records[task['id'][0]].append(r)
    return records


def resources(records):
    usage = [u for r in records for u in r.get('usage', [])]
    return dict(status=dict(Counter(r['status'] for r in records)),
                calls_with_usage=len(usage), seconds=sum(round(r['elapsed']*100) for r in records)/100,
                wall_seconds=round(max(r['start']+r['elapsed'] for r in records) -
                                   min(r['start'] for r in records), 2),
                **{k: sum(u[k] for u in usage) for k in USAGE})


def contrasts(boot, series):
    return {
        'mean_minus_zero': boot.summarize((series['A']+series['B'])/2 - series['zero']),
        'B_minus_A': boot.summarize(series['B']-series['A']),
        **{arm+'_minus_zero': boot.summarize(series[arm]-series['zero']) for arm in ARMS}
    }


def score(rows, systems, transform):
    refs = [transform(r['en']) for r in rows]
    boot = ChapterSamples([r['chapter'] for r in rows])
    draws, stats = {}, {}
    for name, preds in systems.items():
        text = list(map(transform, preds))
        draws[name] = boot.scores(text, [refs])
        stats[name] = {k: metric.corpus_score(text, [refs]).score for k, metric in
                       [('chrF', CHRF()), ('chrFpp', CHRF(word_order=2)), ('BLEU', BLEU(tokenize='13a'))]}
        if abs(stats[name]['chrF'] - draws[name][0]) > 1e-8:
            raise ValueError('Corpus chrF differs from the paired scorer')
    return {'scores': stats, 'comparisons': contrasts(boot, draws)}, draws


def analyze(folder, zero, qwen=None):
    rows = client.development(ROOT/'data/local/meyer-dev.jsonl')
    if json.loads(json.dumps(experiment.plan())) != json.loads((HERE/'examples.json').read_text()):
        raise ValueError('Example drift')
    records = archive(folder, experiment.tasks())
    systems = {arm: [r['prediction'] for r in recs] for arm, recs in records.items()}
    systems['zero'] = baseline(zero, rows)
    primary, draws = score(rows, systems, lambda s: s)
    mapped, mapped_draws = score(rows, systems, normalize)
    changes = {k: mapped_draws[k]-draws[k] for k in systems}
    mapping_effect = contrasts(ChapterSamples([r['chapter'] for r in rows]), changes)
    diagnostics = {}
    train = {r['id']: r['en'] for r in map(json.loads,
             (ROOT/'data/local/meyer-train.jsonl').read_text().splitlines())}
    metric = CHRF()
    for arm, texts in systems.items():
        flagged = {r['id']: hits for r, text in zip(rows, texts)
                   if (hits := flags(r['de'], text))}
        counts = Counter(w for text in texts for w in re.findall(
            r'\b(he|him|his|they|them|their)\b', text.lower()))
        diagnostics[arm] = dict(nonempty=sum(bool(t.strip()) for t in texts),
                                flagged=flagged, pronouns=dict(counts))
        if arm == 'zero':
            continue
        exemplars = set().union(*(grams(train[i]) for i in experiment.plan()[arm]['ids']))
        repeat = [r['id'] for r, t in zip(rows, texts) if grams(t) & exemplars]
        zero_repeat = [r['id'] for r, t in zip(rows, systems['zero']) if grams(t) & exemplars]
        deltas = [metric.sentence_score(t, [r['en']]).score - metric.sentence_score(z, [r['en']]).score
                  for r, t, z in zip(rows, texts, systems['zero'])]
        diagnostics[arm].update(resources=resources(records[arm]),
                                shared_8gram=repeat, zero_shared_8gram=zero_repeat,
                                wins=sum(v>0 for v in deltas), ties=sum(v==0 for v in deltas))
    exclude = set().union(*(diagnostics[arm]['shared_8gram'] for arm in ARMS))
    keep = [i for i, r in enumerate(rows) if r['id'] not in exclude]
    sensitivity = {'excluded_ids': sorted(exclude)}
    if len({rows[i]['chapter'] for i in keep}) > 1:
        reduced, _ = score([rows[i] for i in keep],
                           {k: [v[i] for i in keep] for k, v in systems.items()}, lambda s: s)
        sensitivity['after_exclusion'] = reduced
    if qwen:
        digest = 'c6cdbe22faa7f679da2247b792ef89237099a2be592b2f0b98f0c2adb101f3e2'
        tuned = baseline(qwen, rows, digest)
        boot = ChapterSamples([r['chapter'] for r in rows])
        q = boot.scores(tuned, [[r['en'] for r in rows]])
        mean = (draws['A'] + draws['B'])/2
        sensitivity['Qwen_chrF'] = float(q[0])
        sensitivity['Qwen_minus_mean'] = boot.summarize(q - mean)
        sensitivity['Qwen_minus_zero'] = boot.summarize(q - draws['zero'])
    combined = resources(records['A'] + records['B'])
    return dict(primary=primary, pronoun_mapping=mapped, change_in_contrasts=mapping_effect,
                diagnostics=diagnostics, total=combined, post_hoc=sensitivity)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('outputs', type=Path)
    parser.add_argument('zero', type=Path)
    parser.add_argument('--qwen', type=Path, help='Original QDUEL-01 tuned.csv for context')
    parser.add_argument('--published', action='store_true')
    args = parser.parse_args()
    result = json.dumps(analyze(args.outputs, args.zero, args.qwen), indent=2)
    if args.published:
        for line in (HERE/'artifacts.sha256').read_text().splitlines():
            h, name = line.split()
            if sha256((args.outputs/name).read_bytes()).hexdigest() != h:
                raise ValueError(name)
        if result != (HERE/'results.json').read_text().strip():
            raise ValueError('Aggregate mismatch')
    print(result)


if __name__ == '__main__':
    main()
