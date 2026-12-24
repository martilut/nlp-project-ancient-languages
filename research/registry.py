"""Generate the board index and check that reports account for their model runs."""
import argparse
import json
from pathlib import Path
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from evaluation.leaderboard import validate

DOCS = ROOT / 'docs'
RUNS = ROOT / 'research/runs'
# Existing reports that use diagnostics or synthetic fixtures instead of full model trials.
STUDIES = {'A1-yaiiov-20261223-01','C3-AngrySigma-20261223-01',
           'C4-AngrySigma-20261223-01','DEV-02','MR3-AngrySigma-20261224-01'}


LEGACY = {'B2-AngrySigma-20261223-01','N1-local-01','N2-local-01','CPU-01','Meyer-01'}


def check_report(name, body, conditions):
    declarations = [line.removeprefix('Board conditions:').strip()
                    for line in body.splitlines() if line.startswith('Board conditions:')]
    if len(declarations) > 1:
        raise ValueError(f'{name}: duplicate condition declaration')
    if declarations:
        value = declarations[0]
        expected = set() if value == 'study' else {x.strip() for x in value.split(',')}
        if expected != conditions:
            raise ValueError(f'{name}: registry differs from declaration: {expected ^ conditions}')
    elif name not in STUDIES and (name not in LEGACY or not conditions):
        raise ValueError(f'{name}: register each model condition or declare Board conditions: study')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--write', action='store_true', help='Update report titles and links')
    args = parser.parse_args()
    rows = validate(json.loads((DOCS/'experiments.json').read_text()))
    by_path = {}
    for row in rows:
        if row['status']=='announced':
            continue  # The validator requires an issue 6 comment reference.
        path = (ROOT/row['evidence']).resolve()
        if not path.is_relative_to(ROOT) or not path.is_file():
            raise ValueError(f"Missing evidence for {row['id']}")
        by_path.setdefault(path, set()).add(row['id'])
    reports = {}
    for path in sorted(RUNS.glob('*/report.md')):
        body = path.read_text()
        name = path.parent.name
        check_report(name, body, by_path.get(path, set()))
        reports[name] = body.splitlines()[0].lstrip('# ').split(' · ', 1)[-1]
    # Check all four full conditions directly against the recovered Meyer-01 evidence.
    records = {r['id']: r for r in rows}
    for trial, model in json.loads((RUNS/'Meyer-01/results.json').read_text())['models'].items():
        for stage in ('base','tuned'):
            row = records[f'Meyer-01-{trial}-{stage}']
            for field in ('n','chrF','chrFpp','BLEU','flagged'):
                if row[field] != model[stage][field.lower()]:
                    raise ValueError(f'Meyer-01 {trial} {stage} {field} mismatch')
    index = DOCS/'reports.json'
    if args.write:
        index.write_text(json.dumps(reports,ensure_ascii=False,indent=2)+'\n')
    if reports != json.loads(index.read_text()):
        raise ValueError('Run python3 research/registry.py --write and commit docs/reports.json')
    print(f'{len(reports)} reports and {len(rows)} model records checked')


if __name__ == '__main__':
    main()
