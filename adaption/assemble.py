"""Verify each PDF page independently before merging the canonical records."""
from collections import Counter
from pathlib import Path
from random import Random
import json
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from pypdf import PdfReader
from dataset.generator import ROOT, DATA, read, write, entries, INSTRUCTION
from dataset.oracle import oracle, LABELS
from dataset.validate import audit, parse
from benchmark.evaluate import digest, digest_prompt

def dossiers():
    pages=PdfReader(ROOT/'dataset/synthetic_documents/forge.pdf').pages
    source=read(DATA/'forge.jsonl')
    audit(source)
    for i,(page,row) in enumerate(zip(pages,source,strict=True),1):
        text=' '.join(page.extract_text().split())
        records=entries(row['facts'],'forge',0)
        assert len(records)==7 and not any(label in text for label in LABELS)
        for record in records:
            ident,body=record.split(' | ')
            assert ident+' '+body in text,(i,ident)
        assert oracle(row['facts'])==row['answer']
        prompt=INSTRUCTION+'\n'+'\n'.join(records)
        assert prompt==row['prompt']
        yield dict(prompt=prompt,completion=json.dumps(row['answer']))

def assemble():
    rows=read(DATA/'combined.jsonl')
    pdf=list(dossiers())
    assert len(pdf)==20
    rows.extend(pdf)
    assert len(rows)==1430==len(set(r['prompt'] for r in rows))
    counts=Counter()
    ids=Counter()
    for r in rows:
        assert set(r)=={'prompt','completion'}
        a=parse(r['completion'],r['prompt'])
        assert a and not any(s in r['prompt'] for s in LABELS)
        counts[a['status']]+=1
        ids[a['affected_record']]+=1
    assert set(ids.values())=={2}
    for split in ('validation','test'):
        ev=read(DATA/(split+'.jsonl'))
        assert not ids.keys() & {x['family'] for x in ev}
        assert not {x['prompt'] for x in rows} & {x['prompt'] for x in ev}
    Random(727).shuffle(rows)
    dest=DATA/'sft.jsonl'
    write(dest,rows)
    manifest=dict(sha256=digest(dest),rows=len(rows),counts=counts,families=len(ids),
                  pdf_pages={str(i):digest_prompt(x['prompt']) for i,x in enumerate(pdf,1)})
    (ROOT/'evidence/training.json').write_text(json.dumps(manifest,indent=2))
    print(len(rows),counts,digest(dest))

if __name__=='__main__':
    assemble()
