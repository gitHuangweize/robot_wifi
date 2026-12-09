# coding=utf-8
import unittest

from mylib.iperf_direction_util import direction_label, resolve_iperf_directions


class IperfDirectionUtilTests(unittest.TestCase):
    def test_both_default(self):
        self.assertEqual(resolve_iperf_directions(True, True), ['rx', 'tx'])
        self.assertEqual(resolve_iperf_directions(True, True, ''), ['rx', 'tx'])

    def test_rx_only(self):
        self.assertEqual(resolve_iperf_directions(True, False), ['rx'])
        self.assertEqual(resolve_iperf_directions(True, False, 'rx'), ['rx'])
        self.assertEqual(resolve_iperf_directions(True, False, 'tx'), [])

    def test_tx_only(self):
        self.assertEqual(resolve_iperf_directions(False, True), ['tx'])
        self.assertEqual(resolve_iperf_directions(False, True, 'tx'), ['tx'])
        self.assertEqual(resolve_iperf_directions(False, True, 'rx'), [])

    def test_none_returns_empty(self):
        self.assertEqual(resolve_iperf_directions(False, False), [])

    def test_direction_label(self):
        self.assertEqual(direction_label(['rx', 'tx']), 'rx+tx')
        self.assertEqual(direction_label(['rx']), 'rx')
        self.assertEqual(direction_label(['tx']), 'tx')


if __name__ == '__main__':
    unittest.main()
