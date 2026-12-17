"""Recover the 20 canonical instruction pairs from the Adaption JSONL export.
This is a post-upload reconciliation. Never rewrite the file submitted for SFT.
"""
from collections import Counter
from html import unescape
import json,re,sys
from pathlib import Path
from random import Random
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from benchmark.evaluate import digest,digest_prompt
from dataset.generator import ROOT,DATA,entries,INSTRUCTION,read,write
from dataset.oracle import oracle
from dataset.validate import parse

def reconcile(path):
    source=read(DATA/'forge.jsonl')
    exported=read(path)
    verified={}
    report=[]
    generated=[]
    stats=Counter()
    for i,x in enumerate(exported):
        expanded=x['expand_row_source']=='similar'
        group='expand' if expanded else 'forge'
        stats[group]+=1
        text=' '.join(unescape(re.sub(r'</?[a-zA-Z][^>]*>',' ',x['key_value'] or x['table'])).split())
        raw=x['enhanced_completion']
        strict=parse(raw,text)
        # For diagnosis only. Fenced responses remain invalid in all reported strict scores.
        fenced=raw.strip().startswith('```')
        try:
            obj=json.loads(re.sub(r'^```json\s*|\s*```$','',raw.strip()))
            label=obj.get('status')
        except (ValueError,AttributeError):
            label=None
        stats[group+'_strict']+=bool(strict)
        stats[group+'_fenced']+=fenced
        item=dict(index=i,source=group,strict=bool(strict),fenced=fenced,diagnostic_status=label,
                  checklist=[x['checklist_total_score'],x['checklist_max_score']])
        if not expanded:
            p=int(re.fullmatch(r'FILE (\d+)/20',x['text'])[1])
            assert 1<=p<=20 and p not in verified
            src=source[p-1]
            records=[]
            for record in entries(src['facts'],'forge',0):
                ident,body=record.split(' | ')
                # Both layouts carry identical document strings, but table order differs.
                a,b=text.index(ident),text.index(body)
                records.append(text[a:a+len(ident)]+' | '+text[b:b+len(body)])
            prompt=INSTRUCTION+'\n'+'\n'.join(records)
            target=oracle(src['facts'])
            assert prompt==src['prompt'] and target==src['answer']
            correct=label==target['status']
            item.update(page=p,record=src['family'],gold=target['status'],agrees=correct,
                        prompt_sha256=digest_prompt(prompt))
            stats['forge_label_agreement_including_fenced']+=correct
            stats['forge_strict_correct']+=bool(correct and strict)
            stats['forge_strict_correct_exact_refs']+=bool(correct and strict and
                set(strict['evidence_references'])==set(target['evidence_references']))
            # Use only confirmed statuses. Canonicalize evidence, explanation and action.
            if correct and strict:
                target['status']=strict['status']
            verified[p]=dict(prompt=prompt,completion=json.dumps(target))
        report.append(item)
        generated.append(dict(index=i,source=group,raw=raw,source_text=text))
    assert len(verified)==stats['forge']==stats['expand']==20
    rows=read(DATA/'combined.jsonl')+[verified[k] for k in sorted(verified)]
    Random(727).shuffle(rows)
    assert rows==read(DATA/'sft.jsonl')
    stats['reconciled_sft_rows']=len(rows)
    write(ROOT/'private/reconciled.jsonl',rows)
    assert digest(ROOT/'private/reconciled.jsonl')==digest(DATA/'sft.jsonl')
    # Store public evidence for the fictional PDF only. Exclude internal reasoning fields.
    write(ROOT/'evidence/forge_output.jsonl',[r for r in generated if r['source']=='forge'])
    summary=dict(export_sha256=digest(path),sft_sha256=digest(DATA/'sft.jsonl'),stats=stats,rows=report)
    (ROOT/'evidence/forge_audit.json').write_text(json.dumps(summary,indent=2))
    print(stats)

if __name__=='__main__':
    reconcile(ROOT/'private/forge.jsonl')
