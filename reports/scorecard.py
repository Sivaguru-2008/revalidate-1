"""Recompute published tables from saved generations without rerunning the GPU."""
import json
from collections import defaultdict
from random import Random
from statistics import mean
from benchmark.evaluate import FREEZE,OUT,ROOT,DATA,digest_prompt,hashes,read
from benchmark.metrics import summarize
from dataset.validate import parse
from dataset.oracle import LABELS

SHORT=dict(zip(LABELS,'SIMOC'))
SHORT['INVALID']='invalid'
CATEGORIES=dict(zip('ABCDEFGH',(
    'Threshold','Applicability','Dates','Missing reading and precedence',
    'Filing change','Conflicting limits','Certificate dependency','Still sufficient')))

def percentage(x):
    return f'{100*x:.1f}%'

def interval(c):
    return ' to '.join(map(percentage,c))

def table(header,rows):
    out=['| '+' | '.join(header)+' |','|'+'---|'*len(header)]
    return '\n'.join(out+['| '+' | '.join(map(str,row))+' |' for row in rows])

def is_json(raw):
    try:
        json.loads(raw,parse_constant=lambda s: int(s))
        return True
    except (ValueError,RecursionError):
        return False

def read_run(mode,split):
    rows=read(DATA/f'{split}.jsonl')
    pred=read(OUT/f'{mode}_{split}.jsonl')
    stored=json.loads((OUT/f'{mode}_{split}.json').read_text())
    assert stored['hashes']==hashes()
    assert all(digest_prompt(x['prompt'])==p['id'] for x,p in zip(rows,pred,strict=True))
    calc=summarize(rows,pred)
    for k,v in calc.items():
        assert stored[k]==v,(mode,split,k)
    calc['syntax']=mean(is_json(p['raw']) for p in pred)
    outcomes=defaultdict(list)
    for x,p in zip(rows,pred):
        obj=parse(p['raw'],x['prompt'])
        t=obj['status'] if obj else 'INVALID'
        outcomes[x['family']].append((x['answer']['status'],t))
    calc['families']=outcomes
    return calc

def paired_delta(a,b):
    assert list(a)==list(b)
    hits=lambda pair: sum(x==y for x,y in pair)
    diffs=[(hits(a[k])-hits(b[k]))/2 for k in a]
    rng=Random(247)
    boot=sorted(mean(rng.choices(diffs,k=len(diffs))) for _ in range(5000))
    return f'{100*mean(diffs):+.1f} percentage points (paired 95% interval {100*boot[125]:+.1f} to {100*boot[4875]:+.1f})'

def build():
    assert hashes()==json.loads(FREEZE.read_text())
    modes=['B1','B2','B3']
    if (OUT/'M1_test.json').is_file():
        modes.append('M1')
    parts=['# RevalBench results','Each case is scored once. A pair scores only when both answers pass validation and both classifications are right. All records are fictional. These are independent local measurements.',
        'B1 applies hand-written rules to the visible records. B2 uses the base Qwen model with the full policy and schema. B3 adds explicit decision and citation guidance plus five training demonstrations. M1 denotes the adapted model under B2 prompting.',
        '## Validation',
        'These 100 rows were used before freezing the test. An early eight-row generation trial hit a shorter token cap. The final configuration allows 384 new tokens and requests concise output for both neural baselines.']
    for split in ['validation','test']:
        runs={m:read_run(m,split) for m in modes if split=='test' or m!='M1'}
        if split=='test':
            parts+=['## Held-out test','200 cases across 100 families. Intervals resample complete families 1,000 times.']
        parts.append(table(['Run','Accuracy','95% interval','Macro F1','Both right','Exact IDs','JSON syntax','Strict schema','Mean ms/row'],
            [[m,percentage(v['accuracy']),interval(v['accuracy_family_bootstrap_95']),
              *[percentage(v[k]) for k in ['macro_f1','pair_accuracy','exact_evidence','syntax','schema_valid']],
              f"{v['latency_ms_mean']:.3f}"] for m,v in runs.items()]))
    if 'M1' in runs:
        for ref in ['B2','B3','B1']:
            parts.append(f"M1 accuracy change against {ref} was "+paired_delta(runs['M1']['families'],runs[ref]['families'])+'.')
        parts.append('Paired intervals use 5,000 resamples of the same families across both systems. They capture case sampling variation within this generator, excluding training randomness and deployment shift.')
    parts+=['## Error costs and paired interventions',
        table(['Run','Missed insufficient','False alarm','Flip both right','Invariant both right','Median ms/row'],
          [[m,percentage(v['critical_miss_rate']),percentage(v['false_alarm_rate']),
            percentage(v['pair_by_type']['flip']),percentage(v['pair_by_type']['invariant']),
            f"{v['latency_ms_median']:.3f}"] for m,v in runs.items()]),
        'A critical miss is any failure to identify an insufficient record, including invalid output. False alarms count sufficient or out-of-scope records classified as insufficient, incomplete or conflicting. Invalid outputs count against accuracy but do not trigger that false-alarm definition.',
        'The flip and invariant subsets each contain 50 pairs. Pair accuracy measures joint correctness. Repeating a wrong answer earns zero.',
        '## Accuracy by challenge',
        table(['Category','Cases']+modes,[[c+' · '+name,sum(x['category']==c for x in read(DATA/'test.jsonl'))]+
            [percentage(v['category_accuracy'][c]) for v in runs.values()] for c,name in CATEGORIES.items()]),
        '## Per-class metrics and confusion matrices',
        'Rows give the true status. Prediction columns use '+', '.join(k+' for '+v for v,k in SHORT.items() if v!='INVALID')+'. Invalid covers every strict validation failure. Precision is zero if the class is never predicted.']
    for m,v in runs.items():
        parts+=['### '+m,table(['True','Precision','Recall','F1']+list(SHORT.values()),
            [[SHORT[s]]+[percentage(v['per_class'][s][k]) for k in ['precision','recall','f1']]+
             [v['confusion'][s][k] for k in SHORT] for s in LABELS])]
    parts+=['## Reading these results',
        'B1 solves every test case. It uses prior knowledge of the synthetic document grammar and the task rules, including which dates and readings supersede others. This is a strong alternative on these templates. Its performance under free-form documents is unknown.',
        'Exact IDs requires the same set as the oracle, irrespective of order. Extra true citations lose this metric. A valid rationale may still contain a false statement. JSON syntax counts parseable JSON, while strict validation also checks types, allowed labels, keys, record identity and document references.',
        'Timing divides each batch wall time by its actual size, including chat rendering, generation and decoding. B1 runs one record at a time. The neural models use greedy decoding with thinking disabled and batches of 16 on an RTX 5050 Laptop GPU. These are throughput measurements rather than interactive service times.',
        'Raw outputs and the first three available successes, errors and invalid responses appear in the [result files](results/). The deterministic cases share decision logic with the training generator. A change over Qwen cannot by itself isolate the contribution of pairing. That would require a matched unpaired training run.']
    (ROOT/'RESULTS.md').write_bytes(('\n\n'.join(parts)+'\n').encode())

if __name__=='__main__':
    build()
