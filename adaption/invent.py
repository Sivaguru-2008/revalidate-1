"""Reprice the browser pilot without launching a second run."""
from pathlib import Path
from adaption import Adaption

if __name__=='__main__':
    quote=Adaption().datasets.invent(rows=32,name='construction_qa_revalidation',
        dataset_prompt=Path(__file__).with_name('pilot.txt').read_text(),estimate=True)
    print(quote.estimated_credits,quote.available_credits)
