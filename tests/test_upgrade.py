"""Decision, evidence, timing and English-package regressions for 0.18."""
import copy
import importlib.util
import json
import random
import re
import subprocess
import sys
import unittest
from datetime import timedelta
from pathlib import Path

from test_analysis_watch import W
from test_market_research import R, fixture

A = W.A
SKILL = Path(__file__).resolve().parents[1] / 'skills' / 'trade-chart-scenarios'


def helper(name):
    spec = importlib.util.spec_from_file_location('test_' + name, SKILL / 'scripts' / (name + '.py'))
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def load(path):
    return json.loads((SKILL / 'assets' / path).read_text(encoding='utf-8-sig'))


def sample():
    return load('analysis-watch-synthetic-input.json'), load('analysis-watch-synthetic-updates.json')


def trace(p, u):
    d = W.freeze(p, 6)
    return W.evaluate(d, u)


def late(row):
    row['available_at'] = W.J.stamp(W.J.instant(row['close_time']) + timedelta(seconds=1))


class ScenarioChecks(unittest.TestCase):
    def test_confirmed_breakout_with_no_target_does_not_activate(self):
        p = load('scenario-study-0.17/btc-geometric-confirmation/confirmation-input.json')
        result = A.analyze(p)
        d = result['decision']
        self.assertEqual((d['state'], d['ready'], d['checks']['strict_confirmation']), ('wait', False, True))
        self.assertEqual(d['confirmed_at'], '2026-09-03T14:35:00Z')
        self.assertEqual(result['target_hierarchy']['nearest_obstacle']['status'], 'no_known_target')
        self.assertIn('structure', d['unmet_gates'])
        self.assertFalse(any(c['kind'] == 'continuation' for c in result['conditional_scenarios']))
        self.assertEqual(W.eligible(p, result), (False, d['unmet_gates']))
        self.assertEqual(result, A.analyze(p, optimize=False))

    def test_failed_candidate_is_rejected(self):
        p = load('scenario-study-0.17/eth-geometric-rejection/confirmation-input.json')
        d = A.analyze(p)['decision']
        self.assertEqual((d['state'], d['primary_reason']), ('rejected', 'candidate_range_in_atr_band'))
        self.assertIsNone(d['confirmed_at'])

    def test_suspended_feed_restores_only_after_a_fresh_trigger(self):
        from decimal import Decimal
        p, u = sample()
        bars = u['series'][0]['bars']
        for j in range(184, 188):
            t = W.J.instant(bars[-1]['close_time'])
            closed = W.J.stamp(t + timedelta(minutes=1))
            bars.append(dict(bars[-1], id=str(j), open_time=W.J.stamp(t), close_time=closed, available_at=closed))
        sub = bars[2:7]
        later = dict(id='180', is_closed=True, open_time=sub[0]['open_time'], close_time=sub[-1]['close_time'],
                     open=sub[0]['open'], close=sub[-1]['close'], low=str(min(Decimal(b['low']) for b in sub)),
                     high=str(max(Decimal(b['high']) for b in sub)))
        late(later)
        u['series'][2]['bars'].append(later)
        r = W.evaluate(W.freeze(p, 10), u)
        self.assertEqual([e['kind'] for e in r['events']], ['engine_scenario_ready', 'data_delayed', 'data_restored'])
        self.assertEqual(r['state'], 'active_at_horizon')
        self.assertGreater(r['events'][-1]['observed_at'], later['available_at'])
        bars[7].update(open='106', high='113', low='105', close='110')
        r = W.evaluate(W.freeze(p, 10), u)
        self.assertEqual(r['state'], 'target_consumed_without_usable_activation')

    def test_unsupported_schema_and_malformed_identifiers_are_safe(self):
        p, _ = sample()
        p['schema_version'] = 999
        self.assertEqual(A.analyze(p)['decision']['state'], 'unsupported')
        p = load('example-input.json')
        p['assessment'].update(model='unavailable', level_id=[])
        view = A.DECISIONS.compact(A.analyze(p))
        self.assertIsNone(view['decision']['anchor_id'])
        self.assertFalse(view['decision']['ready'])

    def test_compact_rejection_contains_measured_evidence(self):
        p = load('scenario-study-0.17/eth-geometric-rejection/confirmation-input.json')
        a = A.DECISIONS.compact(A.analyze(p))['assessment']
        failed = {c['id']: c for c in a['checks'] if not c['passed']}
        self.assertEqual(set(failed), set(a['failed_conditions']))
        self.assertGreater(float(failed['candidate_range_in_atr_band']['observed']['raw']), 2.5)
        self.assertLess(float(failed['candidate_body_at_least_80_percent']['observed']), 0.8)

    def test_synthetic_activation_requires_all_checks(self):
        p, u = sample()
        r = trace(p, u)
        self.assertEqual(r['activation']['usable_at'], '2020-01-01T03:00:00Z')
        self.assertIn('scripts/decision.py', W.engines())
        for s in r['snapshots']:
            self.assertEqual(s['confirmation_available_at'], s['decision']['confirmation_available_at'])
            if not s['confirmed_at']:
                self.assertIsNone(s['confirmation_available_at'])
            self.assertEqual(s['ready'], all(s['decision']['checks'].values()))
            self.assertFalse(s['decision']['entry_permission'])
            self.assertIsNone(s['decision']['order'])

    def test_no_legacy_continuation(self):
        p, u = sample()
        p.pop('pivot_review')
        r = trace(p, u)
        self.assertIsNone(r['activation'])
        self.assertIn('source_linked_review', r['last_decision']['unmet_gates'])
        self.assertFalse(any(c['kind'] == 'continuation' for s in r['snapshots'] for c in s['conditional_scenarios']))

    def test_late_labels_do_not_remove_earlier_obstacles(self):
        p, u = sample()
        p['levels'].append(dict(p['levels'][1], id='near', lower='109', upper='110',
                                available_at='2020-01-01T02:56:00Z'))
        p['level_analysis']['evidence'].append(dict(p['level_analysis']['evidence'][1], level_id='near',
                                                     context_available_at='2020-01-01T02:58:00Z'))
        r = trace(p, u)
        self.assertIsNone(r['activation'])
        self.assertEqual(r['snapshots'][-1]['nearest_obstacle']['selected']['id'], 'near')
        self.assertTrue(r['last_decision']['checks']['structure'])
        self.assertFalse(r['last_decision']['checks']['direct_path'])

    def test_post_origin_creation_cannot_rewrite_the_frozen_path(self):
        p, u = sample()
        p['levels'].append(dict(p['levels'][1], id='near', lower='109', upper='110',
                                available_at='2020-01-01T02:58:00Z'))
        r = trace(p, u)
        self.assertEqual(r['snapshots'][-1]['nearest_obstacle']['selected']['id'], 'structural')
        self.assertIsNotNone(r['activation'])

    def test_pre_origin_close_received_late(self):
        p, u = sample()
        p['structure_analysis']['higher_series'][1]['bars'][-1]['available_at'] = '2020-01-01T02:57:01Z'
        r = trace(p, u)
        self.assertIsNone(r['activation'])
        self.assertFalse(r['last_decision']['checks']['historical_context'])
        self.assertEqual(r['state'], 'not_eligible_at_record')
        self.assertEqual(A.analyze(p), A.analyze(p, optimize=False))

    def test_gap_cannot_claim_touch(self):
        p, u = sample()
        u['series'][0]['bars'][2].update(open='116', high='119', low='115', close='117')
        r = trace(p, u)
        s = r['snapshots'][2]
        self.assertEqual(r['state'], 'target_gap_after_activation')
        self.assertEqual(s['target_reach']['kind'], 'gap_beyond_zone')
        self.assertIsNone(s['target_touch'])
        self.assertFalse(s['target_reach']['execution_fill_proven'])
        self.assertFalse(s['ready'])

    def test_intersection_is_no_fill_evidence(self):
        p, u = sample()
        u['series'][0]['bars'][2].update(open='106', high='113', low='105', close='110')
        r = trace(p, u)
        self.assertEqual(r['state'], 'target_observed_after_activation')
        hit = r['snapshots'][2]['target_touch']
        self.assertEqual(hit['kind'], 'range_intersection')
        self.assertIsNone(hit['exact_time'])
        self.assertFalse(hit['execution_fill_proven'])

    def test_bearish_passage_and_boundary(self):
        f = A.DECISIONS.first_reach
        target = dict(lower=20, upper=21)
        self.assertEqual(f([dict(low=22, high=25)], target, False), (None, None))
        self.assertEqual(f([dict(low=21, high=22)], target, False)[1], 'range_intersection')
        self.assertEqual(f([dict(low=11, high=19)], target, False)[1], 'gap_beyond_zone')


class ReferenceChecks(unittest.TestCase):
    def test_first_strict_cover_matches_exhaustive_search(self):
        scan = helper('references')
        rng = random.Random(217)
        for size in (1, 2, 8, 41, 257):
            bars = []
            for _ in range(size):
                low, high = sorted(rng.choices(range(10), k=2))
                bars.append(dict(low=low, high=high, close=rng.randint(low, high)))
            for support in (True, False):
                def passes(i, j):
                    value = bars[j]['close']
                    return value > bars[i]['high'] if support else value < bars[i]['low']
                expected = [next((j for j in range(i+1, size) if passes(i, j)), None) for i in range(size)]
                self.assertEqual(scan._covers(bars, support), expected)

    def test_hypotheses_do_not_change_evidence_or_decision(self):
        p = load('pivot-example-input.json')
        before = copy.deepcopy(p)
        original = A.analyze(p)
        review = A.reference_review(p, original)
        self.assertEqual(review['status'], 'review_only')
        self.assertFalse(review['eligible_for_target_selection'])
        rows = review['frames'][0]['candidates']
        self.assertGreater(len(rows), 0)
        self.assertTrue(all(not row['automatic_confirmation_allowed'] for row in rows))
        self.assertEqual(len(set(row['candidate_id'] for row in rows)), len(rows))
        self.assertEqual(p, before)
        self.assertEqual(A.analyze(p), original)

    def test_no_hidden_truncation(self):
        p = load('pivot-example-input.json')
        old = A.MAX_LEVELS
        try:
            A.MAX_LEVELS = 1
            r = A.reference_review(p, {'issues': []})
        finally:
            A.MAX_LEVELS = old
        self.assertEqual(r['status'], 'incomplete_review')
        self.assertEqual(r['frames'][0]['status'], 'review_capacity_exceeded')
        self.assertFalse(r['frames'][0]['candidates'])

    def test_closed_prefix_invariance(self):
        p, _ = sample()
        p['as_of'] = p['series']['bars'][-2]['close_time']
        p = dict(schema_version=1, as_of=p['as_of'], series=p['series'])
        q = copy.deepcopy(p)
        q['series']['bars'][-1].update(open='99', low='98', high='100', close='99')
        self.assertEqual(A.reference_review(p), A.reference_review(q))


class ResearchChecks(unittest.TestCase):
    def test_reference_prices_only_allow_review(self):
        for basis in ('aggregate_reference', 'indicative_quote'):
            q = fixture()
            q['series']['price_basis'] = q['instrument']['price_basis'] = basis
            r = R.run(q)
            self.assertEqual(r['status'], 'unsupported')
            self.assertEqual(r['issues'][0]['code'], 'non_executable_reference_price_basis')
            self.assertEqual(R.analyze_with_instrument(q)['status'], 'analysis_with_limits')

    def test_first_open_is_strictly_after_receipt(self):
        q = fixture()
        late(q['series']['bars'][30])
        self.assertFalse(R.run(q)['trades'])
        q['timing_policy'] = 'first_open_after_receipt'
        r = R.run(q)
        self.assertEqual(r['trades'][0]['entry_index'], 32)
        row = r['receipt_observations'][0]
        self.assertEqual(row['first_later_open'], q['series']['bars'][32]['open_time'])
        self.assertFalse(row['synthetic_fill'])
        self.assertTrue(row['waiting_prefix_available'])

    def test_missing_wait_interval_blocks_entry(self):
        q = fixture()
        q['timing_policy'] = 'first_open_after_receipt'
        for i in (30, 31):
            late(q['series']['bars'][i])
        r = R.run(q)
        self.assertFalse(r['receipt_observations'][0]['waiting_prefix_available'])
        self.assertEqual(r['rejected']['unobserved_waiting_interval'], 1)
        self.assertFalse(r['trades'])

    def test_barrier_during_wait_retires_setup(self):
        q = fixture()
        q['timing_policy'] = 'first_open_after_receipt'
        q['series']['bars'][31]['high'] = '111'
        r = R.run(q)
        self.assertEqual(r['rejected']['barrier_reached_while_waiting'], 1)
        self.assertFalse(r['trades'])

    def test_mismatched_policy(self):
        q = fixture()
        q['timing_policy'] = 'nearest_price'
        self.assertEqual(R.run(q)['issues'][0]['code'], 'unsupported_timing_policy')

    def test_feed_prices_and_alignment(self):
        q = fixture()
        s = q['series']
        c = helper('compare_feeds')
        t = copy.deepcopy(s)
        t['feed_id'] = 'other'
        self.assertEqual(c.compare(s, t, q['as_of'])['status'], 'same_observed_bars')
        t['bars'][-1]['low'] = '101'
        drift = c.compare(s, t, q['as_of'])
        self.assertEqual(drift['ohlc_differences'], 1)
        self.assertFalse(drift['interchangeable_for_execution'])
        t['bars'].pop()
        self.assertIsNone(c.compare(s, t, q['as_of'])['classification_changes'])
        t['price_basis'] = 'mid'
        with self.assertRaisesRegex(c.A.InputIssue, 'incompatible_comparison_price_basis'):
            c.compare(s, t, q['as_of'])


class InterfaceChecks(unittest.TestCase):
    def invoke(self, source, *args):
        return subprocess.run([sys.executable, '-B', str(SKILL / 'scripts/analyze.py'), '-', *args],
                              input=source, capture_output=True, encoding='utf-8')

    def test_compact_cli_matches_full_report(self):
        p = load('analysis-watch-synthetic-input.json')
        full = A.analyze(p)
        proc = self.invoke(json.dumps(p), '--compact')
        self.assertEqual(proc.returncode, 0, proc.stderr)
        view = json.loads(proc.stdout)
        self.assertEqual(view['decision'], full['decision'])
        self.assertEqual(view['full_analysis_sha256'], W.digest(full))
        self.assertNotIn('candles', view)
        self.assertIn('roles', view)

    def test_invalid_cli_fails_closed(self):
        for source in ('[]', '{"a":1,"a":2}', '{bad'):
            proc = self.invoke(source, '--compact')
            self.assertEqual(proc.returncode, 2, proc.stderr)
            view = json.loads(proc.stdout)
            self.assertFalse(view['decision']['ready'])
            self.assertEqual(view['decision']['state'], 'insufficient_evidence')

    def test_reference_cli_opt_in(self):
        proc = self.invoke(json.dumps(load('pivot-example-input.json')), '--references')
        self.assertEqual(proc.returncode, 0, proc.stderr)
        self.assertFalse(json.loads(proc.stdout)['reference_review']['eligible_for_target_selection'])

    def test_language_and_reference_links(self):
        for p in SKILL.rglob('*'):
            if not p.is_file() or p.suffix not in {'.py','.md','.json','.yaml','.pine','.mq4','.mq5','.mqh'}:
                continue
            s = p.read_text(encoding='utf-8-sig')
            if p.suffix == '.json':
                s = json.dumps(json.loads(s), ensure_ascii=False)
            self.assertNotRegex(s, r'[\u0600-\u06ff]|\.fa\.md', str(p))
            if p.suffix == '.md':
                for ref in re.findall(r'\]\(([^)]+)\)', s):
                    if '://' not in ref:
                        self.assertTrue((p.parent / ref).is_file(), (p.name, ref))


if __name__ == '__main__':
    unittest.main()
