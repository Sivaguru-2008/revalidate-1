"""One explicitly approved AutoScientist instruction run or a status/export operation."""
from pathlib import Path
import argparse
import hashlib
import json
from adaption import Adaption

ROOT=Path(__file__).resolve().parents[1]
MODEL='Qwen/Qwen3.5-0.8B'


def main():
    p=argparse.ArgumentParser()
    p.add_argument('op',choices=['models','status','download','launch'])
    p.add_argument('--dataset')
    p.add_argument('--run')
    p.add_argument('--approved-quote',type=int)
    args=p.parse_args()
    api=Adaption().autoscientist
    if args.op=='models':
        print(api.list_models())
        return
    if args.op=='launch':
        if not args.dataset or not args.approved_quote or args.approved_quote<1:
            p.error('Requires the dataset and an explicitly approved dashboard quote')
        frozen=json.loads((ROOT/'evidence/freeze.json').read_text())
        for name,h in frozen.items():
            if hashlib.sha256((ROOT/name).read_bytes()).hexdigest()!=h:
                raise RuntimeError('Benchmark changed since freeze')
        for mode in ['B1','B2','B3']:
            assert json.loads((ROOT/f'results/{mode}_test.json').read_text())['n']==200
        # Quoted credits are a manual confirmation, not an API spending cap.
        run=api.create(dataset_id=args.dataset,model=MODEL,training_method='instruction',
                       max_iterations=1,augmentation_general_rows=0,augmentation_domain_rows=0,
                       idempotency_key='revalidate-1-'+args.dataset)
    else:
        if not args.run:
            p.error('Requires --run')
        run=api.get(args.run)
    print(run.id,run.status)
    if args.op=='download':
        if run.status!='succeeded' or not run.download_available:
            raise RuntimeError('No downloadable checkpoint')
        dest=ROOT/'private'/'best-checkpoint.tgz'
        dest.parent.mkdir(exist_ok=True)
        if dest.exists():
            raise FileExistsError(dest)
        with api.with_streaming_response.download(run.id) as response:
            response.stream_to_file(str(dest))

if __name__=='__main__':
    main()
