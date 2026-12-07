# coding=utf-8
import os
import tempfile
import unittest

from monitor.plot_demo import build_demo_dataset, write_demo_fixtures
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
        data = build_demo_dataset(seconds=12)
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, 'demo_monitor.png')
            path = MonitorPlotter().plot(
                nic_samples=data['nic'],
                iperf_intervals=data['intervals'],
                events=data['events'],
                output_path=out,
                title='unit-test',
                t0=data['t0'],
            )
            self.assertTrue(os.path.exists(path))
            self.assertGreater(os.path.getsize(path), 1000)

    def test_write_demo_fixtures(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_demo_fixtures(tmp, prefix='sim')
            for key in ('nic_csv', 'events_json', 'iperf_json', 'png'):
                self.assertTrue(os.path.exists(paths[key]), key)
            self.assertGreater(os.path.getsize(paths['png']), 1000)
            with open(paths['events_json'], encoding='utf-8') as f:
                self.assertIn('tx_ant', f.read())


if __name__ == '__main__':
    unittest.main()
