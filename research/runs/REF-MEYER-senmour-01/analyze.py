"""Recompute the aggregate table from private prediction folders, without emitting texts."""
import hashlib
import json
from pathlib import Path
import statistics
import sys
import numpy as np
from evaluation.translation_metrics import read, score
from evaluation.statistical_tests import ChapterSamples
from translation.fit import load

sys.path.insert(0,str(Path('research/runs/Meyer-Op26/replay').resolve()))
import relations


def analyze(root, task):
    _,dev = load()
    index = {r['id']:r for r in dev}
    assert len(index)==98
    samples = ChapterSamples([r['chapter'] for r in dev])
    if task=='REF-MEYER':
        runs=[('ref',x) for x in ('meyer','ref','shuffled')]
        contrasts=[('ref','meyer'),('shuffled','meyer'),('ref','shuffled')]
    else:
        seeds=[7,42,123] if task=='FT-SEEDS' else [42]
        size=4 if task=='FT-SEEDS' else 8
        runs=[(f'q{size}-{s}',arm) for s in seeds for arm in ('base','tuned')]
        contrasts=[(f'tuned-{s}',f'base-{s}') for s in seeds]
    scores,matched,metrics,files={},{},{},{}
    for directory,arm in runs:
        folder=root/directory
        key=arm if task=='REF-MEYER' else arm+'-'+directory.split('-')[1]
        system=read(folder/(arm+'.csv'),index)
        values=json.loads((folder/(arm+'.json')).read_text())
        actual=score(dev,system)
        for k in ('n','chapters','chrF','chrFpp','BLEU'):
            assert abs(actual[k]-values[k])<1e-8,(key,k)
        assert values['empty']==sum(not x['prediction'] for x in system.values())
        assert values['capped']==sum(x['hit_limit']=='True' for x in system.values())
        if task=='REF-MEYER':
            assert values['extra_steps']==(0 if arm=='meyer' else 64)
        elif arm=='tuned':
            assert values['steps']==484
        counts,per=relations.evaluate(dev,system)
        matched[key]={(r['id'],tuple(slot)) for r in per for slot in r['matched']}
        values['relations']=counts
        metrics[key]=values
        scores[key]=samples.scores([system[i]['prediction'] for i in index],[[r['en'] for r in dev]])
        assert abs(scores[key][0]-actual['chrF'])<1e-8
        for p in (folder/(arm+'.csv'),folder/(arm+'.json'),folder/'environment.txt'):
            files[str(p.relative_to(root))]=hashlib.sha256(p.read_bytes()).hexdigest()
    changes={}
    for new,old in contrasts:
        delta=samples.summarize(scores[new]-scores[old])
        delta.update(new_matches=len(matched[new]-matched[old]),lost_matches=len(matched[old]-matched[new]))
        changes[new+' minus '+old]=delta
    result=dict(metrics=metrics,changes=changes,sha256=files)
    if task=='FT-SEEDS':
        trials={arm:np.stack([scores[f'{arm}-{s}'] for s in seeds]) for arm in ('base','tuned')}
        trials['gain']=trials['tuned']-trials['base']
        result['seeds']={k:dict(mean=float(v[:,0].mean()),sd=statistics.stdev(v[:,0])) for k,v in trials.items()}
        result['mean_gain_chapters']=samples.summarize(trials['gain'].mean(axis=0))
    return result


if __name__=='__main__':
    print(json.dumps(analyze(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=False,indent=2,allow_nan=False))
