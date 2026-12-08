# coding=utf-8
import unittest

from mylib.wifi_rssi_util import ssid_matches


class WifiRssiUtilTest(unittest.TestCase):
    def test_ssid_matches_exact(self):
        self.assertTrue(ssid_matches('AP-5G', 'AP-5G'))

    def test_ssid_matches_contains(self):
        self.assertTrue(ssid_matches('!!ap-hyj-5G-ROAM-TEST', 'ap-hyj-5G'))

    def test_ssid_mismatch(self):
        self.assertFalse(ssid_matches('A', 'B'))
        self.assertFalse(ssid_matches('', 'A'))
        self.assertFalse(ssid_matches('A', ''))


if __name__ == '__main__':
    unittest.main()
