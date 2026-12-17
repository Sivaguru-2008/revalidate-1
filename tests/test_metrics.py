import json
from unittest import TestCase
from dataset.generator import build
from benchmark.metrics import summarize


class Metrics(TestCase):
    def test_invalid_no_credit(self):
        rows=build('validation',1)
        bad=[dict(raw='{}',ms=2) for r in rows]
        result=summarize(rows,bad,100)
        for key in ('accuracy','macro_f1','schema_valid','exact_evidence','pair_accuracy'):
            self.assertEqual(result[key],0)
        self.assertEqual(result['critical_miss_rate'],1)

    def test_pairs(self):
        rows=build('validation',1)
        preds=[dict(raw=json.dumps(x['answer']),ms=2) for x in rows]
        self.assertEqual(summarize(rows,preds,100)['pair_accuracy'],1)
        preds[0]['raw']=''
        result=summarize(rows,preds,100)
        self.assertEqual(result['pair_accuracy'],.9)
        self.assertEqual(result['accuracy'],.95)
        self.assertEqual(sum(sum(v.values()) for v in result['confusion'].values()),20)

    def test_grounding(self):
        rows=build('validation',1)
        preds=[dict(raw=json.dumps(dict(x['answer'],evidence_references=[x['facts']['spec']])),ms=2) for x in rows]
        self.assertEqual(summarize(rows,preds,100)['exact_evidence'],0)
