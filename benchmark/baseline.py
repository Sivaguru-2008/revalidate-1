"""B1 uses only public document text. No access to the oracle or hidden case facts."""
import re
import json
from decimal import Decimal
from dataset.oracle import S,I,M,O,C,FOLLOW


def rules(prompt):
    docs={}
    for line in prompt.splitlines():
        m=re.match(r'([A-Z]+)-(\d+)\s+(.+)',line)
        if m:
            docs[m[1]]=(m[1]+'-'+m[2],m[3])
    def body(k):
        return docs[k][1]
    def answer(label,reason,*refs):
        return json.dumps(dict(status=label,affected_record=docs['IR'][0],
            evidence_references=[docs[k][0] for k in refs],rationale=reason,follow_up=FOLLOW[label]))
    def find(k,p):
        return re.findall(p,body(k))
    try:
        for field in [r'\b[A-Z]\d{2}\b', r'(?:within|at|in) ([A-Z][a-z]+)\b']:
            if find('NOTICE',field)[0]!=find('IR',field)[0]:
                return answer(O,'Item or site differs from the notice.','NOTICE','IR')
        if find('NOTICE',r'\d{4}-\d\d-\d\d')[-1]>find('IR',r'\d{4}-\d\d-\d\d')[-1]:
            return answer(O,'The record predates applicability.','NOTICE','IR')
        bound=r'(minimum|maximum)(?: at)? (\d+) (\w+)'
        op,num,u=find('REV',bound)[0]
        alt=find('CL',bound)[0][1]
        if num!=alt and re.search('equal rank|no priority',body('CL')):
            return answer(C,'Two exact limits disagree without precedence.','REV','CL')
        refs=['REV','TEST']
        if re.search('clarification controls|note overrides',body('CL')):
            num=alt
            refs.append('CL')
        if 'mandatory' in body('REV'):
            if find('IR',r'\bL\d+')[0]!=find('CERT',r'\bL\d+')[0]:
                return answer(M,'Required lot certificate is missing.','REV','IR','CERT')
            refs.append('CERT')
        reading=find('TEST',r'(\d+(?:\.\d+)?) (kPa|MPa|mm|cm|N|kN)\b')
        if not reading or 'unrecorded' in body('TEST'):
            return answer(M,'Test reading absent.','REV','TEST')
        val,vu=reading[-1]
        scale={'MPa':1000,'kPa':1,'mm':1,'cm':10,'N':1,'kN':1000}
        x=Decimal(val)*scale[vu]/scale[u]
        ok=x>=int(num) if op=='minimum' else x<=int(num)
        return answer(S if ok else I,f'Reading {x} {u} against {op} {num} {u}.',*refs)
    except (IndexError,KeyError,ValueError):
        return ''


def messages(prompt,mode,examples):
    from dataset.generator import ROOT
    system=(ROOT/'adaption/blueprint.txt').read_text().strip()
    system+=('\nOutput one compact JSON object, no markdown. Use exactly the keys status, affected_record '
             '(IR identifier only), evidence_references (array of decisive document identifiers only), '
             'rationale (one sentence under 25 words), follow_up (one short action). No copied document text.')
    turns=[dict(role='system',content=system)]
    if mode=='B3':
        turns[0]['content']+=(' Compare inspection date inclusively. Resolve named precedence before comparing limits.'
             ' Normalize units. Cite notice and IR for scope, revision and clarification for conflicts, '
             'revision with IR and certificate for missing lot proof, revision and test for missing reading. '
             'For numerical decisions include revision and test, plus any controlling clarification and mandatory certificate.')
        for x in examples:
            turns.extend([dict(role='user',content=x['prompt']),dict(role='assistant',content=x['completion'])])
    turns.append(dict(role='user',content=prompt))
    return turns


def demonstrations():
    from dataset.generator import read, DATA
    examples=read(DATA/'train.jsonl')
    return [next(r for r in examples if json.loads(r['completion'])['status']==s)
            for s in [O,C,M,I,S]]
