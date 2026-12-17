"""Invalid responses are explicit abstentions that count as errors."""
from collections import Counter, defaultdict
from random import Random
from statistics import mean,median
from dataset.validate import parse
from dataset.oracle import LABELS,S,I,M,C,O


def summarize(rows,preds,replicates=1000):
    conf={s:dict.fromkeys((*LABELS,'INVALID'),0) for s in LABELS}
    families=defaultdict(list)
    cats=defaultdict(list)
    hits=[]
    refs=[]
    examples=defaultdict(list)
    valid=[]
    for x,p in zip(rows,preds,strict=True):
        obj=parse(p['raw'],x['prompt'])
        gold=x['answer']
        s=gold['status']
        t=obj['status'] if obj else 'INVALID'
        valid.append(bool(obj))
        hit=s==t
        hits.append(hit)
        refs.append(bool(obj and set(obj['evidence_references'])==set(gold['evidence_references'])))
        cats[x['category']].append(hit)
        conf[s][t]+=1
        families[x['family']].append((s,t))
        kind='correct' if hit else ('invalid' if not obj else 'incorrect')
        if len(examples[kind])<3:
            examples[kind].append(dict(prompt=x['prompt'],reference=gold,prediction=p['raw']))
    scores={}
    for s in LABELS:
        tp=conf[s][s]
        pos=sum(conf[s].values())
        got=sum(c[s] for c in conf.values())
        scores[s]=dict(precision=tp/(got or 1),recall=tp/(pos or 1),f1=2*tp/(pos+got or 1),support=pos)
    paired=defaultdict(list)
    for pair in families.values():
        assert len(pair)==2
        kind='invariant' if pair[0][0]==pair[1][0] else 'flip'
        paired[kind].append(all(a==b for a,b in pair))
    rng=Random(314)
    groups=list(families.values())
    boot=[]
    counts=[sum(a==b for a,b in g) for g in groups]
    for _ in range(replicates):
        boot.append(sum(rng.choices(counts,k=len(groups)))/len(rows))
    boot.sort()
    times=[p['ms'] for p in preds]
    return dict(n=len(rows),accuracy=mean(hits),macro_f1=mean(x['f1'] for x in scores.values()),
        per_class=scores,confusion=conf,category_accuracy={k:mean(v) for k,v in cats.items()},
        critical_miss_rate=1-scores[I]['recall'],
        false_alarm_rate=sum(conf[a][b] for a in (S,O) for b in (I,M,C))/
                         (sum(sum(conf[a].values()) for a in (S,O)) or 1),
        pair_accuracy=mean([c==2 for c in counts]),pair_by_type={k:mean(v) for k,v in paired.items()},
        exact_evidence=mean(refs),schema_valid=mean(valid),latency_ms_mean=mean(times),
        latency_ms_median=median(times),accuracy_family_bootstrap_95=[boot[int(replicates*q)] for q in (.025,.975)],
        examples=examples)
