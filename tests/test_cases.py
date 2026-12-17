from unittest import TestCase
import json
from dataset.oracle import oracle, S,I,M,O,C
from dataset.generator import build
from dataset.validate import audit, parse


class Cases(TestCase):
    def setUp(self):
        self.f=dict(build('validation',1)[0]['facts'], asset='T10',target_asset='T10',
                    zone='A',target_zone='A',start='2026-01-01',day='2026-01-01',
                    authority='revision',limit=45,other=40,cert_required=True,lot='L1',
                    cert_lot='L1',bound='minimum',unit='MPa',measured_unit='MPa',value='42')

    def expect(self,label,**overrides):
        self.assertEqual(oracle(dict(self.f,**overrides))['status'],label)

    def test_numerical(self):
        self.expect(I)
        self.expect(S,value='48')
        self.expect(S,value='45')
        self.expect(S,value='45000',measured_unit='kPa')
        self.expect(I,value='44999',measured_unit='kPa')
        self.expect(S,bound='maximum',value='45')
        self.expect(I,bound='maximum',value='45.01')
        self.expect(S,unit='mm',measured_unit='cm',value='4.5')
        self.expect(S,unit='kN',measured_unit='N',value='45000')

    def test_scope(self):
        self.expect(O,asset='T11',authority='equal')
        self.expect(O,zone='B',value=None)
        self.expect(O,day='2025-12-31')
        self.expect(I,day='2026-01-02')

    def test_authority(self):
        self.expect(C,authority='equal',value=None)
        self.expect(I,authority='equal',other=45)
        self.expect(S,authority='clarification')
        self.expect(I,old=43,filing='purple')

    def test_incomplete(self):
        self.expect(M,value=None)
        self.expect(M,measured_unit='kN')
        self.expect(M,cert_lot='L2')
        self.expect(I,cert_required=False,cert_lot='L2')

    def test_schema(self):
        r=build('validation',1)[0]
        a=r['answer']
        p=r['prompt']
        good=json.dumps(a)
        self.assertEqual(parse(good,p),a)
        for bad in ['',None,[],good+' x','```'+good,'{}','null','NaN','[]',
                    '{"status":"bad",'+good[1:]]:
            self.assertIsNone(parse(bad,p))
        for key in a:
            self.assertIsNone(parse(json.dumps({k:v for k,v in a.items() if k!=key}),p))
        for d in [dict(extra='a'),dict(status='anything'),dict(rationale=' '),
                  dict(affected_record='IR-000'),dict(evidence_references=[]),
                  dict(evidence_references=['TEST-2']),dict(evidence_references=[{}]),
                  dict(rationale='See REV-99999'),dict(follow_up=None)]:
            self.assertIsNone(parse(json.dumps(dict(a,**d)),p))

    def test_reproducible(self):
        rows=build('train',2)
        self.assertEqual(rows,build('train',2))
        self.assertEqual(audit(rows)['families'],20)
