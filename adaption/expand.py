"""Estimate same-task expansion only. The pilot used the integrated app flow."""
import sys
from adaption import Adaption

if __name__=='__main__':
    quote=Adaption().datasets.augment(sys.argv[1],similar_rows=20,estimate=True)
    print(quote.estimated_credits_consumed)
