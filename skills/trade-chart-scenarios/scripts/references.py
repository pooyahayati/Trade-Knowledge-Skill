"""Bounded candidate discovery. Results are hypotheses and never enter a target inventory."""
from decimal import Decimal
from bisect import bisect_right, bisect_left
from hashlib import sha256
import json


def _identifier(parts):
    return sha256(json.dumps(parts, separators=(',', ':'), ensure_ascii=False).encode()).hexdigest()[:24]


def _turns(bars, side, left, right):
    field = 'high' if side == 'support' else 'low'
    better = (lambda a,b:a>b) if field=='high' else (lambda a,b:a<b)
    return [i for i in range(left,len(bars)-right)
            if all(better(bars[i][field],bars[j][field])
                   for j in range(i-left,i+right+1) if i!=j)]


def _covers(bars, support):
    # First strict close through the opposite extreme in O(n log n).
    # In a right-to-left pass remove closes dominated by a nearer close.
    prices, positions, covers = [], [], [None]*len(bars)
    sign = 1 if support else -1
    field = 'high' if support else 'low'
    for i in range(len(bars)-1,-1,-1):
        value = sign*bars[i][field]
        # Nearest on the stack is at the end. Store negated values in ascending order.
        j = bisect_left(prices, -value) - 1
        if j>=0:
            covers[i] = positions[j]
        current = -sign*bars[i]['close']
        while prices and prices[-1]>=current:
            prices.pop()
            positions.pop()
        prices.append(current)
        positions.append(i)
    return covers


def scan(series, bars, rows, left, right, pivots, stamp, dec, limit=2000):
    """Compare a contiguous leg and the most recent confirmed opposite swing.
    Never silently truncate a candidate inventory. Tie cases remain undecided.
    """
    tf = series['timeframe']
    identity = [series[k] for k in ('market','symbol','feed_id','price_basis','timeframe')]
    candidates, exceptions = [], []
    def summary(status):
        return dict(timeframe=tf, status=status, left_bars=left, right_bars=right,
                    bars=len(bars), candidates=candidates if status=='review_only' else [],
                    exception_screens=exceptions if status=='review_only' else [],
                    eligible_for_target_selection=False, independent_validation=False)
    for side in ('support','resistance'):
        support=side=='support'
        field = 'low' if support else 'high'
        choose = min if support else max
        def toward(b):
            return b['close'] < b['open'] if support else b['close'] > b['open']
        opposite = _turns(bars,side,left,right)
        covers = _covers(bars,support)
        run = 0
        for m,(bar,row) in enumerate(zip(bars,rows)):
            if not toward(bar):
                run=m+1
            shape = pivots.exception_shapes(bar,row,support)
            families=[family for family,key in [('long_shadow','long_shadow'),('pinbar','workbook_pinbar'),
                                               ('self_cover','self_cover_screen')] if shape[key] is True]
            if families:
                exceptions.append(dict(side=side,bar_id=bar['id'],families=families,available_at=row['available_at'],
                                       confirmation_exemption_granted=False))
            if len(exceptions)+len(candidates)>limit:
                return summary('review_capacity_exceeded')
            split = pivots.media_master_review(row)['split_shadow_candidate']
            shadow = pivots.shadow_master(row)
            if not ((row['standard_dominant_candidate'] and (toward(bar) or shadow)) or split):
                continue
            end = covers[m]
            candidates_start = [('directional_run', min(run,m))]
            ix = bisect_right(opposite,m-right)-1
            if ix>=0 and opposite[ix]!=candidates_start[0][1]:
                candidates_start.append(('confirmed_opposite_swing',opposite[ix]))
            for model,start in candidates_start:
                if len(exceptions)+len(candidates)>=limit:
                    return summary('review_capacity_exceeded')
                if m-start>500 or (end is not None and end-start>500):
                    return summary('review_span_exceeded')
                standard=[k for k in range(start,m+1) if toward(bars[k]) and rows[k]['length_class']=='standard']
                distance=bars[start]['open']-bar['low'] if support else bar['high']-bars[start]['open']
                atr=Decimal(row['baseline_atr'])
                ratio=distance/atr
                route='three_standard_bars' if len(standard)>=3 else 'atr_displacement' if ratio>=3 else None
                begin=standard[0] if route=='three_standard_bars' else start
                counters=[bars[k]['id'] for k in range(begin,m+1)
                          if not toward(bars[k]) and not (k==m and shadow)]
                reasons=[]
                if counters: reasons.append('counter_bars_need_timestamped_review')
                if split: reasons.append('split_shadow_source_variant')
                if route is None: reasons.append('preleg_routes_not_met')
                extreme_id=zone=cover_id=cover_at=None
                known=row['available_at']
                intervening=[]
                later=[]
                if end is None:
                    reasons.append('awaiting_strict_cover')
                else:
                    cover_id=bars[end]['id']
                    cover_at=rows[end]['close_time']
                    known=rows[end]['available_at']
                    price=choose(bars[i][field]for i in range(begin,end+1))
                    extremes=[i for i in range(begin,end+1) if bars[i][field]==price]
                    if len(extremes)>1:
                        reasons.append('equal_extremes_require_review')
                    else:
                        x=bars[extremes[0]]
                        extreme_id=x['id']
                        a,b=(x['low'],min(x['open'],x['close'])) if support else (max(x['open'],x['close']),x['high'])
                        zone=dict(lower=dec(a),upper=dec(b),method='wick_to_body')
                        if a==b:reasons.append('zero_width_wick_requires_method_review')
                    for i in range(m+1,end):
                        item=bars[i]
                        flags=pivots.exception_shapes(item,rows[i],support)
                        if (any(flags[k] for k in ('long_shadow','workbook_pinbar','self_cover_screen'))
                            or pivots.media_master_review(rows[i])['split_shadow_candidate']
                            or (not toward(item) and (rows[i]['standard_dominant_candidate'] or rows[i]['pinbar_candidate']))):
                            intervening.append(item['id'])
                        if rows[i]['standard_dominant_candidate'] and (toward(item) or pivots.shadow_master(rows[i])):
                            later.append(item['id'])
                    if intervening:reasons.append('intervening_exception_requires_reference_review')
                    if later:reasons.append('later_master_candidate_requires_reselection')
                record=dict(timeframe=tf, side=side, master_bar_id=bar['id'], master_available_at=row['available_at'],
                            start_model=model, wave_start_id=bars[start]['id'], measurement_start_id=bars[begin]['id'],
                            standard_count=len(standard),standard_bar_ids=[bars[i]['id'] for i in standard],
                            baseline_atr=row['baseline_atr'], displacement_atr=dec(ratio), route=route,
                            counter_bar_ids=counters, cover_bar_id=cover_id, confirmed_at=cover_at,
                            available_at=known, extreme_bar_id=extreme_id, zone=zone,
                            intervening_exception_ids=intervening,later_master_ids=later,
                            status='needs_review', issues=reasons, automatic_confirmation_allowed=False)
                record['candidate_id']=_identifier([identity,record])
                candidates.append(record)
    candidates.sort(key=lambda c:(c['master_available_at'],c['master_bar_id'],c['side'],c['start_model']))
    return summary('review_only')
