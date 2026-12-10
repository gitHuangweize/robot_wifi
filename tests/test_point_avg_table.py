# coding=utf-8
import csv
import os
import tempfile
import unittest

from monitor.point_avg_table import build_point_avg_table, write_point_avg_csv
from monitor.summary_builder import build_monitor_dir_summary
from tests.test_summary_builder import _write_run


class PointAvgTableTests(unittest.TestCase):
    def test_build_point_avg_table_order(self):
        rows = [
            {'point': 'test10', 'stage': '改参后', 'avg_mbps': 80, 'direction': 'tx'},
            {'point': 'test1', 'stage': '原始', 'avg_mbps': 100, 'direction': 'tx'},
            {'point': 'test1', 'stage': '改参后', 'avg_mbps': 90, 'direction': 'tx'},
            {'point': 'test2', 'stage': '原始', 'avg_mbps': 70, 'direction': 'tx'},
        ]
        headers, table = build_point_avg_table(rows)
        self.assertEqual(headers, ['平均速率', '原始', '改参后'])
        self.assertEqual([row['平均速率'] for row in table], ['test1', 'test2', 'test10'])
        self.assertEqual(table[0]['原始'], 100)
        self.assertEqual(table[0]['改参后'], 90)
        self.assertEqual(table[1]['原始'], 70)
        self.assertEqual(table[1]['改参后'], '')

    def test_write_and_summary_hook(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_run(
                tmp, 't1_raw_tx', point='test1', stage='原始',
                device='A', direction='tx',
            )
            _write_run(
                tmp, 't1_new_tx', point='test1', stage='改参后',
                device='A', direction='tx',
            )
            _write_run(
                tmp, 't2_raw_tx', point='test2', stage='原始',
                device='A', direction='tx',
            )
            path = write_point_avg_csv(
                [
                    {'point': 'test2', 'stage': '原始', 'avg_mbps': 1},
                    {'point': 'test1', 'stage': '改参后', 'avg_mbps': 2},
                    {'point': 'test1', 'stage': '原始', 'avg_mbps': 3},
                ],
                os.path.join(tmp, 'avg.csv'),
            )
            with open(path, encoding='utf-8-sig') as f:
                data = list(csv.DictReader(f))
            self.assertEqual(data[0]['平均速率'], 'test1')
            self.assertEqual(float(data[0]['原始']), 3)
            self.assertEqual(float(data[0]['改参后']), 2)
            result = build_monitor_dir_summary(tmp, prefix='campaign')
            self.assertTrue(os.path.isfile(result['point_avg_csv']))


if __name__ == '__main__':
    unittest.main()
