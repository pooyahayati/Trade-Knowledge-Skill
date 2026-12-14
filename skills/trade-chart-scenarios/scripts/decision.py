"""One decision for the analyzer, compact responses and scenario observation."""
import hashlib
import json


def first_reach(bars, level, bullish):
    """Classify a directional passage. A gap does not demonstrate a touch."""
    low, high = level['lower'], level['upper']
    for bar in bars:
        if (bar['high'] >= low if bullish else bar['low'] <= high):
            kind = ('range_intersection' if bar['low'] <= high and bar['high'] >= low
                    else 'gap_beyond_zone')
            return bar, kind
    return None, None


def decision(payload, result):
    request = payload.get('assessment') if isinstance(payload, dict) else {}
    if not isinstance(request, dict):
        request = {}
    a = result.get('assessment', {})
    ctx = result.get('structural_context', {})
    targets = result.get('target_hierarchy', {})
    historical = a.get('historical_context_gate', {})
    status = a.get('status', result['status'])
    data_ok = not result.get('issues') and result['status'] not in (
        'invalid_input', 'insufficient_data', 'not_computable', 'unsupported')
    structure = (ctx.get('status') == 'aligned' and
                 ctx.get('direction') in ('up', 'down') and
                 ctx.get('direction') == request.get('direction'))
    origin_ok = historical.get('prospective_eligible') is True
    pivot = payload.get('pivot_review') if isinstance(payload, dict) else None
    checks = dict(valid_data=data_ok,
                  source_linked_review=isinstance(pivot, dict) and pivot.get('profile') == 'source_linked_pivots_v1',
                  strict_confirmation=status == 'confirmed_under_selected_profile' and bool(a.get('confirmed_at')),
                  historical_context=origin_ok,
                  level_target=a.get('level_and_target_gate') == 'consistent_with_supplied_context',
                  structure=structure,
                  structural_target=targets.get('structural_target_contract_consistent') is True,
                  direct_path=targets.get('direct_path_clear') is True,
                  unconsumed_target=a.get('target_consumed', a.get('target_touched')) is False,
                  unterminated=not a.get('invalidated_at') and
                  a.get('scenario_status') not in ('invalidated', 'reassess', 'retrospective_only'))
    unmet = [k for k, v in checks.items() if not v]
    ready = not unmet
    reason, next_check = 'all_profile_checks_passed', 'Monitor the frozen target and invalidation on closed bars.'
    state = 'ready'
    if status == 'unsupported':
        state, reason, next_check = 'unsupported', a.get('reason') or (result.get('issues') or [{}])[0].get('code', status), 'Use a supported model and timeframe with a new assessment.'
    elif result.get('issues') or result['status'] in ('invalid_input','insufficient_data','not_computable'):
        state, reason, next_check = 'insufficient_evidence', (result.get('issues') or [{}])[0].get('code',result['status']), 'Resolve the reported data requirement and rerun.'
    elif not a or status == 'needs_context':
        state, reason, next_check = 'insufficient_evidence', 'assessment_context_required', 'Supply a closed candidate, anchor and timestamped context.'
    elif a.get('invalidated_at'):
        state, reason, next_check = 'invalidated', 'close_beyond_invalidation', 'Retire this setup. Reassess a new candidate.'
    elif status == 'strict_template_not_matched':
        state, reason, next_check = 'rejected', (a.get('failed_conditions') or [status])[0], 'Assess a new candidate. Do not extend the confirmation window.'
    elif not checks['unconsumed_target'] and a.get('target_reach'):
        state, reason, next_check = 'reassess', a['target_reach']['kind'], 'Retire this target. Do not advance to a farther level.'
    elif historical and not origin_ok:
        state, reason, next_check = 'retrospective_only', historical.get('status','historical_context'), 'Record a new setup with evidence already available at its origin.'
    elif not checks['strict_confirmation']:
        state, reason, next_check = 'wait', status, 'Check only the next required closed candle and its receipt time.'
    elif not ready:
        state = 'wait'
        nearest = targets.get('nearest_obstacle', {})
        if not checks['source_linked_review']:
            reason, next_check = 'source_linked_review', 'Review the pivot evidence using the source-linked profile.'
        elif not origin_ok:
            reason, next_check = 'historical_context', 'Establish the evidence available at the candidate open.'
        elif not checks['level_target']:
            reason = nearest.get('reason') if nearest.get('status') != 'conditional_target' else None
            reason = reason or 'level_target'
            next_check = 'Review the anchor, nearest independent obstacle and overlapping zones at the original cutoff.'
        elif not structure:
            reason = 'direction_conflict' if ctx.get('status') == 'aligned' else ctx.get('status','structure')
            next_check = 'Recheck the three timeframe roles after a fresh closed trigger and aligned data.'
        elif not checks['structural_target'] or not checks['direct_path']:
            reason = targets.get('status', 'direct_path')
            next_check = 'Validate the structural destination on its own timeframe and every intervening obstacle.'
        else:
            reason, next_check = unmet[0], 'Review the unmet condition before reconsidering the setup.'
    event = next((e for e in a.get('events', []) if e['type'] == 'candidate'), {})
    invalidation = next((c.get('invalidation_condition') for c in a.get('conditional_scenarios', [])
                         if c.get('invalidation_condition')), None)
    def identifier(name):
        # Unsupported models may return before the request fields have been validated.
        value = request.get(name)
        return value if a and isinstance(value, str) else None

    return dict(state=state, ready=ready, primary_reason=reason, next_check=next_check,
                checks=checks, unmet_gates=unmet, direction=identifier('direction'),
                geometry_status=status if a else None, structure_status=ctx.get('status'),
                anchor_id=identifier('level_id'),
                supplied_target_id=identifier('target_level_id'),
                candidate_at=event.get('at'), candidate_available_at=event.get('available_at'),
                confirmed_at=a.get('confirmed_at'), confirmation_available_at=a.get('available_at') if a.get('confirmed_at') else None,
                decision_at=result.get('as_of'), invalidation=invalidation, invalidated_at=a.get('invalidated_at'),
                entry_permission=False, order=None, profitability_validated=False)


def finalize(payload, result):
    d = decision(payload, result)
    result['decision'] = d
    if 'structural_context' in result:
        result['structural_context']['scenario_ready'] = d['ready']
    if not d['ready']:
        result['conditional_scenarios'] = [c for c in result['conditional_scenarios'] if c['kind'] != 'continuation']
        if 'assessment' in result:
            result['assessment']['conditional_scenarios'] = result['conditional_scenarios']
    return result


def digest(value):
    return hashlib.sha256(json.dumps(value, ensure_ascii=False, sort_keys=True,
                                     separators=(',', ':'), allow_nan=False).encode()).hexdigest()


def pick(data, names):
    return {k: data[k] for k in names.split() if k in data}


def compact(result):
    """Deterministic, decision-first projection with a hash of the full analysis."""
    view = pick(result, 'schema_version skill_version as_of status decision issues missing_inputs data_scope feed_quality method_scope conditional_scenarios limitations source_refs order position_size confidence_probability')
    view['full_analysis_sha256'] = digest(result)
    view['rules'] = {k:v for k,v in result.items() if k.endswith(('rule_ids','contract_sha256'))}
    view['assessment'] = pick(result.get('assessment', {}), 'status checks failed_conditions scenario_status origin_at baseline_atr historical_context_gate target_reach invalidation_available_at level_and_target_gate')
    ctx = result.get('structural_context', {})
    view['structure_cutoff'] = ctx.get('decision_at')
    view['roles'] = {k:{**pick(v, 'timeframe fresh close_lag_seconds lag_budget_seconds usable_closed_bars'),
                          **pick(v['structure'], 'state direction protected driver swing_order_review_pending')}
                     for k,v in ctx.get('roles', {}).items()}
    hierarchy = result.get('target_hierarchy', {})
    targets = pick(hierarchy, 'status structural_timeframe direct_path_clear level_inventory_complete')
    ids = {result['decision']['anchor_id'], result['decision']['supplied_target_id']}
    for role in ('nearest_obstacle','structural_target'):
        target = hierarchy.get(role, {})
        if not target and role == 'nearest_obstacle':
            target = result.get('level_analysis', {}).get('target_selection', {})
        if target:
            targets[role] = pick(target, 'status reason selected first_reach remaining_distance frozen_at unresolved_obstacles anchor_overlap_ids')
            ids.add((target.get('selected') or {}).get('id'))
    obstacles = hierarchy.get('intermediate_obstacles', [])
    targets['intermediate_obstacle_count'] = len(obstacles)
    targets['intermediate_obstacles'] = obstacles[:5]
    ids.update(x['id'] for x in obstacles[:5])
    view['target_hierarchy'] = targets
    levels = result.get('level_analysis', {}).get('levels', [])
    view['level_count'] = len(levels)
    view['levels'] = [dict(**pick(l,'id side timeframe lower upper available_at source_refs'),
                           validation=pick(l['validation'],'status issues effective_available_at obstacle_available_at'),
                           lifecycle=pick(l['lifecycle'],'status broken_at touch_episodes')) for l in levels if l['id'] in ids]
    view['scope'] = 'Projection only. Retain the full analysis for omitted levels, audit and replay.'
    return view
