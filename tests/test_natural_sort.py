# coding=utf-8
import os
import tempfile
import unittest

from monitor.natural_sort import natural_sort_key
from monitor.plot_summary import build_point_series_matrix
from monitor.summary_builder import discover_monitor_prefixes


class NaturalSortTests(unittest.TestCase):
    def test_test_points_natural_order(self):
        names = ['test10', 'test2', 'test1', 'test16', 'test9']
        self.assertEqual(
            sorted(names, key=natural_sort_key),
            ['test1', 'test2', 'test9', 'test10', 'test16'],
        )

    def test_discover_prefixes_natural_order(self):
        with tempfile.TemporaryDirectory() as tmp:
            for name in ('test10_x_monitor.csv', 'test2_x_monitor.csv', 'test1_x_monitor.csv'):
                open(os.path.join(tmp, name), 'w', encoding='utf-8').close()
            prefixes = discover_monitor_prefixes(tmp)
            self.assertEqual(
                [p.split('_', 1)[0] for p in prefixes],
                ['test1', 'test2', 'test10'],
            )

    def test_build_point_series_matrix_sorts_points(self):
        rows = [
            {'point': 'test10', 'device': 'A', 'direction': 'tx', 'avg_mbps': 1},
            {'point': 'test2', 'device': 'A', 'direction': 'tx', 'avg_mbps': 2},
            {'point': 'test1', 'device': 'A', 'direction': 'tx', 'avg_mbps': 3},
        ]
        points, _, _ = build_point_series_matrix(rows, 'avg_mbps', 'tx')
        self.assertEqual(points, ['test1', 'test2', 'test10'])


if __name__ == '__main__':
    unittest.main()
