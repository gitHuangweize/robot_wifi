# coding=utf-8
import unittest

from monitor.wlan_api import normalize_rssi_raw


class NormalizeRssiTests(unittest.TestCase):
    def test_ndis_dbm_negative(self):
        dbm, source, note = normalize_rssi_raw(-67)
        self.assertEqual(dbm, -67.0)
        self.assertEqual(source, 'wlanapi_dbm')
        self.assertIn('NDIS', note)

    def test_intel_or_cisco_index_0_100(self):
        # 本机 Intel AC 3168 常见返回 ~28；ONU 侧约 -80
        dbm, source, _ = normalize_rssi_raw(28)
        self.assertEqual(dbm, -67.0)
        self.assertEqual(source, 'wlanapi_index_0_100')

    def test_u8_style(self):
        dbm, source, _ = normalize_rssi_raw(200)
        # 200 -> signed -56, then -56-50 = -106
        self.assertEqual(dbm, -106.0)
        self.assertEqual(source, 'wlanapi_u8_signed')

    def test_zero_and_invalid(self):
        self.assertIsNone(normalize_rssi_raw(0)[0])
        self.assertIsNone(normalize_rssi_raw(1000)[0])
        self.assertIsNone(normalize_rssi_raw(None)[0])


if __name__ == '__main__':
    unittest.main()
