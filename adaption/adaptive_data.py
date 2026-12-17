"""SDK utilities for source extraction, export, and structured training estimates.
The platform saves adaptation settings even for estimates. Specify a fresh dataset.
"""
import argparse
from pathlib import Path
from adaption import Adaption

HERE=Path(__file__).resolve().parent


def main():
    parser=argparse.ArgumentParser()
    parser.add_argument('operation',choices=['forge-quote','estimate-structured','download'])
    parser.add_argument('dataset')
    args=parser.parse_args()
    api=Adaption().datasets
    if args.operation=='forge-quote':
        q=api.get_preprocessing_credits(args.dataset)
        print(q.is_final,q.total_pages,q.extraction_cost)
    elif args.operation=='estimate-structured':
        policy='\n\n'.join((HERE/file).read_text().strip() for file in ['blueprint.txt','schema.txt'])
        q=api.adapt(args.dataset,estimate=True,column_mapping={'prompt':'prompt','completion':'completion'},
                    recipe_specification={'recipes':{'deduplication':False,'prompt_rephrase':False,
                                                      'reasoning_traces':False}},
                    brand_controls={'blueprint':policy,'hallucination_mitigation':False,'length':'concise'})
        print(q.estimated_credits_consumed)
    else:
        dest=HERE.parent/'private'/f'{args.dataset}.csv'
        dest.parent.mkdir(exist_ok=True)
        if dest.exists():
            raise FileExistsError(dest)
        api.download(args.dataset,file_format='csv').write_to_file(str(dest))

if __name__=='__main__':
    main()
