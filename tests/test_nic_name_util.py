# coding=utf-8
import unittest

from mylib.nic_name_util import (
    is_virtual_nic_name,
    is_wireless_nic_name,
    pick_preferred_nic_index,
)


class NicNameUtilTest(unittest.TestCase):
    def test_wireless_real_adapters(self):
        self.assertTrue(is_wireless_nic_name('Intel(R) Wi-Fi 6E AX211'))
        self.assertTrue(is_wireless_nic_name('MediaTek Wi-Fi 7 MT7925'))
        self.assertTrue(is_wireless_nic_name('Realtek 802.11ac NIC'))
        self.assertTrue(is_wireless_nic_name('WLAN 无线网络适配器'))
        self.assertTrue(is_wireless_nic_name('Ugreen WiFi7 Wireless USB NIC'))
        self.assertTrue(is_wireless_nic_name('Edimax AC1200 Wireless LAN USB Adapter'))

    def test_exclude_virtual_and_wired(self):
        self.assertTrue(is_virtual_nic_name('Wintun Userspace Tunnel'))
        self.assertFalse(is_wireless_nic_name('Wintun Userspace Tunnel'))
        self.assertFalse(is_wireless_nic_name('Microsoft Wi-Fi Direct Virtual Adapter'))
        self.assertFalse(is_wireless_nic_name('Intel(R) Ethernet Connection I219-V'))
        self.assertFalse(is_wireless_nic_name(''))

    def test_pick_preferred_nic_index(self):
        names = ['Intel Wi-Fi 6 AX201', 'MediaTek WiFi7 Adapter', 'WLAN']
        self.assertEqual(pick_preferred_nic_index(names), 1)
        self.assertEqual(pick_preferred_nic_index(['WLAN']), 0)
        self.assertEqual(pick_preferred_nic_index([]), -1)


if __name__ == '__main__':
    unittest.main()
