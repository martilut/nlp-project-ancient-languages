"""Rescore locally. Optional archive comparison uses the original first attempts."""
import argparse
import csv
from hashlib import sha256
import io
import json
from pathlib import Path
import sys
import tarfile

from sacrebleu.metrics import CHRF, BLEU
from translate import ROOT, HERE, development, validate

sys.path.insert(0, str(ROOT))
from evaluation.statistical_tests import ChapterSamples
from evaluation.overlap_analysis import matches
from evaluation.failure_detection import flags


def baseline(raw, digest, rows):
    if sha256(raw).hexdigest() != digest:
        raise ValueError('Baseline digest mismatch')
    reader = csv.DictReader(io.StringIO(raw.decode('utf-8-sig')), strict=True)
    records = list(reader)
    mapping = {int(r['id']): r['prediction'] for r in records}
    if len(records) != len(mapping) or set(mapping) != {r['id'] for r in rows}:
        raise ValueError('Duplicate or mismatched IDs')
    return [mapping[r['id']] for r in rows]


def compare(rows, systems, primary):
    refs = [r['en'] for r in rows]
    boot = ChapterSamples([r['chapter'] for r in rows])
    draws, report = {}, {}
    for name, preds in systems.items():
        stats = {k: metric.corpus_score(preds, [refs]).score for k, metric in
                 [('chrF', CHRF()), ('chrF++', CHRF(word_order=2)), ('BLEU', BLEU(tokenize='13a'))]}
        draws[name] = boot.scores(preds, [refs])
        if abs(stats['chrF'] - draws[name][0]) > 1e-8:
            raise ValueError('Bootstrap statistic differs from direct score')
        stats['nonempty'] = sum(bool(p.strip()) for p in preds)
        stats['flagged'] = sum(bool(flags(r['de'], p)) for r, p in zip(rows, preds))
        if primary:
            for k in (8, 10):
                drop = matches(k)
                sub = [[p for r, p in zip(rows, seq) if r['id'] not in drop] for seq in [preds, refs]]
                stats['exclude_'+str(k)] = CHRF().corpus_score(sub[0], [sub[1]]).score
        report[name] = stats
    for name in systems:
        if name != 'astra':
            report['astra_vs_'+name] = boot.summarize(draws['astra'] - draws[name])
    return report


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('outputs', type=Path)
    parser.add_argument('--dev', type=Path, default=ROOT / 'data/local/meyer-dev.jsonl')
    parser.add_argument('--qduel', type=Path, help='Private QDUEL results tar.gz')
    parser.add_argument('--glm', type=Path, help='B2 first-pass CSV')
    parser.add_argument('--published', action='store_true')
    args = parser.parse_args()
    rows = development(args.dev)
    systems = {}
    if args.qduel:
        hashes = {k: v for v, k in (line.split() for line in
                  (HERE.parent / 'QDUEL-01/artifacts.sha256').read_text().splitlines())}
        with tarfile.open(args.qduel) as archive:
            for name in ('base', 'tuned'):
                key = 'QDUEL-01/' + name + '.csv'
                raw = archive.extractfile('QDUEL-results/fits/' + key).read()
                systems[name] = baseline(raw, hashes[key], rows)
    if args.glm:
        systems['glm'] = baseline(args.glm.read_bytes(),
            '0d70db53d1bcc33c1f235682823c16b44f574983fe1b90294a9c3f9a590a5b47', rows)
    files = [args.outputs / f"dev-{r['id']}.json" for r in rows]
    if set(files) != set(args.outputs.glob('dev-*.json')):
        raise ValueError('Incomplete or unexpected development outputs')
    records = [json.loads(f.read_text()) for f in files]
    systems['astra'] = [validate(rec, r) for rec, r in zip(records, rows)]
    results = compare(rows, systems, True)
    if 'glm' in systems:
        ids = [i for i, p in enumerate(systems['glm']) if p.strip() and systems['astra'][i].strip()]
        results['both_nonempty'] = compare([rows[i] for i in ids], {
            k: [systems[k][i] for i in ids] for k in ('glm', 'astra')}, False)
        results['both_nonempty']['n'] = len(ids)
    if args.published:
        hashes = {k: v for v, k in (line.split() for line in
                  (HERE / 'artifacts.sha256').read_text().splitlines())}
        for f in files:
            if sha256(f.read_bytes()).hexdigest() != hashes['outputs/' + f.name]:
                raise ValueError('Archived record differs')
        if results != json.loads((HERE / 'scores.json').read_text()):
            raise ValueError('Expected original records and both original comparators')
    print(json.dumps(results, indent=2))


if __name__ == '__main__':
    main()
