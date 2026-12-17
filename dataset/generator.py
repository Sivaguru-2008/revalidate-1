"""Build local candidates and sealed evaluation material in separate invocations."""
import json
from pathlib import Path
from random import Random
import argparse
from .oracle import oracle, LABELS
from .counterfactuals import families

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT/'data'
INSTRUCTION = ('Revalidate this historical record under the revision. Cite decisive IDs only. '
               'Check applicability first, then conflicting limits, required documents and the reading. '
               'Return one JSON object with status, affected_record, evidence_references (array), '
               'rationale and follow_up. No work authorization.')


def entries(f, split, variant):
    test = 'unrecorded' if f['value'] is None else f"{f['value']} {f['measured_unit']}"
    cert = 'mandatory' if f['cert_required'] else 'optional'
    auth = {'revision':'revision controls', 'clarification':'clarification controls',
            'equal':'equal rank, no tie-break'}[f['authority']]
    g = {**f, 'test_result':test, 'cert_rule':cert, 'priority':auth}
    common = [
        "{spec} | Original {metric} {bound} {old} {unit}.",
        "{rev} | Revised {metric} {bound} {limit} {unit}. Matching lot certificate {cert_rule}.",
        "{notice} | Applies only to {target_asset} in {target_zone}, inspections from {start} inclusive. Filing colour {filing}.",
        "{ir} | Inspected {asset} in {zone} on {day}, lot {lot}. Prior review closed.",
        "{cert} | Material lot {cert_lot}.",
        "{test} | Test linked to {ir}, {metric} reading {test_result}.",
        "{cl} | Exact {bound} limit {other} {unit}. Authority between revised and clarification limits is {priority}."
    ]
    if split=='validation':
        common = [
            "{spec} / Archived {metric} {bound} {old} {unit}.",
            "{rev} / Replacement sets {bound} {limit} {unit} for {metric}. Lot certificate {cert_rule}.",
            "{notice} / From {start} inclusive only inspections of {target_asset} at {target_zone} are governed. Index colour {filing}.",
            "{ir} / Historical inspection of {asset} at {zone}, {day}. Batch {lot}.",
            "{cert} / Batch certified {cert_lot}.",
            "{test} / {ir} laboratory return {test_result} for {metric}.",
            "{cl} / Clarified exact {bound} {other} {unit}. Order of precedence is {priority}."
        ]
    if split=='test':
        common = [
            "{spec}   Before amendment, the {metric} had a {bound} of {old} {unit}.",
            "{rev}   Amendment fixes the {metric} {bound} at {limit} {unit}. Certificate for the same lot is {cert_rule}.",
            "{notice}   Limit this amendment to inspections on or after {start} for {target_asset} within {target_zone}. Binder {filing}.",
            "{ir}   On {day} an inspector surveyed {asset} within {zone} using lot {lot}.",
            "{cert}   Material trace gives {cert_lot} as the certified lot.",
            "{test}   Lab entry for {ir} lists {metric} as {test_result}.",
            "{cl}   Engineering sets the exact {bound} at {other} {unit}. In case of disagreement, {priority}."
        ]
    if split=='validation' and variant in (1,3,5):
        common[2]="{notice} / Register {filing}. File date 2026-12-01. Effective from {start} inclusive for tests on {target_asset} at {target_zone} only."
        common[3]="{ir} / Filed 2026-11-30. Inspection date {day} for {asset} at {zone}. Lot {lot}."
        common[6]="{cl} / Exact {bound} {other} {unit}. Dispute clause reads '{priority}'."
    if split=='test' and variant in (0,2,5):
        common[2]="{notice}   Archive date 2026-10-21, folder {filing}. For inspections of {target_asset} within {target_zone} only, effective {start} inclusive."
        common[3]="{ir}   Copied on 2026-10-20 from a site check dated {day}. Item {asset} within {zone}. Lot {lot}."
        common[5]="{test}   Withdrawn transcription, 50 {unit}. Sole valid {metric} result for {ir} is {test_result}."
    if split in ('validation','test') and variant in (1,2,4):
        authority={'revision':'the amendment overrides the engineering note',
                   'clarification':'the engineering note overrides the amendment',
                   'equal':'both limits are binding with no priority'}[f['authority']]
        common[6]=("{cl} / Engineering note fixes the exact {bound} at {other} {unit}. By contract "+authority+".")
    if split=='train' and variant%2:
        common[1]="{rev} | New {bound} for {metric} is {limit} {unit}. Same-lot certificate {cert_rule}."
        common[2]="{notice} | Only {target_asset} in {target_zone}, inspection date >= {start}. File {filing}."
        common[3]="{ir} | Record dated {day} covers {asset} in {zone}, lot {lot}."
        common[5]="{test} | Measured {test_result} for {ir} ({metric})."
    return [s.format(**g) for s in common]


def build(split, blocks):
    out = []
    for category, goal, pair, v in families(split,blocks):
        statuses=[]
        for f in pair:
            items=entries(f, split, v)
            if split!='forge':
                Random(314+v).shuffle(items)
            prompt=INSTRUCTION+'\n'+'\n'.join(items)
            answer=oracle(f)
            statuses.append('SIMOC'[LABELS.index(answer['status'])])
            out.append(dict(family=f['ir'], category=category, prompt=prompt,
                            answer=answer, facts=f))
        assert sorted(goal)==sorted(statuses), (goal,statuses)
    Random(126).shuffle(out)
    return out


def read(path):
    return [json.loads(x) for x in Path(path).read_text(encoding='utf-8').splitlines()]


def write(path, rows):
    content=''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows)
    Path(path).write_text(content,encoding='utf-8',newline='\n')


def generate(split, blocks):
    if split in ('validation','test') and (ROOT/'evidence/freeze.json').exists():
        raise RuntimeError('Evaluation inputs frozen')
    rows=build(split,blocks)
    if split=='train':
        write(DATA/'train.jsonl', [dict(prompt=x['prompt'],completion=json.dumps(x['answer'])) for x in rows])
        write(DATA/'local_sources.jsonl',rows)
    else:
        write(DATA/f'{split}.jsonl',rows)
    print(split, len(rows))


if __name__=='__main__':
    ap=argparse.ArgumentParser()
    ap.add_argument('stage',choices=['pilot','scale','bench'])
    stage=ap.parse_args().stage
    if stage=='pilot':
        write(DATA/'local_pilot.jsonl',build('train',1))
        generate('forge',1)
    elif stage=='scale':
        generate('train',60)
    else:
        generate('validation',5)
        generate('test',10)
