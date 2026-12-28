"""Fetch the selected train and development chapters on approved private storage."""
from pathlib import Path
import json
import subprocess
import sys
import time
from urllib.parse import urlencode


def fetch(cache):
    cache.mkdir(mode=0o700, parents=True, exist_ok=False)
    pages = json.loads(Path(__file__).with_name('revisions.json').read_text())
    ids = list(map(str, pages.values()))
    for i in range(0, len(ids), 20):
        q = dict(action='query', revids='|'.join(ids[i:i+20]), prop='revisions',
                 rvprop='content|ids', rvslots='main', format='json', formatversion=2)
        url = 'https://www.wiktenauer.com/api.php?' + urlencode(q)
        data = subprocess.check_output(['curl', '-fsSL', '--max-time', '60', url])
        result = json.loads(data)['query']['pages']
        if len(result) != len(ids[i:i+20]):
            raise ValueError('incomplete batch')
        (cache / f'rev{i}.json').write_bytes(data)
        time.sleep(1)


if __name__ == '__main__':
    fetch(Path(sys.argv[1]))
