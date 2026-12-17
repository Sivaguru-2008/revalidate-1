"""Create a new, separate run without changing archived predictions."""
from argparse import ArgumentParser
from datetime import datetime
import json
import benchmark.evaluate as ev

def main():
    p=ArgumentParser()
    p.add_argument('mode',choices=['B1','B2','B3','base','M1'])
    p.add_argument('--split',choices=['validation','test'],default='test')
    p.add_argument('--adapter')
    args=p.parse_args()
    if bool(args.adapter)!=(args.mode=='M1'):
        p.error('Provide --adapter only for M1')
    if ev.hashes()!=json.loads(ev.FREEZE.read_text()):
        raise ValueError('Unexpected changes to frozen assets')
    ev.OUT=ev.ROOT/'tmp'/datetime.now().strftime('replay-%Y%m%d-%H%M%S-%f')
    ev.OUT.mkdir(parents=True)
    print(ev.OUT)
    model=ev.load_model(args.adapter) if args.mode!='B1' else (None,None)
    for mode in (['B2','B3'] if args.mode=='base' else [args.mode]):
        ev.evaluate(mode,args.split,16,*model)

if __name__=='__main__':
    main()
