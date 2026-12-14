"""Audit two feed resolutions over matching closed intervals. No resampling or trade simulation."""
import argparse
import importlib.util
import json
from decimal import localcontext
from pathlib import Path

spec = importlib.util.spec_from_file_location('chart_feed_engine', Path(__file__).with_name('analyze.py'))
A = importlib.util.module_from_spec(spec)
spec.loader.exec_module(A)


def compare(first, second, as_of):
    cutoff=A.instant(as_of,'as_of')
    with localcontext() as arithmetic:
        arithmetic.prec=50
        sides=[A.parse_series(raw,cutoff) for raw in (first,second)]
        for k in ('symbol','market','timeframe','price_basis','chart_type','source_timezone','session_definition'):
            if first[k]!=second[k]:
                A.fail('incompatible_comparison_'+k, k)
        if sides[0][1]!=sides[1][1]:
            A.fail('incompatible_lookback','atr_period')
        def prepare(info):
            s,n,bars,_=info
            entries={(b['open_time'],b['close_time']):(b,row) for b,row in zip(bars,A.calculate(bars,n))}
            return A.feed_quality(s,bars),entries
        (q1,x),(q2,y)=map(prepare,sides)
        shared=sorted(x.keys() & y.keys())
        drift = {k:0 for k in ('length_class','standard_dominant_candidate','pinbar_candidate')}
        changes=0
        for t in shared:
            (a,u),(b,v)=x[t],y[t]
            changes+=int(any(a[k]!=b[k] for k in ('open','high','low','close')))
            for k in drift:
                drift[k]+=int(u[k]!=v[k])
        matching=bool(shared) and len(x)==len(y)==len(shared)
        return dict(status='same_observed_bars' if matching and not changes else 'feed_review_required',
                    as_of=A.stamp(cutoff),feeds=[q1,q2],identical_windows=matching,matched=len(shared),
                    unmatched=[len(x)-len(shared),len(y)-len(shared)],ohlc_differences=changes,
                    classification_changes=drift if matching else None, interchangeable_for_execution=False)


def read(path):
    with path.open('rb') as f:
        data=f.read(A.MAX_BYTES+1)
    if len(data)>A.MAX_BYTES:
        A.fail('input_too_large','series')
    return json.loads(data.decode('utf-8-sig'),object_pairs_hook=A.no_duplicates,
                      parse_float=A.reject_float,parse_constant=A.reject_constant)


if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('first',type=Path)
    parser.add_argument('second',type=Path)
    parser.add_argument('--as-of',required=True)
    args=parser.parse_args()
    try:
        print(json.dumps(compare(read(args.first),read(args.second),args.as_of),indent=2))
    except (OSError,ValueError,RecursionError) as error:
        print(json.dumps(dict(status='invalid_input',code=getattr(error,'code','unreadable_series'))))
        raise SystemExit(2)
