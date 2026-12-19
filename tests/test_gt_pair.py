"""Offline safeguards for the two-peer GT recorder."""
from pathlib import Path
import struct
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import gt_pair


def frame(name, tick):
    raw = bytearray(2048)
    raw[4:10] = bytes.fromhex(gt_pair.PEERS[name].replace(':', ''))
    struct.pack_into('<I', raw, 20, tick)
    return bytes(raw)


class PairTests(unittest.TestCase):
    def test_missing_peer_sample_does_not_shift_clock(self):
        rows = [frame('AX56', 2**32 - 200), frame('AX58', 2**32 - 100),
                frame('AX58', 199900), frame('AX56', 399800)]
        result = gt_pair.split(rows)
        self.assertEqual([t for _, t, _ in result['AX58']], [100, 200100])
        self.assertEqual(result['AX56'][1], (3, 400000, rows[3]))

    def test_rejects_mixed_or_partial_streams(self):
        for bad in (bytes(2048), frame('AX56', 11)[:320], frame('AX58', 9)):
            with self.subTest(length=len(bad)), self.assertRaisesRegex(ValueError, 'at 1'):
                gt_pair.split([frame('AX56', 10), bad])

    def test_dual_script_checks_both_peers_before_start(self):
        script = gt_pair.router_script(20, 200, dual=True)
        for addr in gt_pair.PEERS.values():
            self.assertLess(script.index("grep -qi '" + addr + "'"), script.index('trap cleanup'))
            self.assertIn('csimon del ' + addr, script)
            self.assertLess(script.index('csimon add ' + addr), script.index('csimon enable'))
        self.assertIn('csimon disable\nsleep 1', script.split('wait "$sleeper_pid"')[-1])
