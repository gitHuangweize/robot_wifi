# coding=utf-8
import unittest

from mylib.nic_ip_util import (
    find_ips_for_adapter,
    iter_ipv4,
    parse_ipconfig_ipv4_blocks,
    same_segment_ip,
)


IPCONFIG_SAMPLE = """
无线局域网适配器 WLAN:

   连接特定的 DNS 后缀 . . . . . . . :
   IPv4 地址 . . . . . . . . . . . . : 192.168.131.47
   子网掩码  . . . . . . . . . . . . : 255.255.255.0

以太网适配器 以太网:

   媒体状态  . . . . . . . . . . . . : 媒体已断开
"""


class NicIpUtilTest(unittest.TestCase):
    def test_skip_ipv6_when_matching_segment(self):
        addrs = ('fe80::1', '192.168.131.47', '10.0.0.1')
        self.assertEqual(iter_ipv4(addrs), ['192.168.131.47', '10.0.0.1'])
        self.assertEqual(same_segment_ip(addrs, '192.168.131.1'), '192.168.131.47')
        self.assertIsNone(same_segment_ip(('fe80::1',), '192.168.131.1'))

    def test_parse_ipconfig_and_find_adapter(self):
        blocks = parse_ipconfig_ipv4_blocks(IPCONFIG_SAMPLE)
        self.assertEqual(blocks['无线局域网适配器 WLAN'], ['192.168.131.47'])
        self.assertEqual(
            find_ips_for_adapter(blocks, 'Ugreen WiFi7 Wireless USB NIC'),
            [],
        )
        self.assertEqual(find_ips_for_adapter(blocks, 'WLAN'), ['192.168.131.47'])


if __name__ == '__main__':
    unittest.main()
