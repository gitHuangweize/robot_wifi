# coding=utf-8
import os
import tempfile
import unittest

from monitor.plotter import (
    MonitorPlotter,
    detect_roam_events,
    normalize_iperf_intervals,
)


class PlotterHelperTests(unittest.TestCase):
    def test_normalize_iperf_intervals(self):
        rows = normalize_iperf_intervals([
            {'sum': {'start': 0, 'end': 1, 'bits_per_second': 100e6}},
            {'start_sec': 1, 'end_sec': 2, 'throughput_mbps': 80},
            {'start': 2, 'end': 2, 'mbps': 1},  # invalid
        ])
        self.assertEqual(len(rows), 2)
        self.assertAlmostEqual(rows[0]['throughput_mbps'], 100.0)
        self.assertAlmostEqual(rows[1]['mid_sec'], 1.5)

    def test_detect_roam_events(self):
        nic = [
            {'epoch': 1000, 'timestamp': 't0', 'bssid': 'aa:aa'},
            {'epoch': 1001, 'timestamp': 't1', 'bssid': 'aa:aa'},
            {'epoch': 1002, 'timestamp': 't2', 'bssid': 'bb:bb'},
        ]
        events = detect_roam_events(nic)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['type'], 'roam')
        self.assertEqual(events[0]['before'], 'aa:aa')
        self.assertEqual(events[0]['after'], 'bb:bb')

    def test_plot_writes_png(self):
        t0 = 1_700_000_000.0
        nic = [
            {'epoch': t0 + i, 'timestamp': f't{i}', 'rssi_dbm': -50 - i,
             'bssid': 'aa:aa' if i < 3 else 'bb:bb'}
            for i in range(6)
        ]
        intervals = [
            {'start': float(i), 'end': float(i + 1), 'mbits_per_second': 200 - i * 5}
            for i in range(6)
        ]
        events = [{
            'type': 'state_change',
            'timestamp': '',
            'epoch': t0 + 2.5,
            'changed_fields': {
                'tx_ant': {'before': '65535', 'after': '1'},
                'rx_ant': {'before': '65535', 'after': '1'},
            },
            'parsed_fields': {'tx_ant': '1', 'rx_ant': '1'},
        }]
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, 'demo_monitor.png')
            path = MonitorPlotter().plot(
                nic_samples=nic,
                iperf_intervals=intervals,
                events=events,
                output_path=out,
                title='unit-test',
                t0=t0,
            )
            self.assertTrue(os.path.exists(path))
            self.assertGreater(os.path.getsize(path), 1000)


if __name__ == '__main__':
    unittest.main()
