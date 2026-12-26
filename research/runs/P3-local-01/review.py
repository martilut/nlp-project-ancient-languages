"""Private annotation templates and conservative sense holdouts."""
import sys
import json
from pathlib import Path
from study import words, occurrences, dump, digest, HERE

FIELDS = 'actor action target side direction edge footwork timing quantity condition negation intention evidence'.split()


def partition(rows, family, sense):
    # Hold out the entire witness group, including passages with multiple senses.
    relevant=[r for r in rows if r['family']==family]
    if not relevant or not sense or any(not r['sense'] or not r['group'] or
                                     r['adjudicated'] is not True for r in relevant):
        raise ValueError('Adjudicate every occurrence and assign witness groups first')
    by_id = {}
    for row in rows:
        group = row.get('group')
        if group and by_id.setdefault(row['id'], group) != group:
            raise ValueError('Conflicting witness groups for a passage')
    groups={r['group'] for r in relevant if r['sense']==sense}
    held={r['id'] for r in relevant if r['group'] in groups}
    keep={r['id'] for r in relevant}-held
    if not held or not keep:
        raise ValueError('No contrast')
    return dict(train=sorted(keep),held=sorted(held))


def main(folder,args):
    root=folder.parent
    key=folder/'sense_labels.json'
    data=root/'meyer-train.jsonl'
    if digest(data)!=(HERE/'inputs.sha256').read_text().split()[0]:
        raise ValueError('Wrong training split')
    corpus=[json.loads(line) for line in data.read_text().splitlines()]
    labels=[dict(id=r['id'],family=k,position=i,form=words(r['de'])[i],sense=None,
                 group=None,adjudicated=False,evidence=None)
            for r in corpus for i,k in occurrences(words(r['de']))]
    if args:
        records=json.loads(key.read_text())
        def keys(rows):
            return [(r['id'],r['family'],r['position'],r['form']) for r in rows]
        if keys(labels)!=keys(records):
            raise ValueError('Changed occurrence list')
        split=partition(records,*args)
        dump(folder/'reviewed_split.json',dict(family=args[0],sense=args[1],**split))
        return
    if key.exists():
        raise ValueError('Protect existing labels')
    dump(key,labels)
    frames=json.loads((folder/'frames.json').read_text())
    for r in frames:
        r['actions']=[dict.fromkeys(FIELDS)]
    dump(folder/'action_labels.json',frames)


if __name__=='__main__':
    main(Path(sys.argv[1]),sys.argv[2:])
