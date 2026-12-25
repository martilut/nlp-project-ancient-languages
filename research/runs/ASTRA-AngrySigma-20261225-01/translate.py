"""One private Codex CLI session per German development passage. No scheduler."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import subprocess
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SPLIT = 'f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72'
PROMPT = ('Translate this Early New High German fencing passage into modern English. '
          'Return only the translation.\nGerman: ')
POLICY = ('Translate the supplied passage directly. Do not call any tools or access '
          'files, the network, or other contexts. Respond with the translation alone.')
ARGS = ['exec', '--model', 'gpt-6.3-astra', '--ignore-user-config', '--no-subagents',
        '--ephemeral', '--skip-git-repo-check', '--sandbox', 'read-only', '--json',
        '--color', 'never', '-c', 'model_reasoning_effort="high"', '-c', 'web_search="disabled"',
        '-c', f'developer_instructions="{POLICY}"', '-c', 'project_doc_max_bytes=0']
for feature in ('apps plugins shell_tool unified_exec multi_agent_v2 memories '
                'image_generation hooks browser_use browser_annotation_api').split():
    ARGS.extend(['--disable', feature])
ARGS.append('-')
EVENTS = ['thread.started', 'turn.started', 'agent_message', 'turn.completed']


def development(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != SPLIT:
        raise ValueError('Expected frozen Meyer dev file')
    return [json.loads(line) for line in raw.splitlines()]


def request(row):
    return (PROMPT + row['de']).encode('utf-8')


def validate(record, row):
    if (record['key'] != f"dev-{row['id']}" or record['cmd'][1:] != ARGS
            or record['sha256'] != sha256(request(row)).hexdigest()):
        raise ValueError('Mismatched ID, prompt or CLI settings')
    text = record['prediction']
    if record['status'] == 'timeout' and text == '':
        return text
    if (record['status'] not in ('ok', 'empty') or record['rc'] != 0
            or record['errors'] or record['events'] != EVENTS
            or len(record['usage']) != 1 or not isinstance(text, str)
            or bool(text.strip()) != (record['status'] == 'ok')):
        raise ValueError('Incomplete attempt or unexpected tool or turn events')
    return text


def execute(row, folder, deadline):
    key = f"dev-{row['id']}"
    target = folder / (key + '.json')
    if target.exists():
        record = json.loads(target.read_text())
        validate(record, row)
        return record['status']
    start = time.time()
    if start >= deadline:
        raise TimeoutError('Stop at the declared time budget')
    payload = request(row)
    record = dict(key=key, cmd=['codex', *ARGS], start=start, status='started',
                  sha256=sha256(payload).hexdigest(), prediction='')
    with target.open('x') as stream:
        json.dump(record, stream)
    try:
        with tempfile.TemporaryDirectory() as cwd:
            proc = subprocess.run(record['cmd'], input=payload, cwd=cwd,
                                  timeout=min(180, deadline-start), capture_output=True)
        target.with_suffix('.stderr').write_bytes(proc.stderr)
        events = [json.loads(line) for line in proc.stdout.splitlines() if line.strip()]
        types = [e.get('item', {}).get('type', e['type']) for e in events]
        record.update(rc=proc.returncode, events=types, status='invalid',
                      usage=[e['usage'] for e in events if e.get('usage')],
                      errors=[e['type'] for e in events if e['type'] in ('error', 'turn.failed')])
        if types == EVENTS and events[2]['type'] == 'item.completed':
            text = events[2]['item']['text']
            record.update(prediction=text, status='ok' if text.strip() else 'empty')
    except subprocess.TimeoutExpired:
        record['status'] = 'timeout'
    record['elapsed'] = round(time.time()-start, 2)
    temp = target.with_suffix('.tmp')
    temp.write_text(json.dumps(record, ensure_ascii=False))
    temp.replace(target)
    validate(record, row)
    print(key, record['status'], flush=True)
    return record['status']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('stage', choices=['pilot', 'finish'])
    parser.add_argument('folder', type=Path)
    parser.add_argument('--authorized', action='store_true', required=True,
                        help='Confirm permission to send German dev text to the configured service')
    opts = parser.parse_args()
    os.umask(0o077)
    rows = development(ROOT / 'data/local/meyer-dev.jsonl')
    folder = opts.folder.resolve()
    start = folder / 'start'
    if opts.stage == 'pilot':
        folder.mkdir(parents=True, exist_ok=False)
        start.write_text(str(time.time()))
        (folder / 'outputs').mkdir()
    deadline = float(start.read_text()) + 7200
    out = folder / 'outputs'
    for row in rows[:3]:
        if opts.stage == 'finish' and not (out / f"dev-{row['id']}.json").exists():
            raise ValueError('Missing pilot')
        if execute(row, out, deadline) != 'ok':
            raise ValueError('Pilot failed')
    if opts.stage == 'finish':
        with ThreadPoolExecutor(2) as pool:
            for i in range(0, len(rows), 2):
                list(pool.map(lambda row: execute(row, out, deadline), rows[i:i+2]))


if __name__ == '__main__':
    main()
