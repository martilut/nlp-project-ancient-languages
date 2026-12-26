"""Reconcile flag definitions and sensitivity using authenticated paired archives."""
from inputs import *
audit=legacy()
legacy_alerts=[{int(k) for k in s['alerts']} for s in audit['systems']]
def repeated(s,t):
    return {g for g,v in Counter(grams(tokens(s),4)).items() if v>=t}
def sets(a,b):
    return dict(both=len(a&b),first_only=len(a-b),second_only=len(b-a),neither=98-len(a|b))
registry={x['id']:x for x in json.loads((repo/'docs/experiments.json').read_text())}
def describe(x):
    return dict(n=len(x),median_source=float(np.median([len(tokens(refs[i]['de'])) for i in x])) if x else None)
results={}
allalerts={}
caps=set()
raw={}
for label,records in systems().items():
    alerts={}
    for i,r in records.items():
        p=r['prediction']
        f=flags(refs[i]['de'],p)
        if r['hit_limit'].lower() in ('true','1'):
            f.append('hit_limit')
            caps.add(i)
        if len(tokens(p))*2<len(tokens(refs[i]['en'])):
            f.append('under_half_reference')
        alerts[i]=f
    c4={i for i,f in alerts.items() if set(f)-{'under_half_reference'}}
    assert len(c4)==registry[label]['flagged']
    anyflag={i for i,f in alerts.items() if f}
    allalerts[label]=anyflag
    raw[label]={i:f for i,f in alerts.items() if f}
    repetitions={}
    for t in (3,4,5):
        a,b,both=set(),set(),set()
        for i,r in records.items():
            x,y=repeated(r['prediction'],t),repeated(refs[i]['en'],t)
            if x:a.add(i)
            if y:b.add(i)
            if x&y:both.add(i)
            if t==4:assert bool(x)==('repetition' in alerts[i])
        repetitions[str(t)]=dict(coflagged=sets(a,b),same_repeated_phrase=len(both))
    max4=max(max(Counter(grams(tokens(r['prediction']),4)).values(),default=0) for r in records.values())
    results[label]=dict(max4=max4,c4=len(c4),expanded=describe(anyflag),reasons=Counter(y for f in alerts.values() for y in f),
                        repetitions=repetitions,versus_dev02_union=sets(anyflag,set.union(*legacy_alerts)))
tuned={k:v for k,v in allalerts.items() if not k.endswith('-base')}
changes={k:sets(allalerts[k+'-base'],v) for k,v in tuned.items()}
agreement={a+' vs '+b:sets(tuned[a],tuned[b]) for a in tuned for b in tuned if a<b}
save('private_alerts.json',raw)
finish(dev02_overlap=sets(*legacy_alerts),reference_flags=Counter(x for f in audit['reference_flags'].values() for x in f),
       alerts=results,paired_base_then_tuned=changes,tuned_pairs=agreement,
       tuned_union=describe(set.union(*tuned.values())),tuned_intersection=describe(set.intersection(*tuned.values())),
       unique_cap_ids=len(caps),tuned_alert_multiplicity=Counter(sum(i in a for a in tuned.values()) for i in ids))
