"""Recompute metrics on the frozen Meyer development set from private CSVs."""
import argparse
import csv
import hashlib
import json
import math
import re
from collections import Counter
from pathlib import Path
from sacrebleu.metrics import BLEU, CHRF
from scipy.stats import spearmanr
from .expert_annotation import packet
from .failure_detection import flags
from .overlap_analysis import matches
from .statistical_tests import compare

ROOT=Path(__file__).resolve().parents[1]
DEV=ROOT/'data/local/meyer-dev.jsonl'
DIGEST='f5ed761bf4e3a3ba5ff36481bf573cd3d40807624297ecca39ecbda5959e1f72'


def read(path,refs):
    """Join on ID only. Reject CSV damage before it can silently alter a score."""
    result={}
    with path.open(encoding='utf-8-sig',newline='') as f:
        reader=csv.DictReader(f,strict=True)
        try:
            fields=reader.fieldnames or []
            if not {'id','prediction'} <= set(fields) or len(fields)!=len(set(fields)):
                raise ValueError('Expected unique headers including id and prediction')
            for record in reader:
                # DictReader otherwise accepts unquoted commas and missing cells.
                if None in record or None in record.values():
                    raise ValueError(f'Wrong column count on CSV line {reader.line_num}')
                if not record['id'].strip().isdecimal():
                    raise ValueError(f'Invalid ID on CSV line {reader.line_num}')
                i=int(record['id'])
                if i in result or i not in refs:
                    raise ValueError(f'Duplicate or unknown ID at {i}')
                if record.get('chapter',refs[i]['chapter'])!=refs[i]['chapter']:
                    raise ValueError(f'Chapter mismatch at {i}')
                for key in ('hit_limit','empty_part'):
                    if key in record and record[key].lower() not in ('true','false','1','0'):
                        raise ValueError(f'Invalid {key} at {i}')
                result[i]=record
        except csv.Error as exc:
            raise ValueError(f'Malformed prediction CSV: {exc}') from exc
    if set(result)!=set(refs):
        raise ValueError('Missing IDs. Retain failures as empty predictions.')
    return result


def score(rows,system):
    preds=[system[r['id']]['prediction'] for r in rows]
    refs=[r['en'] for r in rows]
    metrics={'chrF':CHRF(),'chrFpp':CHRF(word_order=2),'BLEU':BLEU(tokenize='13a')}
    result={k:m.corpus_score(preds,[refs]).score for k,m in metrics.items()}
    result['signatures']={k:str(m.get_signature()) for k,m in metrics.items()}
    result['n']=len(rows)
    result['chapters']=len(set(r['chapter'] for r in rows))
    return result


def evaluate(rows,system):
    report=score(rows,system)
    metric=CHRF()
    split,errors,diagnostics=[],[],{}
    for r in rows:
        rec=system[r['id']]
        pred=rec['prediction']
        errors.append(100-metric.sentence_score(pred,[r['en']]).score)
        reasons=flags(r['de'],pred)
        for key in ('hit_limit','empty_part'):
            if rec.get(key,'').lower() in ('true','1'):
                reasons.append(key)
        diagnostics[r['id']]=reasons
        if rec.get('split_pct','')!='':
            f=float(rec['split_pct'])
            if not 0<=f<=100:
                raise ValueError('Bad split_pct')
            split.append(f)
    if split and len(split)!=len(rows):
        raise ValueError('Partial split_pct coverage')
    report['flags']=dict(Counter(f for v in diagnostics.values() for f in v))
    report['rho']=None
    if len(set(split))>1 and len(set(errors))>1:
        rho=float(spearmanr(split,errors).statistic)
        if math.isfinite(rho):
            report['rho']=rho
    report['excluding_overlap']={str(k):score([r for r in rows if r['id'] not in matches(k)],system)
                                for k in (8,10)}
    return report,diagnostics,errors


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('run')
    parser.add_argument('predictions',type=Path)
    parser.add_argument('--baseline',type=Path)
    parser.add_argument('--blind',action='store_true')
    args=parser.parse_args()
    if not re.fullmatch('[A-Za-z0-9_-]+',args.run):
        parser.error('Invalid run ID')
    raw=DEV.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=DIGEST:
        raise ValueError('Unexpected dev data')
    rows=[json.loads(line) for line in raw.splitlines()]
    refs={r['id']:r for r in rows}
    systems={'candidate':read(args.predictions,refs)}
    if args.baseline:
        systems['baseline']=read(args.baseline,refs)
    report={'split_sha256':DIGEST}
    private,errors={},{}
    for name,p in systems.items():
        report[name],private[name],errors[name]=evaluate(rows,p)
    if args.baseline:
        data={name:[p[r['id']]['prediction'] for r in rows] for name,p in systems.items()}
        report['paired']=compare(data['baseline'],data['candidate'],[r['en'] for r in rows],
                                 [r['chapter'] for r in rows])
        report['paired']['outcomes']=dict(Counter('win' if x<y else 'loss' if x>y else 'tie'
                                       for x,y in zip(errors['candidate'],errors['baseline'])))
    folder=DEV.parent/'evaluation'/args.run
    folder.mkdir(parents=True,exist_ok=False)
    if args.blind:
        packet(folder,rows,systems,42)
    (folder/'flags.json').write_text(json.dumps(private))
    (folder/'summary.json').write_text(json.dumps(report,indent=2,allow_nan=False))
    print(folder)


if __name__=='__main__':
    main()
