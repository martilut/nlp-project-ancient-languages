"""Validate the public aggregate experiment registry and rank comparable runs."""
import json
import math
import re
from pathlib import Path

DOCS=Path(__file__).resolve().parents[1]/'docs'
EXPECTED={'Meyer':98,'RIDGES':11329,'Anselm':45996}


def validate(rows):
    seen=set()
    for r in rows:
        key=r['id']
        if key in seen or not re.fullmatch('[A-Za-z0-9._-]+',key):
            raise ValueError(f'Bad or duplicate run ID {key}')
        seen.add(key)
        for field in ('model','training','hardware','config','evidence','status','split','dataset'):
            if not r[field]:
                raise ValueError(field)
        if r.get('analysis', 'primary') not in ('primary', 'secondary'):
            raise ValueError('analysis')
        if r['status'] not in ('reported','verified','partial','failed','announced'):
            raise ValueError('status')
        if r['split']!='dev' or r['dataset'] not in EXPECTED:
            raise ValueError('Register only comparable dev experiments')
        if not 0<=r['n']<=EXPECTED[r['dataset']]:
            raise ValueError('coverage')
        if r['status'] in ('partial','failed'):
            continue
        if r['n']!=EXPECTED[r['dataset']]:
            raise ValueError('Incomplete run')
        keys=['chrF','chrFpp','BLEU'] if r['dataset']=='Meyer' else ['accuracy','cer']
        announcement = r['status']=='announced'
        if announcement and (r['dataset']!='Meyer' or not re.fullmatch(r'issues/6#issuecomment-\d+', r['evidence'])):
            raise ValueError('Announcements require a Meyer score and a source comment')
        for k in keys:
            v=r[k]
            if announcement and k!='chrF' and v is None:
                continue
            if v is None or not math.isfinite(v) or v<0 or (v>100 and k!='cer'):
                raise ValueError(k)
    return rows


if __name__=='__main__':
    runs=validate(json.loads((DOCS/'experiments.json').read_text()))
    for dataset in EXPECTED:
        metric='chrF' if dataset=='Meyer' else 'accuracy'
        eligible=[r for r in runs if r.get('analysis', 'primary') == 'primary' and r['dataset']==dataset and r['status'] in ('reported','verified','announced')]
        for r in sorted(eligible,key=lambda x:-x[metric]):
            print(dataset,r['id'],metric,r[metric],r['status'])
