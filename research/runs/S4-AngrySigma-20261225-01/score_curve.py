"""Audit QDUEL-01 plus completed S4-Q42 trials. Never extrapolate missing points."""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[2]))
from evaluation.translation_metrics import evaluate, read
from evaluation.statistical_tests import ChapterSamples
from translation.curve import checked_score
from translation.fit import FRACTIONS, load, manifest, sha

EXPECTED_CONTROL = 'f84c05226743b3b655ffe132b357ed24d03f5d830c868fa93df5ee388e566a83'


def verify(directory, pct, plan, published):
    name = 'QDUEL-01' if pct == 100 else f'S4-Q42-{pct}'
    required = {'config.json','tokens.json','loss.csv','base.csv','tuned.csv','metrics.json',
                'fit/adapter_model.safetensors','fit/adapter_config.json'}
    verified = {}
    for line in (directory/'SHA256SUMS').read_text().splitlines():
        digest, rel = line.split(maxsplit=1)
        file = (directory/rel).resolve()
        if rel in verified or not file.is_relative_to(directory.resolve()) or not file.stat().st_size:
            raise ValueError(f'{name} invalid inventory')
        with file.open('rb') as f:
            if hashlib.file_digest(f,'sha256').hexdigest() != digest:
                raise ValueError(f'{name} {rel} mismatch')
        verified[rel] = digest
    if not required.issubset(verified):
        raise ValueError(f'{name} incomplete artifacts')
    if published:
        source = HERE.parent/'QDUEL-01' if pct == 100 else HERE
        expected = {}
        for line in (source/'artifacts.sha256').read_text().splitlines():
            digest, key = line.split()
            if key.startswith(name+'/'):
                expected[key.split('/',1)[1]] = digest
        if verified != expected:
            raise ValueError(f'{name} published archive mismatch')
    cfg = json.loads((directory/'config.json').read_text())
    reference = json.loads((HERE.parent/'QDUEL-01/configs.json').read_text())['QDUEL-01']
    runner = HERE.parent/'QDUEL-01/replay/baseline.py' if pct==100 else HERE/'fit.py'
    if (cfg['args'] != dict(reference['args'],run=name,pct=pct) or cfg['subset'] != plan[str(pct)]
            or cfg['script'] != sha(runner.read_bytes())
            or any(cfg[k]!=reference[k] for k in ('dev','train','rank','alpha','dropout','targets','quant'))):
        raise ValueError(f'{name} recipe mismatch')
    n=plan[str(pct)]['n']
    warm=max(1, round(.05*n))
    if pct==100:
        if cfg.pop('schedule')!='24 warmup then cosine to 10%':
            raise ValueError('Unexpected original schedule')
    elif cfg.pop('schedule')!='5% warmup then cosine to 10%' or cfg.pop('warmup_steps')!=warm:
        raise ValueError(f'{name} warmup mismatch')
    with (directory/'loss.csv').open() as f:
        steps=list(csv.DictReader(f))
    if len(steps)!=n:
        raise ValueError(f'{name} incomplete log')
    for i,step in enumerate(steps):
        scale=(i+1)/warm if i<warm else .55+.45*math.cos(math.pi*(i+1-warm)/(n-warm))
        if (int(step['epoch'])!=0 or int(step['step'])!=i or not math.isfinite(float(step['loss']))
                or not math.isclose(float(step['lr']),scale*cfg['args']['lr'],rel_tol=1e-10)):
            raise ValueError(f'{name} invalid training step {i}')
    # Only checked, fraction-dependent fields are omitted for cross-run equality.
    del cfg['script'],cfg['subset'],cfg['args']['run'],cfg['args']['pct']
    return cfg, verified['fit/adapter_model.safetensors']


def area(series):
    """Trapezoid rule over nominal percentages, for scalars or paired draws."""
    if set(series) != set(FRACTIONS):
        raise ValueError('All five fractions required')
    return sum((series[a]+series[b])*(b-a)/180 for a,b in zip(FRACTIONS,FRACTIONS[1:]))


def summarize(full, fits, published=False):
    train, dev = load()
    plan = manifest(train,42)
    if plan != json.loads((HERE/'subsets.json').read_text()):
        raise ValueError('Unexpected split')
    index = {r['id']:r for r in dev}
    refs,groups = [r['en'] for r in dev],[r['chapter'] for r in dev]
    samples=ChapterSamples(groups, seed=42, draws=10000)
    points, scores = {}, {}
    for pct in reversed(FRACTIONS):
        directory = full if pct==100 else fits/f'S4-Q42-{pct}'
        if pct!=100 and not (directory/'SHA256SUMS').is_file():
            continue
        cfg, adapter = verify(directory,pct,plan,published)
        if pct==100:
            common=cfg
        if cfg!=common:
            raise ValueError(f'{pct}% environment or configuration differs')
        log=json.loads((directory/'metrics.json').read_text())
        if any(log[s]['n']!=98 for s in ('base','tuned')):
            raise ValueError('Incomplete evaluation')
        base,digest=checked_score(directory,'base',index,log['base'])
        tuned,_=checked_score(directory,'tuned',index,log['tuned'])
        if digest!=EXPECTED_CONTROL:
            raise ValueError('Untuned prediction mismatch')
        def texts(system):
            return [system[r['id']]['prediction'] for r in dev]

        details = {}
        for stage in ('base','tuned'):
            system=read(directory/(stage+'.csv'),index)
            metrics, flags, _=evaluate(dev,system)
            if (metrics['flags'] != log[stage]['flags'] or any(
                    not abs(metrics[k]-log[stage][k])<1e-8 for k in ('chrF','chrFpp','BLEU'))):
                raise ValueError(f'{pct}% {stage} metrics mismatch')
            details[stage]={k:metrics[k] for k in ('n','chrF','chrFpp','BLEU','flags')}
            details[stage]['flagged']=sum(bool(v) for v in flags.values())
            if stage=='base' and pct==100:
                control=samples.scores(texts(system),[refs])
            if stage=='tuned':
                scores[pct]=samples.scores(texts(system),[refs])
        paired=samples.summarize(scores[pct]-control)
        if abs(paired['delta_chrF']-(tuned-base))>1e-8:
            raise ValueError('Invalid paired difference')
        points[pct]=dict(base=base,tuned=tuned,gain=tuned-base,paired=paired,
                         subset=plan[str(pct)],adapter_sha256=adapter,seconds=log['seconds'],
                         metrics=details,tokens=json.loads((directory/'tokens.json').read_text()),
                         peak_cuda_bytes=log['peak_cuda_bytes'])
    result=dict(points=dict(sorted(points.items())),missing=sorted(set(FRACTIONS)-points.keys()),
                control=EXPECTED_CONTROL)
    if not result['missing']:
        # Every size uses the same resampled chapters, including the control.
        curve=area(scores)
        result['normalized_auc_tuned']=float(curve[0])
        result['tuned_interval95']=samples.summarize(curve)['interval95']
        result['normalized_auc_gain']=float(curve[0]-control[0])
        result['gain_interval95']=samples.summarize(curve-control)['interval95']
        for a,b in zip(FRACTIONS,FRACTIONS[1:]):
            points[b]['vs_previous']=samples.summarize(scores[b]-scores[a])
    elif published:
        raise ValueError('Published archive incomplete')
    return result


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('full',type=Path)
    p.add_argument('fits',type=Path)
    p.add_argument('--published',action='store_true',help='Require all five original inventories')
    args=p.parse_args()
    print(json.dumps(summarize(args.full,args.fits,args.published),indent=2,allow_nan=False))
