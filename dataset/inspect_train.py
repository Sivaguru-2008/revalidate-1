"""Export an analysis-only table. Never feed the audit columns to training."""
import csv
import json
from .generator import read, DATA, ROOT

def export():
    rows=read(DATA/'local_sources.jsonl')
    names={'A':'numerical','B':'scope','C':'effective date','D':'missing evidence',
           'E':'irrelevant edit','F':'conflict','G':'multi-document','H':'still sufficient'}
    path=ROOT/'evidence/training_audit.csv'
    with path.open('w',encoding='utf-8',newline='') as file:
        w=csv.writer(file)
        w.writerow(('family','category','status','prompt','completion','missing_test','required_lot_gap','language'))
        for row in rows:
            f=row['facts']
            w.writerow((row['family'],names[row['category']],row['answer']['status'],
                        row['prompt'],json.dumps(row['answer']),int(f['value'] is None),
                        int(f['cert_required'] and f['cert_lot']!=f['lot']),'English'))

if __name__=='__main__':
    export()
