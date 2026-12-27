"""B2 public consistency checks and paired phrase diagnostics on independent archives."""
from inputs import *
from difflib import SequenceMatcher
base=runs/'B2-AngrySigma-20261223-01'
for line in (base/'SHA256SUMS').read_text().splitlines():
    digest,name=line.split()
    assert sha((base/name).read_bytes())==digest
pilot={950,951,957,961,1237,1241,1247,1252,1428,1446,1453,1457}
sources=[dict(id=r['id'],source=r['de'],pilot=r['id'] in pilot) for r in dev]
digest=sha(json.dumps(sources,ensure_ascii=False).encode())
assert digest=='f6f114a357685ce5215194cb3759453a7cf3bbb5416106edc13a2ed89eed432b'
checks=list(csv.DictReader((base/'source-checks.csv').open()))
assert len({r['id'] for r in checks})==len(checks)==24
for r in checks:
    assert refs[int(r['id'])]['chapter'].startswith(r['weapon']+'_')
    assert all(r[k]=='1' for k in ('paired','original','edited','stable_detail'))
    assert all(r[k]=='0' for k in ('reverted','unchanged_text'))
assert Counter((x['weapon'],x['category']) for x in checks)=={(w,c):n for w in ['Sword','Dusack','Rapier'] for c,n in [('side',3),('target',3),('detail',2)]}
table=list(csv.DictReader((base/'aggregate.csv').open()))
registry={x['id']:x for x in json.loads((repo/'docs/experiments.json').read_text())}
labels={'opus':'OPUS-MT','wmt':'WMT19','glm':'GLM 5.3 Flash','glm-retry':'GLM 5.3 Flash (selective retries)'}
reported={'opus':{1038,1425,1434,1445,1448},'wmt':{1458},'glm':{956,1236,1423,1440,954,1442,1456},'glm-retry':{954,1442,1456}}
samples={'Pilot':pilot,'New passages':set(ids)-pilot,'Unsplit':set(ids)-{1038,1217,1427},'All development':set(ids)}
for g in set(groups)|{'Sword','Dusack','Rapier'}:
    samples[g]={r['id'] for r in dev if r['chapter']==g or r['chapter'].startswith(g+'_')}
for system,label in labels.items():
    by={r['sample']:r for r in table if r['system']==label}
    assert set(by)==set(samples)
    for k,s in samples.items():
        assert int(by[k]['n'])==len(s)
        assert int(by[k]['limits'])==len(s&reported[system])
    for f in ('n','limits','flagged'):
        for parts in (['Pilot','New passages'],['Sword','Dusack','Rapier'],set(groups)):
            assert sum(int(by[k][f]) for k in parts)==int(by['All development'][f])
    for k in ('n','flagged','chrF','chrFpp','BLEU'):
        assert float(by['All development'][k])==round(registry[base.name+'-'+system][k],3)
assert len(table)==56
# Compare saved output vs its own aligned reference. Determine whether each
# matched English run is also attested in one row of the actual training bank.
ordered=sorted(train,key=lambda r:sha(f"42:{r['id']}".encode()))
manifest=json.loads((runs/'S4-AngrySigma-20261225-01/subsets.json').read_text())
bank={}
for pct,m in manifest.items():
    sub=ordered[:m['n']]
    assert sha(json.dumps([r['id'] for r in sub]).encode())==m['sha256']
    bank[pct]={g for r in sub for g in grams(strict(r['en']),8)}
out={}
private_log={}
for name,archive in systems().items():
    pct=name.split('-')[2] if name.startswith('S4') else '100'
    rows={}
    for i,r in archive.items():
        a,b=map(strict,[r['prediction'],refs[i]['en']])
        n=SequenceMatcher(None,a,b,autojunk=False).find_longest_match().size
        shared=set(grams(a,8))&set(grams(b,8))
        assert bool(shared)==(n>=8)
        rows[i]=dict(n=n,any_bank=bool(shared&bank[pct]),any_outside=bool(shared-bank[pct]),whole=a==b)
    private_log[name]=rows
    out[name]=dict(maximum=max(x['n'] for x in rows.values()),whole=sum(x['whole'] for x in rows.values()),
                   thresholds={str(t):sum(x['n']>=t for x in rows.values()) for t in (6,8,10,12,15,20)},
                   share8_any_in_paired_bank=sum(x['any_bank'] for x in rows.values()),
                   share8_only_outside_paired_bank=sum(x['any_outside'] and not x['any_bank'] for x in rows.values()),
                   share8_any_outside_paired_bank=sum(x['any_outside'] for x in rows.values()),
                   share8_after_source_overlap_exclusion=sum(x['n']>=8 and i not in o8 for i,x in rows.items()))
save('private_windows.json',private_log)
finish(source_manifest_sha256=digest,verified_b2_summary_rows=len(table),paired_records=len(checks),
       initial_failure_intersection_with_checks=len(reported['glm']&{int(x['id']) for x in checks}),
       archive_overlap=out)
