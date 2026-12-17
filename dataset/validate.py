"""Reject malformed JSON, schema errors and fabricated document IDs."""
import json
import re
from collections import Counter,defaultdict
from .generator import read, DATA, ROOT
from .oracle import LABELS, oracle

KEYS = {'status','affected_record','evidence_references','rationale','follow_up'}
ID = re.compile(r'\b[A-Z]+(?:-[A-Za-z0-9]+)+\b')


def unique(pairs):
    d = dict(pairs)
    if len(d)!=len(pairs):
        raise ValueError('Duplicate JSON key')
    return d


def parse(raw, prompt):
    if not isinstance(raw,str):
        return None
    try:
        obj = json.loads(raw,object_pairs_hook=unique)
    except (ValueError,RecursionError):
        return None
    if type(obj)!=dict or set(obj)!=KEYS:
        return None
    if any(type(obj[k])!=str or not obj[k].strip() or obj[k]!=obj[k].strip()
           for k in KEYS-{'evidence_references'}):
        return None
    if obj['status'] not in LABELS or not re.fullmatch(r'IR-\d+',obj['affected_record']):
        return None
    refs=obj['evidence_references']
    if type(refs)!=list or not refs or any(type(r)!=str or not ID.fullmatch(r) for r in refs):
        return None
    allowed=set(ID.findall(prompt))
    if len(set(refs))!=len(refs) or not set(refs)<=allowed or obj['affected_record'] not in allowed:
        return None
    if any(set(ID.findall(obj[k]))-allowed for k in ['rationale','follow_up']):
        return None
    return obj


def audit(rows):
    families=defaultdict(list)
    assert len(set(r['prompt'] for r in rows))==len(rows)
    for r in rows:
        f=r['facts']
        a=r['answer']
        assert parse(json.dumps(a),r['prompt'])==a==oracle(f)
        assert not any(label in r['prompt'] for label in LABELS)
        assert all(f[k] in r['prompt'] for k in ['spec','ir','cl','rev','notice','cert','test'])
        families[r['family']].append(f)
    for fs in families.values():
        assert len(fs)==2 and sum(fs[0][k]!=fs[1][k] for k in fs[0])==1
    labels=Counter(x['answer']['status'] for x in rows)
    assert set(labels)==set(LABELS) and len(set(labels.values()))==1
    return {'count':len(rows),'families':len(families),'labels':labels,
            'categories':Counter(r['category'] for r in rows)}


def check():
    seen=set()
    summary={}
    for split,n in [('local_sources',1200),('forge',20),('validation',100),('test',200)]:
        rows=read(DATA/f'{split}.jsonl')
        assert len(rows)==n
        ids={r['family'] for r in rows}
        assert not seen & ids
        seen.update(ids)
        summary[split]=audit(rows)
        if split=='local_sources':
            train=read(DATA/'train.jsonl')
            assert all(r['prompt']==t['prompt'] and parse(t['completion'],t['prompt'])==r['answer']
                       for r,t in zip(rows,train,strict=True))
    (ROOT/'results/audit.json').write_text(json.dumps(summary,indent=2))
    print(summary)


if __name__=='__main__':
    check()
