# coding=utf-8
import unittest

from monitor.wlan_select import (
    parse_netsh_wlan_interface_list,
    parse_netsh_wlan_interfaces,
    select_wlan_interface,
)


DUAL_IFACES = """
系统上有 2 个接口:

    名称                        : WLAN 6
   描述                 : Intel(R) Wi-Fi 6 AX201 160MHz
   状态                       : 已连接
    SSID                        : ZGB-5G-EF04
   AP BSSID                    : b8:b7:db:5c:ef:09
   信号                      : 85%
    Rssi                   : -63

    名称                        : WLAN
   描述                 : Ugreen WiFi7 Wireless USB NIC
   状态                       : 已连接
    SSID                        : aaaaaazxyHG325BE36-5G
   AP BSSID                    : 46:21:b8:28:0f:1d
   信号                      : 100%
    Rssi                   : -39
"""


class WlanSelectTests(unittest.TestCase):
    def test_parse_two_interfaces(self):
        rows = parse_netsh_wlan_interface_list(DUAL_IFACES)
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]['ssid'], 'ZGB-5G-EF04')
        self.assertEqual(rows[0]['rssi_dbm'], -63.0)
        self.assertEqual(rows[1]['ssid'], 'aaaaaazxyHG325BE36-5G')
        self.assertEqual(rows[1]['rssi_dbm'], -39.0)

    def test_select_by_ssid(self):
        rows = parse_netsh_wlan_interface_list(DUAL_IFACES)
        chosen = select_wlan_interface(rows, preferred_ssid='aaaaaazxyHG325BE36-5G')
        self.assertEqual(chosen['interface'], 'WLAN')
        self.assertEqual(chosen['rssi_dbm'], -39.0)

    def test_parse_preferred_ssid_compat(self):
        row = parse_netsh_wlan_interfaces(
            DUAL_IFACES, preferred_ssid='aaaaaazxyHG325BE36-5G',
        )
        self.assertEqual(row['ssid'], 'aaaaaazxyHG325BE36-5G')
        self.assertEqual(row['rssi_dbm'], -39.0)
        self.assertIn('Ugreen', row['description'])

    def test_default_without_ssid_keeps_first_connected(self):
        row = parse_netsh_wlan_interfaces(DUAL_IFACES)
        self.assertEqual(row['ssid'], 'ZGB-5G-EF04')


if __name__ == '__main__':
    unittest.main()
