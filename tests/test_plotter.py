# coding=utf-8
import os
import tempfile
import unittest

from monitor.plot_demo import build_demo_dataset, resolve_demo_series, write_demo_fixtures
from monitor.plot_summary import (
    build_point_series_matrix,
    series_label,
    summarize_run,
    summarize_runs,
    write_summary_csv,
)
from monitor.link_rate import link_rate_series, resolve_negotiated_mbps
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
            {'start': 2, 'end': 2, 'mbps': 1},
        ])
        self.assertEqual(len(rows), 2)
        self.assertAlmostEqual(rows[0]['throughput_mbps'], 100.0)

    def test_detect_roam_events(self):
        nic = [
            {'epoch': 1000, 'timestamp': 't0', 'bssid': 'aa:aa'},
            {'epoch': 1001, 'timestamp': 't1', 'bssid': 'aa:aa'},
            {'epoch': 1002, 'timestamp': 't2', 'bssid': 'bb:bb'},
        ]
        events = detect_roam_events(nic)
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['after'], 'bb:bb')

    def test_resolve_negotiated_mbps(self):
        nic = [
            {'link_tx_mbps': 100, 'link_rx_mbps': 200},
            {'link_tx_mbps': 300, 'link_rx_mbps': 400},
            {'link_tx_mbps': 500, 'link_rx_mbps': 600},
        ]
        # 有实时采样时优先中位数，测速前读数仅作兜底
        self.assertEqual(resolve_negotiated_mbps(nic, preferred=866), 300.0)
        self.assertEqual(resolve_negotiated_mbps(nic, direction='rx'), 300.0)
        self.assertEqual(resolve_negotiated_mbps(nic, direction='tx'), 400.0)
        self.assertEqual(resolve_negotiated_mbps([], preferred=866), 866.0)

    def test_link_rate_series(self):
        nic = [
            {'epoch': 1000, 'link_tx_mbps': 433, 'link_rx_mbps': 200},
            {'epoch': 1001, 'link_tx_mbps': 866, 'link_rx_mbps': 400},
            {'epoch': 1002, 'link_tx_mbps': '', 'link_rx_mbps': 0},
        ]
        points = link_rate_series(nic, direction='rx', t0=1000)
        self.assertEqual(points, [(0.0, 433.0), (1.0, 866.0)])

    def test_plot_writes_png(self):
        data = build_demo_dataset(seconds=12)
        with tempfile.TemporaryDirectory() as tmp:
            out = os.path.join(tmp, 'demo_monitor.png')
            path = MonitorPlotter().plot(
                nic_samples=data['nic'], iperf_intervals=data['intervals'],
                events=data['events'], output_path=out, title='unit-test', t0=data['t0'],
                link_rate_mbps=866, direction='rx',
            )
            self.assertTrue(os.path.exists(path))
            self.assertGreater(os.path.getsize(path), 1000)

    def test_series_label_and_matrix(self):
        self.assertEqual(series_label({'device': 'A', 'stage': '智能天线开'}), 'A-智能天线开')
        self.assertEqual(series_label({'device': 'B', 'stage': ''}), 'B')
        rows = [
            {
                'device': 'A', 'stage': '开', 'point': 'P1', 'direction': 'rx',
                'avg_mbps': 100, 'max_mbps': 120, 'link_mbps': 433, 'avg_rssi': -45,
            },
            {
                'device': 'A', 'stage': '开', 'point': 'P2', 'direction': 'rx',
                'avg_mbps': 90, 'max_mbps': 110, 'link_mbps': 433, 'avg_rssi': -50,
            },
            {
                'device': 'B', 'stage': '关', 'point': 'P1', 'direction': 'rx',
                'avg_mbps': 120, 'max_mbps': 140, 'link_mbps': 866, 'avg_rssi': -40,
            },
            {
                'device': 'B', 'stage': '关', 'point': 'P2', 'direction': 'rx',
                'avg_mbps': 110, 'max_mbps': 130, 'link_mbps': 866, 'avg_rssi': -48,
            },
            {
                'device': 'A', 'stage': '开', 'point': 'P1', 'direction': 'tx',
                'avg_mbps': 80, 'max_mbps': 90, 'link_mbps': 433, 'avg_rssi': -46,
            },
        ]
        _, _, link_matrix = build_point_series_matrix(rows, 'link_mbps', 'rx')
        self.assertAlmostEqual(link_matrix['A-开'][0], 433.0)
        self.assertAlmostEqual(link_matrix['B-关'][1], 866.0)
        points, series, matrix = build_point_series_matrix(rows, 'avg_mbps', 'rx')
        self.assertEqual(points, ['P1', 'P2'])
        self.assertEqual(series, ['A-开', 'B-关'])
        self.assertAlmostEqual(matrix['A-开'][0], 100.0)
        self.assertAlmostEqual(matrix['B-关'][1], 110.0)
        _, _, max_matrix = build_point_series_matrix(rows, 'max_mbps', 'rx')
        self.assertAlmostEqual(max_matrix['A-开'][0], 120.0)
        rssi_points, _, rssi_matrix = build_point_series_matrix(rows, 'avg_rssi', None)
        self.assertEqual(rssi_points, ['P1', 'P2'])
        self.assertAlmostEqual(rssi_matrix['A-开'][0], -45.5)

    def test_summarize_run(self):
        data = build_demo_dataset(
            seconds=15, point='P1', device='A', stage='智能天线开', round_no=2,
        )
        data['png'] = 'x.png'
        data['direction'] = 'rx'
        data['negotiated_mbps'] = 433
        row = summarize_run(data)
        self.assertEqual(row['stage'], '智能天线开')
        self.assertTrue(row['avg_mbps'])
        # demo nic 全程 866，汇总优先用实时采样中位数
        self.assertEqual(row['link_mbps'], 866.0)

    def test_resolve_demo_series_two_lines(self):
        antenna, title_a = resolve_demo_series('antenna')
        device, title_b = resolve_demo_series('device')
        self.assertEqual(len(antenna), 2)
        self.assertEqual(len(device), 2)
        self.assertIn('开/关', title_a)
        self.assertIn('A/B', title_b)

    def test_write_demo_fixtures(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = write_demo_fixtures(
                tmp, prefix='sim',
                points=('点位1', '点位2'),
                compare='antenna',
                rounds=1, seconds=10,
            )
            # 2点 × 2线 × 1轮 × 2方向 = 8
            self.assertEqual(paths['runs'], 8)
            for key in ('summary_csv', 'summary_json', 'summary_png', 'png'):
                self.assertTrue(os.path.exists(paths[key]), key)
            self.assertGreater(os.path.getsize(paths['summary_png']), 1000)
            rows = summarize_runs([{
                **build_demo_dataset(seconds=8, point='P', device='A', stage='开'),
                'png': 'a.png',
            }])
            self.assertTrue(os.path.exists(
                write_summary_csv(rows, os.path.join(tmp, 'extra_summary.csv'))
            ))


if __name__ == '__main__':
    unittest.main()
