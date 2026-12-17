"""Build training-only extensions from the audit and independently reviewed pilot facts."""
from collections import Counter
from random import Random
import json
import re
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from dataset.generator import DATA,ROOT,read,write,INSTRUCTION
from dataset.oracle import oracle,S,I,M,O,C,FOLLOW
from dataset.validate import parse

def audited_controls():
    rng=Random(7893)
    rows=read(DATA/'local_sources.jsonl')
    used=set()
    ids=iter(rng.sample(range(91000,99999),100))
    for status in (S,M,O,C,I):
        pool=[r for r in rows if r['answer']['status']==status and r['category']!='E']
        rng.shuffle(pool)
        made=0
        for r in pool:
            if r['family'] in used:
                continue
            uid=next(ids)
            used.add(r['family'])
            f=r['facts'].copy()
            for k in ['ir','test','rev','notice','spec','cert','cl']:
                f[k]=k.upper()+'-'+str(uid)
            # A new site, item, batch and document register. Preserve scope relationships.
            for k,v in [('asset',f'W{rng.randrange(10,99)}'),('zone',rng.choice(['Vault','Quay','Annex'])),
                        ('lot',f'L{rng.randrange(900,999)}')]:
                match='cert_lot' if k=='lot' else 'target_'+k
                if f[match]==f[k]:
                    f[match]=v
                f[k]=v
            if made%2==0:
                f['old']=f['limit']
            for colour in rng.sample(['green','yellow','grey','red','linen','mint','slate','sand'],2):
                f['filing']=colour
                answer=oracle(f)
                assert answer['status']==status
                result='not given' if f['value'] is None else f"{f['value']} {f['measured_unit']}"
                policy={'revision':'revised text wins','clarification':'clarification wins',
                        'equal':'equal authority with no priority'}[f['authority']]
                prompt=INSTRUCTION+'\n'+(
                   "{ir} records {asset} at {zone}, lot {lot}, inspected {day}. "
                   "{test} gives the {metric} as "+result+". Material certificate {cert} covers {cert_lot}.\n"
                   "Notice {notice} concerns only {target_asset} at {target_zone} from {start} inclusive. "
                   "The archive tab is "+colour+". {spec} set a {bound} of {old} {unit}. "
                   "Revision {rev} sets a {bound} of {limit} {unit}. A same-lot certificate is "+
                   ('required' if f['cert_required'] else 'optional')+". "
                   "Clarification {cl} gives an exact {bound} of {other} {unit}. In disputes, "+policy+".").format(**f)
                yield dict(prompt=prompt,completion=json.dumps(answer))
            made+=1
            if made==20:
                break
        assert made==20


def invent():
    if not (ROOT/'private/invent.jsonl').is_file():
        yield from read(DATA/'invent_reviewed.jsonl')
        return
    rows=read(ROOT/'private/invent.jsonl')
    assert len(rows)==32
    # The generated prompt sometimes requested different key names. Replace that
    # instruction and manually adjudicate against the actual evidence, before SFT.
    def pair(index,ir,ref,source,edit,decisions):
        p=rows[index]['enhanced_prompt'].split('Output a JSON')[0].strip()
        assert ir in p and p.count(source)==1
        for text,(label,why) in zip([p,p.replace(source,edit)],decisions):
            prompt='Fictional file. '+INSTRUCTION+'\n'+text
            answer=dict(status=label,affected_record=ir,evidence_references=ref,rationale=why,follow_up=FOLLOW[label])
            yield dict(prompt=prompt,completion=json.dumps(answer))
    yield from pair(7,'IR-771',['FT-112'],'0.62','0.58',
            [(S,'The June test is governed by the May revision and 0.62 meets 0.60.'),
             (I,'The June test gives 0.58 below the applicable 0.60 minimum.')])
    yield from pair(19,'IR-7731',['IL-22'],'Service Closet','Storage Cabinet',
            [(O,'The service closet is outside the high-traffic corridor scope.'),
             (O,'The storage cabinet is outside the high-traffic corridor scope.')])
    yield from pair(8,'IR-303',['CT-99'],'recording 31 MPa',
                     'recording 31 MPa for a pour dated 2023-01-13 at 28 days',
            [(M,'The pour date needed to establish applicability is absent.'),
             (I,'The January 13 pour is covered and the 28-day result of 31 MPa falls below 32 MPa.')])
    yield from pair(26,'IR-2209',['IL-40','MC-99','IN-02'],'torn in 3 locations',
                     'intact 6-mil foil facing',
            [(I,'The torn barrier invalidates the R-8 certification under the explicit priority rule.'),
             (S,'Installation is in scope, with R-8 certified and intact 6-mil foil documented.')])
    yield from pair(4,'IR-552',['UT-209'],'6.3mm','6.5mm',
            [(I,'After the revision, the measured 6.3 mm falls short of 6.5 mm despite the previous pass.'),
             (S,'The August test meets the applicable 6.5 mm minimum exactly.')])


def combine(extras):
    rows=read(DATA/'train.jsonl')+extras
    assert len(set(r['prompt'] for r in rows))==len(rows)
    counts=Counter()
    for r in rows:
        answer=parse(r['completion'],r['prompt'])
        assert answer,r
        counts[answer['status']]+=1
        assert not re.search(r'\bIR-[3-6][0-9]{4}\b',r['prompt'])
    Random(125).shuffle(rows)
    print(len(rows),counts)
    write(DATA/'combined.jsonl',rows)


if __name__=='__main__':
    examples=list(invent())
    write(DATA/'invent_reviewed.jsonl',examples)
    combine(list(audited_controls())+examples)
