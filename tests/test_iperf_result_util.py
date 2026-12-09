# coding=utf-8
import unittest

from mylib.iperf_result_util import iperf_log_has_final_summary, parse_sum_receiver_mbps


class IperfResultUtilTests(unittest.TestCase):
    def test_parse_mbits_and_gbits(self):
        mbits = '''
[SUM]   0.00-30.00  sec  1.02 GBytes   287 Mbits/sec                  receiver
'''
        gbits = '''
[SUM]   0.00-30.00  sec  12.5 GBytes  3.58 Gbits/sec                  receiver
'''
        self.assertAlmostEqual(parse_sum_receiver_mbps(mbits), 287.0)
        self.assertAlmostEqual(parse_sum_receiver_mbps(gbits), 3580.0)

    def test_parse_without_receiver_returns_none(self):
        text = '[SUM]   0.00-1.00   sec  447 MBytes  3.75 Gbits/sec\n'
        self.assertIsNone(parse_sum_receiver_mbps(text))
        self.assertFalse(iperf_log_has_final_summary(text))

    def test_final_summary_detected(self):
        text = '[SUM]   0.00-30.00  sec  1.02 GBytes   287 Mbits/sec                  receiver\n'
        self.assertTrue(iperf_log_has_final_summary(text))


if __name__ == '__main__':
    unittest.main()
