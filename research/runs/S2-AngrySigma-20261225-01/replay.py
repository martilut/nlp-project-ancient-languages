"""Recompute the aggregate S2 diagnostics from frozen private evidence."""
import csv
from hashlib import sha256
import json
from pathlib import Path
import re
import sys
import zipfile

from sacrebleu.metrics import CHRF

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from evaluation.overlap_analysis import matches
from evaluation.statistical_tests import ChapterSamples

PROMPT = ('Translate this Early New High German fencing passage into modern English. '
          'Return only the translation.\nGerman: ')
MODELS = {'Astra': 'astra', 'Qwen': 'tuned', 'GLM': 'glm', 'base': 'base',
          **{f'{i}%': f'q{i}' for i in [10, 25, 50, 75]}}


def check(condition, message):
    if not condition:
        raise ValueError(message)


def digest(s):
    return sha256(s.encode()).hexdigest()


def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        return list(csv.DictReader(f, strict=True))


def lines(path):
    return list(map(json.loads, path.read_text().splitlines()))


def index(records, key, size):
    result = {int(r[key]): r for r in records}
    check(len(result) == len(records) == size, key)
    return result


def correct(value, expected):
    def normalized(s):
        return {'two': '2', 'three': '3'}.get(s.casefold(), s.casefold())
    return normalized(value) in map(normalized, expected.split(' or '))


def adjudicate(folder, rows, models):
    key = index(json.loads((folder/'key.json').read_text()), 'job', 48)
    blind = index(lines(folder/'blind.jsonl'), 'item', 48)
    with zipfile.ZipFile(folder/'requests.zip') as archive:
        req = index(list(map(json.loads, archive.read('requests.jsonl').splitlines())), 'id', 48)
    observed = list(csv.reader((folder/'astra.tsv').read_text().splitlines(), delimiter='\t'))
    check(len(observed) == 48 and {int(r[1]) for r in observed} == set(key) == set(req), 'coverage')
    cases = {}
    for n, (item, job, label) in enumerate(observed, 1):
        j = int(job)
        k = key[j]
        i, arm = k['source_id'], k['arm']
        check(int(item) == n and blind[n]['job'] == j and blind[n]['slot'] == k['slot'], 'worksheet')
        src = req[j]['body']['messages'][-1]['content']
        record = json.loads((folder/'responses'/f'check-{j}.json').read_text())
        check(record['key'] == f'check-{j}' and record['status'] == 'ok' and
              record['events'] == ['thread.started', 'turn.started', 'agent_message', 'turn.completed']
              and record['sha256'] == digest(PROMPT + src) and k['source_sha256'] == digest(src)
              and record['prediction'] == blind[n]['translation'] and record['prediction'].strip(), 'response')
        case = cases.setdefault(i, {'id': i, 'category': k['category']})
        check(arm not in case and case['category'] == k['category'], 'pair')
        case[arm] = int(correct(label, k['expected']))
        if arm == 'original':
            check(src == rows[i]['de'], 'original')
            case['expected'] = k['expected']
            case['identical'] = int(record['prediction'] == models['Astra'][i])
        else:
            a, b = src.split(), rows[i]['de'].split()
            check(len(a) == len(b) and sum(x != y for x, y in zip(a, b)) == 1, 'edit')
    old = index(read_csv(HERE.parent/'B2-AngrySigma-20261223-01/source-checks.csv'), 'id', 24)
    check(set(old) == set(cases), 'selection')
    mapping = index(lines(folder/'mapping.jsonl'), 'item', 72)
    panel = index(lines(folder/'panel.jsonl'), 'item', 72)
    ratings = list(csv.reader((folder/'panel.tsv').read_text().splitlines(), delimiter='\t'))
    check(len(ratings) == 72, 'ratings')
    slots = {r['source_id']: r['slot'] for r in key.values() if r['arm'] == 'original'}
    for n, (item, label) in enumerate(ratings, 1):
        i, model = mapping[n]['id'], mapping[n]['model']
        check(model in ('Astra', 'Qwen', 'GLM') and model not in cases[i] and int(item) == n
              and panel[n]['slot'] == slots[i] and panel[n]['translation'] == models[model][i], 'mapping')
        cases[i][model] = int(correct(label, cases[i]['expected']))
    for i, case in cases.items():
        del case['expected']
        case['paired'] = case['original'] * case['edit']
        case['glm_paired'] = int(old[i]['paired'])
    originals = {k['source_id']: json.loads((folder/'responses'/f'check-{j}.json').read_text())['prediction']
                 for j, k in key.items() if k['arm'] == 'original'}
    return cases, originals


def strip_pronouns(text):
    return ' '.join(re.sub(r'\b(he|him|his|they|them|their)\b', '', text, flags=re.I).split())


def normalize(text):
    forms = {'he': 'they', 'him': 'them', 'his': 'their'}

    def sub(match):
        word = match[0]
        replacement = forms[word.lower()]
        return replacement.capitalize() if word[0].isupper() else replacement

    return re.sub(r'\b(he|him|his)\b', sub, text, flags=re.I)


def score(rows, models, ids, transform=lambda text: text):
    ids = sorted(ids)
    boot = ChapterSamples([rows[i]['chapter'] for i in ids])
    refs = [transform(rows[i]['en']) for i in ids]
    draws = {m: boot.scores([transform(system[i]) for i in ids], [refs])
             for m, system in models.items()}
    result = {'n': len(ids), 'chrF': {m: float(v[0]) for m, v in draws.items()}}
    for m in ['Qwen', 'GLM']:
        result[m+'_minus_Astra'] = boot.summarize(draws[m] - draws['Astra'])
    return result


def replay(folder):
    for line in (HERE/'artifacts.sha256').read_text().splitlines():
        expected, file = line.split()
        check(sha256((folder/file).read_bytes()).hexdigest() == expected, file)
    rows = index(lines(folder/'dev.jsonl'), 'id', 98)
    systems = {}
    for model, file in MODELS.items():
        data = index(read_csv(folder/(file+'.csv')), 'id', 98)
        check(data.keys() == rows.keys(), file)
        systems[model] = {i: r['prediction'] for i, r in data.items()}
    cases, originals = adjudicate(folder, rows, systems)
    movement = [i for i, c in cases.items() if c['category'] != 'detail']
    panels = {'all': rows, 'selected': cases, 'movement': movement,
              'remaining': rows.keys()-cases.keys(),
              **{f'exclude{k}': rows.keys()-matches(k) for k in (8, 10)}}
    report = {name: score(rows, systems, ids) for name, ids in panels.items()}
    boot = ChapterSamples([r['chapter'] for r in rows.values()])
    refs = [r['en'] for r in rows.values()]
    predictions = {m: [s[i] for i in rows] for m, s in systems.items()}
    plain = {m: boot.scores(seq, [refs]) for m, seq in predictions.items()}
    budgets = ['base', '10%', '25%', '50%', '75%', 'Qwen']
    report['by_budget'] = {m: boot.summarize(plain[m] - plain['Astra']) for m in budgets}
    for name, fn in [('pronoun_mapping', normalize), ('pronoun_deletion', strip_pronouns)]:
        report[name] = score(rows, systems, rows, fn)
        edited = {m: boot.scores(list(map(fn, seq)), [list(map(fn, refs))])
                  for m, seq in predictions.items()}
        report[name]['gap_change'] = boot.summarize(
            (edited['Qwen'] - edited['Astra']) - (plain['Qwen'] - plain['Astra']))
        report[name]['by_budget'] = {
            m: boot.summarize(edited[m] - edited['Astra']) for m in budgets}
    from collections import Counter
    report['pronoun_counts'] = {
        m: dict(Counter(w for text in seq for w in re.findall(
            r'\b(he|him|his|they|them|their)\b', text.lower())))
        for m, seq in {**predictions, 'reference': refs}.items()}
    report['fresh'] = score(rows, dict(systems, Astra=originals), cases)
    small = ChapterSamples([rows[i]['chapter'] for i in sorted(cases)])
    small_refs = [rows[i]['en'] for i in sorted(cases)]
    def sample(system):
        return small.scores([system[i] for i in sorted(cases)], [small_refs])
    report['fresh']['change'] = small.summarize(sample(originals) - sample(systems['Astra']))
    metric = CHRF()
    for i, c in cases.items():
        for m in ('Qwen', 'GLM', 'Astra'):
            c[m+'_chrF'] = round(metric.sentence_score(systems[m][i], [rows[i]['en']]).score, 4)
    report['cases'] = [cases[i] for i in sorted(cases)]
    return report


if __name__ == '__main__':
    print(json.dumps(replay(Path(sys.argv[1])), indent=2))
