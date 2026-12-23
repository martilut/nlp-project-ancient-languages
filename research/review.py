"""Read-only local review snapshot. Never run PR code or mutate GitHub."""
import argparse
from collections import Counter
import datetime as dt
import json
from pathlib import Path
from board import UTC, REPO, START, api, read, status

CACHE = Path(__file__).resolve().parents[1]/'data/local/review-snapshot.json'


def snapshot():
    data, sha = read()
    now = dt.datetime.now(UTC)
    tasks = []
    for task in START + data['extra']:
        key = task['id']
        tasks.append(dict(id=key,title=task['title'],state=status(data,task,now),
                          work=data['work'].get(key,{})))
    pulls = []
    page = 1
    while True:
        batch = api(f'repos/{REPO}/pulls?state=open&per_page=100&page={page}')
        for pr in batch:
            pulls.append(dict(url=pr['html_url'],base=pr['base']['ref'],head=pr['head']['sha'],
                              draft=pr['draft'],title=pr['title']))
        if len(batch)<100:
            break
        page += 1
    return dict(observed=now.isoformat(),ledger_blob=sha,tasks=tasks,pulls=pulls)


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--offline',action='store_true',help='read only the last saved snapshot')
    if p.parse_args().offline:
        result=json.loads(CACHE.read_text())
        print('Cached snapshot. Refresh before acting.')
    else:
        result=snapshot()
        CACHE.parent.mkdir(parents=True,exist_ok=True)
        CACHE.write_text(json.dumps(result,indent=2))
    print(result['observed'],dict(Counter(t['state'] for t in result['tasks'])))
    for task in result['tasks']:
        if task['state'] in {'blocked','review','expired'}:
            print(json.dumps(task))
    print('Open pull requests',len(result['pulls']))
    for pr in result['pulls']:
        print(json.dumps(pr))
