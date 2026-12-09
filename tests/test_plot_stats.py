# coding=utf-8
import unittest

from monitor.plot_stats import throughput_avg_max, title_with_thr_stats


class PlotStatsTests(unittest.TestCase):
    def test_throughput_avg_max(self):
        avg, mx = throughput_avg_max([100, 200, 300])
        self.assertAlmostEqual(avg, 200.0)
        self.assertEqual(mx, 300.0)
        self.assertEqual(throughput_avg_max([]), (None, None))

    def test_title_with_thr_stats(self):
        self.assertEqual(
            title_with_thr_stats('点位1 rx', 272.15, 289.0),
            '点位1 rx  ·  平均 272.1 / 最大 289.0 Mbps',
        )
        self.assertEqual(title_with_thr_stats('demo', None, None), 'demo')


if __name__ == '__main__':
    unittest.main()
