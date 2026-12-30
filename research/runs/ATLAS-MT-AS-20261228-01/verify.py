"""Validate the aggregate study receipt. Python 3.11+ with only the standard library."""
from pathlib import Path
import math, json, hashlib

folder=Path(__file__).resolve().parent

def check(ok,why):
    if not ok:
        raise ValueError(why)

def inspect(data):
    check(data['n']==98 and data['chapters']==7,'development population')
    arms=data['arms']
    check(set(arms)==set(data['plan']),'coverage')
    for key,row in arms.items():
        check(row['n']==98,'missing rows')
        for k in ['cap','empty','duplicate','short']:
            check(type(row[k])==int and 0<=row[k]<=98,k)
        for k in ['chrF','chrFpp','BLEU']:
            check(math.isfinite(row[k]) and 0<=row[k]<=100,k)
    for scope,s in data['sets'].items():
        check(s['n']==data['sizes'][scope],scope)
        for label,pair in s['paired'].items():
            low,high=pair['interval95']
            check(low<=high and pair['seed']==42 and pair['draws']==10000,'bootstrap')
            check(len(pair['without_chapter'])==7,'chapter coverage')
            a,b=label.split(' minus ')
            check(abs(pair['delta_chrF']-(s['scores'][a]-s['scores'][b]))<1e-8,label)
    check(all(abs(data['sets']['full']['scores'][a]-r['chrF'])<1e-8 for a,r in arms.items()),'inconsistent full result')
    check(set(data['primary'])<=data['sets']['full']['paired'].keys(),'primary')
    check(data['adjudicated']==0,'reader status')

def main():
    data=json.loads((folder/'aggregates.json').read_text())
    inspect(data)
    for line in (folder/'SHA256SUMS').read_text().splitlines():
        sha,name=line.split()
        check(name==Path(name).name and hashlib.sha256((folder/name).read_bytes()).hexdigest()==sha,name)
    print('Aggregate checks passed')
if __name__=='__main__':
    main()
