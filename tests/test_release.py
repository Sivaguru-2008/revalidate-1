"""Checks for the complete artifact tree, independent of secret keys or network."""
from collections import Counter
import json
from unittest import TestCase
from benchmark.evaluate import FREEZE,hashes,digest,DATA,ROOT,read
from dataset.generator import build
from dataset.validate import parse,audit
from reports.scorecard import read_run,paired_delta

class Release(TestCase):
    def test_frozen(self):
        self.assertEqual(json.loads(FREEZE.read_text()),hashes())
        for split,blocks in [('validation',5),('test',10)]:
            rows=read(DATA/f'{split}.jsonl')
            self.assertEqual(rows,build(split,blocks))
            self.assertEqual(audit(rows)['families'],10*blocks)

    def test_training_file(self):
        manifest=json.loads((ROOT/'evidence/training.json').read_text())
        self.assertEqual(digest(DATA/'sft.jsonl'),manifest['sha256'])
        rows=read(DATA/'sft.jsonl')
        self.assertEqual(len(rows),1430)
        self.assertEqual(len(set(x['prompt'] for x in rows)),len(rows))
        ids=Counter()
        counts=Counter()
        for r in rows:
            self.assertEqual(set(r),{'prompt','completion'})
            a=parse(r['completion'],r['prompt'])
            self.assertIsNotNone(a)
            ids[a['affected_record']]+=1
            counts[a['status']]+=1
        self.assertEqual(counts,manifest['counts'])
        self.assertEqual(Counter(ids.values()),{2:715})
        for split in ['validation','test']:
            self.assertFalse(set(ids) & {x['family'] for x in read(DATA/f'{split}.jsonl')})

    def test_forge_evidence(self):
        from dataset.generator import entries
        audit_log=json.loads((ROOT/'evidence/forge_audit.json').read_text())
        docs=read(DATA/'forge.jsonl')
        exports={x['index']:x for x in read(ROOT/'evidence/forge_output.jsonl')}
        self.assertEqual(len(exports),20)
        for row in audit_log['rows']:
            if row['source']!='forge':
                continue
            e=exports[row['index']]
            src=docs[row['page']-1]
            for entry in entries(src['facts'],'forge',0):
                for part in entry.split(' | '):
                    self.assertIn(part,e['source_text'])
            self.assertEqual(bool(parse(e['raw'],e['source_text'])),row['strict'])
            self.assertEqual(row['gold'],src['answer']['status'])

    def test_saved_results(self):
        for mode in ['B1','B2','B3']:
            for split,n in [('validation',100),('test',200)]:
                self.assertEqual(read_run(mode,split)['n'],n)
        if (ROOT/'results/M1_test.json').exists():
            self.assertEqual(read_run('M1','test')['n'],200)

    def test_paired_uncertainty(self):
        x={'a':[('S','S'),('I','S')]}
        self.assertIn('+0.0 to +0.0',paired_delta(x,x))
        self.assertIn('+50.0 to +50.0',paired_delta({'a':[('S','S'),('I','I')]},x))
