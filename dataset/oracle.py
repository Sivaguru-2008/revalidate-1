"""Pure reference implementation. No language model, text matching or category input."""
from datetime import date
from decimal import Decimal

LABELS = S, I, M, O, C = (
    'EVIDENCE_SUFFICIENT', 'EVIDENCE_INSUFFICIENT', 'ADDITIONAL_EVIDENCE_REQUIRED',
    'OUT_OF_SCOPE', 'CONFLICT_REQUIRES_REVIEW')
UNITS = {'mm':('length',1), 'cm':('length',10), 'kPa':('stress',1),
         'MPa':('stress',1000), 'N':('force',1), 'kN':('force',1000)}
FOLLOW = {S:'Retain the record for qualified review.', I:'Request qualified engineering review of the deviation.',
          M:'Obtain the missing or corrected evidence for human review.',
          O:'Route the record to the applicable specification owner.',
          C:'Ask the responsible engineer to resolve document precedence.'}


def oracle(f):
    def result(status, reason, *refs):
        return dict(status=status, affected_record=f['ir'], evidence_references=list(refs),
                    rationale=reason, follow_up=FOLLOW[status])

    scope = (f['notice'], f['ir'])
    for field in ('asset', 'zone'):
        if f[field] != f['target_'+field]:
            return result(O, f"{f[field]} is outside the stated {field} {f['target_'+field]}.", *scope)
    if date.fromisoformat(f['day']) < date.fromisoformat(f['start']):
        return result(O, f"Inspection {f['day']} predates {f['start']}.", *scope)
    rule = [f['rev'], f['cl']]
    if f['authority'] == 'equal' and f['limit'] != f['other']:
        return result(C, f"Equal authorities prescribe incompatible exact limits of {f['limit']} and {f['other']} {f['unit']}.", *rule)
    limit = f['other'] if f['authority']=='clarification' else f['limit']
    if f['cert_required'] and f['cert_lot'] != f['lot']:
        return result(M, f"No matching certificate for {f['lot']} is supplied.", f['rev'], f['ir'], f['cert'])
    if f['value'] is None:
        return result(M, 'The required test reading is absent.', f['rev'], f['test'])
    dimension, scale = UNITS[f['unit']]
    dim, factor = UNITS[f['measured_unit']]
    if dim != dimension:
        return result(M, 'The test lacks a dimensionally compatible reading.', f['rev'], f['test'])
    measured = Decimal(f['value']) * factor / scale
    ok = measured >= limit if f['bound']=='minimum' else measured <= limit
    refs = [f['rev'], f['test']]
    if f['authority']=='clarification':
        refs.append(f['cl'])
    if f['cert_required']:
        refs.append(f['cert'])
    return result(S if ok else I, f"{measured} {f['unit']} {'meets' if ok else 'fails'} the {f['bound']} of {limit} {f['unit']}.", *refs)
