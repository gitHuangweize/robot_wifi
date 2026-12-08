# coding=utf-8
import csv
import json
import os
import tempfile
import unittest

from monitor.summary_builder import (
    build_monitor_dir_summary,
    collect_monitor_runs,
    filter_compare_rows,
    load_run_from_prefix,
)


def _write_run(tmp, prefix, *, point, stage, device, direction, round_no=1):
    nic_path = os.path.join(tmp, f'{prefix}_monitor.csv')
    with open(nic_path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=['timestamp', 'epoch', 'rssi_dbm', 'bssid'])
        writer.writeheader()
        writer.writerow({
            'timestamp': 't0', 'epoch': '1000', 'rssi_dbm': '-45', 'bssid': 'aa:aa',
        })
        writer.writerow({
            'timestamp': 't1', 'epoch': '1001', 'rssi_dbm': '-50', 'bssid': 'bb:bb',
        })
    with open(os.path.join(tmp, f'{prefix}_iperf.json'), 'w', encoding='utf-8') as f:
        json.dump({
            'intervals': [
                {'sum': {'start': 0, 'end': 1, 'mbits_per_second': 200}},
                {'sum': {'start': 1, 'end': 2, 'mbits_per_second': 180}},
            ]
        }, f)
    with open(os.path.join(tmp, f'{prefix}_events.json'), 'w', encoding='utf-8') as f:
        json.dump([{
            'type': 'antenna_initial',
            'parsed_fields': {'tx_ant': '1', 'rx_ant': '1'},
        }], f)
    with open(os.path.join(tmp, f'{prefix}_meta.json'), 'w', encoding='utf-8') as f:
        json.dump({
            'point': point, 'stage': stage, 'device': device,
            'direction': direction, 'round': round_no, 'band': '5G',
        }, f, ensure_ascii=False)
    # 空 png 占位即可；汇总图会重新生成
    with open(os.path.join(tmp, f'{prefix}_monitor.png'), 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n')


class SummaryBuilderTests(unittest.TestCase):
    def test_filter_setup_stage(self):
        rows = [
            {'stage': 'auto-初始', 'avg_mbps': 1},
            {'stage': '智能天线开', 'avg_mbps': 2},
            {'stage': '智能天线关', 'avg_mbps': 3},
            {'stage': 'auto-回切', 'avg_mbps': 4},
            {'stage': '原始', 'avg_mbps': 5},
            {'stage': '改参后', 'avg_mbps': 6},
        ]
        kept = filter_compare_rows(rows)
        self.assertEqual(
            [r['stage'] for r in kept],
            ['智能天线开', '智能天线关', '原始', '改参后'],
        )

    def test_build_monitor_dir_summary(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_run(
                tmp, 'p1_on_rx', point='点位1', stage='智能天线开',
                device='A', direction='rx',
            )
            _write_run(
                tmp, 'p1_off_rx', point='点位1', stage='智能天线关',
                device='A', direction='rx',
            )
            _write_run(
                tmp, 'p1_on_tx', point='点位1', stage='智能天线开',
                device='A', direction='tx',
            )
            _write_run(
                tmp, 'p1_off_tx', point='点位1', stage='智能天线关',
                device='A', direction='tx',
            )
            _write_run(
                tmp, 'p1_auto', point='点位1', stage='auto-初始',
                device='A', direction='rx',
            )
            runs = collect_monitor_runs(tmp)
            self.assertEqual(len(runs), 5)
            run = load_run_from_prefix(tmp, 'p1_on_rx')
            self.assertEqual(run['point'], '点位1')
            result = build_monitor_dir_summary(tmp, prefix='campaign')
            self.assertEqual(result['runs'], 5)
            self.assertTrue(os.path.isfile(result['summary_csv']))
            self.assertTrue(os.path.isfile(result['summary_json']))
            self.assertTrue(os.path.isfile(result['summary_png']))
            self.assertGreater(os.path.getsize(result['summary_png']), 1000)
            self.assertEqual(sorted(result['series']), ['A-智能天线关', 'A-智能天线开'])


if __name__ == '__main__':
    unittest.main()
