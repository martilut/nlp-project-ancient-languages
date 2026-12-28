"""Public CorpusSearch query for the 0.9 version, one source at a time."""
from pathlib import Path
import re
import subprocess
import time

url = 'https://www.chlg.ugent.be/corpus/'
out = Path('data/chlg')
out.mkdir(parents=True, exist_ok=True)
page = subprocess.check_output(['curl','-fsSL',url], text=True)
sources = re.findall(r'<option value="([a-f0-9]+)">(CHLG-0\.9_[\w.-]+\.psd)', page)
print(len(sources), flush=True)
for key, name in sources:
    path = out/(name+'.out')
    if not path.exists():
        body = subprocess.check_output(['curl','-fsSL','--retry','2',url,'--data-urlencode',
            'files[]='+key,'--data-urlencode','query=(* iDoms ORTHO)','--data-urlencode',
            'node=$ROOT','-d','options=&download=on&btn_submit=Search'])
        assert b'whole search, hits/tokens/total' in body
        path.write_bytes(body)
        time.sleep(2)
    print(name, path.read_text().splitlines()[-2], flush=True)
