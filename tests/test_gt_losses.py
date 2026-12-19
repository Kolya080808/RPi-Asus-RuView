"""Isolated loss and coverage checks for the offline GT sensitivity study."""
from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import check_gt_losses as loss


def frames(missing=()):
    return [(100_000 + i * 200_000, (float(i),)) for i in range(15) if i not in missing]


class LossTests(unittest.TestCase):
    def test_middle_gap_keeps_only_adjacent_pairs(self):
        rows = frames([7])
        self.assertIsNone(loss.score(0, rows, False))
        # Six zero steps before, six unit steps after. A gap-spanning
        # difference would change the median from 0.5 to 1.
        levels = [(t, (0 if i < 7 else i,)) for i, (t, _) in enumerate(rows)]
        result = loss.score(0, levels, True)
        self.assertEqual(result.movement, .5)
        self.assertEqual(result.profile, (5.0,))

    def test_reject_multiple_long_and_edge_gaps(self):
        for rows in (frames([4, 7]), frames([3, 4]), frames([0, 1]), []):
            self.assertIsNone(loss.score(0, rows, True))
        shifted = [(t + (60_000 if t > 1_500_000 else 0), v) for t, v in frames([7])]
        self.assertIsNone(loss.score(0, shifted, True))
        unordered = frames()
        unordered[5], unordered[6] = unordered[6], unordered[5]
        with self.assertRaises(ValueError):
            loss.score(0, unordered, True)

    def test_boundary_loss_does_not_force_rejection(self):
        for i in (0, 14):
            self.assertEqual(loss.score(0, frames([i]), True), loss.score(0, frames([i]), False))

    def test_each_deletion_is_independent(self):
        groups = {name: {t: frames() for t in (36, 39, 42)} for name in ('AX56', 'AX58')}
        reference = {name: [1] for name in groups}
        strict = loss.simulate(groups, False, .5, reference, 'same')
        tolerant = loss.simulate(groups, True, .5, reference, 'same')
        self.assertEqual(strict['all']['trials'], 90)
        self.assertEqual(strict['during_action']['crossing'], 64)
        self.assertEqual(tolerant['all']['crossing'], 90)
        self.assertEqual(groups['AX56'][39], frames())

    def test_calibration_required(self):
        with self.assertRaises(ValueError):
            loss.analyze([], [], None)
