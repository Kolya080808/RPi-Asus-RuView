"""Offline regression tests for the 75 s dual-link walk comparison."""
import json
import math
from pathlib import Path
import struct
import sys
import tempfile
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import analyze_gt_walks as walks


def fixture(sid='first', reverse=False, background=False):
    meta = dict(interface='eth6', decoder=walks.PROFILE, interval_ms=200,
                link='both', seconds=75)
    if not background:
        meta['walk'] = [{'id': p} for p in ('BA' if reverse else 'AB')]
    records = []
    for tick in range(375):
        # Vary one group's gain independently of the simulated crossing.
        level = (tick % 2 if 175 <= tick < 225 else int(tick >= 225))
        level = 0 if background else level ^ reverse
        for peer in walks.PEERS.values():
            raw = bytearray(320)
            raw[4:10] = bytes.fromhex(peer.replace(':', ''))
            timestamp = (2**32 - 400_000 + tick * 200_000 + ord(sid[0])) % 2**32
            struct.pack_into('<II', raw, 16, 0x04041004, timestamp)
            for i in range(56):
                gain = 1 + (tick + i) % 3 if i % 4 == 0 else 1
                amplitude = gain * (100 + 90 * ((i < 28) == level))
                struct.pack_into('<hh', raw, 96 + 4 * i, amplitude, 0)
            records.append(dict(seq=len(records), raw_hex=raw.hex()))
    return dict(session=dict(id=sid, status='captured', metadata=meta,
                             records=len(records), annotation_count=0),
                records=records, annotations=[], export_version=2)


class WalkMathTests(unittest.TestCase):
    def test_stride_preserves_shape_and_removes_gain(self):
        a = list(range(1, 57))
        b = [x * (1 + i % 4) for i, x in enumerate(a)]
        self.assertGreater(math.dist(walks.normalized(a, 1), walks.normalized(b, 1)), 1)
        self.assertAlmostEqual(math.dist(walks.normalized(a, 4), walks.normalized(b, 4)), 0)
        b[54] *= 2
        self.assertGreater(math.dist(walks.normalized(a, 4), walks.normalized(b, 4)), 0.1)

    def test_disjoint_prediction(self):
        a = [1] * 56
        b = [1 + i % 4 for i in range(56)]
        groups = [range(j, 28, 4) for j in range(4)]
        self.assertAlmostEqual(walks.prediction_error(a, b, groups), 0)
        b[-1] *= 2
        self.assertGreater(walks.prediction_error(a, b, groups), 0)
        with self.assertRaisesRegex(ValueError, 'target'):
            walks.prediction_error(a, [0] * 56, groups)
        with self.assertRaisesRegex(ValueError, 'training'):
            walks.prediction_error([0] * 56, b, groups)

    def test_gap_and_zero_power(self):
        samples = [dict(amplitude=[2] * 56, gap=g) for g in (False, False, True, False)]
        result = walks.transform(samples, 4)
        self.assertEqual([s['step'] for s in result], [None, 0, None, 0])
        self.assertNotIn('step', samples[0])
        for a in ([0, 1, 1, 1] * 14, [1] * 55, [math.nan] * 56):
            with self.assertRaises(ValueError):
                walks.normalized(a, 4)

    def test_no_separation_no_threshold(self):
        rows = [dict(segment='first', score=.5), dict(segment='crossing', score=.5)]
        self.assertIsNone(walks.threshold(rows))
        self.assertEqual(walks.detect(rows, None), [])

    def test_detection_ignores_schedule_and_does_not_bridge_missing_windows(self):
        rows = [dict(start=s, score=1) for s in [0, 6, 9, 15, 18, 21, 27]]
        self.assertEqual(walks.detect(rows, .5), [(6, 12), (15, 24)])
        self.assertIsNone(walks.contrast(rows, {}, [(6, 12), (15, 24)]))
        self.assertIsNone(walks.contrast(rows, {}, [(6, 12)]))
        self.assertIsNone(walks.direction(None, [1]))
        self.assertIsNone(walks.direction([1, 0], [0, 1])['relative_order'])

    def test_scoring_boundaries(self):
        self.assertEqual([walks.segment(t, False) for t in [9, 12, 30, 33, 36, 42, 45, 48, 63, 66]],
                         [None, 'first', 'first', None, 'crossing', 'crossing',
                          None, 'second', 'second', None])

    def test_conflicting_peers_abstain_even_when_joint_score_positive(self):
        rows = [dict(start=s, score=int(30 <= s < 36)) for s in range(0, 60, 3)]
        slots = {peer: {s: walks.gt.Window(s, (scale * (s >= 36),), 0)
                        for s in range(0, 60, 3)}
                 for peer, scale in [('AX56', 2), ('AX58', -1)]}
        baseline = {'AX56': [1], 'AX58': [1], 'joint': [0.8, 0.6]}
        result = walks.event_report(rows, slots, 0.5, baseline)
        self.assertEqual(result['directions']['joint']['relative_order'], 'same')
        self.assertEqual(result['directions']['AX58']['relative_order'], 'reverse')
        self.assertIsNone(result['consensus'])

    def test_profile_change_with_only_one_event_and_two_windows_per_side(self):
        rows = [dict(start=s) for s in (9, 12, 30, 33, 42, 45)]
        slots = {'AX56': {s: walks.gt.Window(s, (1,), 0) for s in (9, 12, 42, 45)}}
        self.assertIsNone(walks.contrast(rows, slots, [(30, 36)]))
        slots['AX56'][45] = walks.gt.Window(45, (2,), 0)
        self.assertEqual(walks.contrast(rows, slots, [(30, 36)]), [1])


class WalkExportTests(unittest.TestCase):
    def setUp(self):
        folder = tempfile.TemporaryDirectory()
        self.addCleanup(folder.cleanup)
        self.root = Path(folder.name)

    def save(self, data):
        path = self.root / (data['session']['id'] + '.json')
        path.write_text(json.dumps(data), encoding='utf-8')
        return path

    def test_wrapped_timer_reverse_and_background(self):
        first = self.save(fixture())
        second = self.save(fixture('second', reverse=True))
        bg = self.save(fixture('background', background=True))
        report = walks.analyze([first, second], bg)
        calibration, test, control = [r['methods'][4] for r in report['sessions']]
        self.assertEqual(calibration['cutoff'], test['cutoff'])
        self.assertEqual(test['events'], [(36, 45)])
        self.assertEqual(test['comparison']['consensus'], 'reverse')
        self.assertEqual(test['shifted'][2]['consensus'], 'reverse')
        self.assertEqual(test['shifted'][2]['events'], [(35, 44)])
        self.assertEqual(test['summary']['crossing']['above'], 3)
        self.assertEqual(test['locations']['AX56']['correct'], 13)
        self.assertEqual(control['events'], [])
        self.assertEqual(control['summary']['background']['count'], 20)
        json.dumps(report, allow_nan=False)

    def test_reject_conflicting_identity_or_bytes(self):
        first = self.save(fixture())
        duplicate = fixture()
        duplicate['session']['id'] = 'renamed'
        with self.assertRaisesRegex(ValueError, 'overlapping'):
            walks.analyze([first, self.save(duplicate)])
        other = fixture('other')
        other['session']['metadata']['walk'][1]['id'] = 'C'
        with self.assertRaisesRegex(ValueError, 'Changed reference'):
            walks.analyze([first, self.save(other)])

    def test_reject_wrong_profile_or_inconsistent_export(self):
        data = fixture()
        for key, value in [('decoder', 'unknown'), ('interval_ms', 100), ('link', 'AX56'),
                           ('walk', [{'id': 'A'}, {'id': 'A'}])]:
            bad = json.loads(json.dumps(data))
            bad['session']['metadata'][key] = value
            with self.subTest(key=key), self.assertRaises(ValueError):
                walks.load(self.save(bad))
        with self.assertRaisesRegex(ValueError, 'background'):
            walks.load(self.save(data), background=True)
        data['records'][3]['seq'] = 8
        with self.assertRaisesRegex(ValueError, 'invalid index'):
            walks.load(self.save(data))

    def test_missing_peer_and_background_limits(self):
        data = fixture()
        data['records'] = data['records'][:1]
        data['session']['records'] = 1
        with self.assertRaisesRegex(ValueError, 'Both peers'):
            walks.load(self.save(data))
        for offset in (math.inf, -1, math.nan, 5):
            with self.assertRaises(ValueError):
                walks.analyze([self.root / 'absent'], offset=offset)
