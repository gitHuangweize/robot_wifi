# coding=utf-8
import os
import tempfile
import time
import unittest

from monitor.stage_runner import (
    StageMonitorSession,
    build_monitor_prefix,
    sta_info_command_for_band,
)
from monitor.telnet_client import TelnetClient


class FakeTelnetClient(TelnetClient):
    def __init__(self):
        self.n = 0
        self.closed = False

    def connect(self, host, port=23, username='', password='', prompt='#', timeout=10):
        return True

    def run_command(self, cmd, timeout=10):
        self.n += 1
        ant = 65535 if self.n < 2 else 1
        return (
            f'TX ant sel: {ant}\nRX ant sel: {ant}\n'
            f'TX packets succ: {self.n}\nRSSI: -40\n'
        )

    def close(self):
        self.closed = True


class StageRunnerTests(unittest.TestCase):
    def test_helpers(self):
        self.assertIn('vap0', sta_info_command_for_band('2.4G'))
        self.assertIn('vap8', sta_info_command_for_band('5G'))
        self.assertEqual(build_monitor_prefix(['A', '5G', 'rx']), 'A_5G_rx')

    def test_session_with_fake_telnet(self):
        netsh = (
            'Name: WLAN\nState: connected\nSSID: DEMO\n'
            'AP BSSID: aa:bb:cc:dd:ee:01\nSignal: 80%\n'
            'Channel: 149\nTransmit rate (Mbps): 866\nReceive rate (Mbps): 866\n'
        )

        with tempfile.TemporaryDirectory() as tmp:
            session = StageMonitorSession(
                output_dir=tmp,
                prefix='unit_rx_try1',
                telnet_cfg={
                    'host': '192.168.1.1',
                    'username': 'admin',
                    'password': 'x',
                    'prompt': '#',
                },
                band='5G',
                nic_interval=0.2,
                telnet_interval=0.2,
                title='unit',
                meta={
                    'point': '点位1', 'direction': 'rx', 'round': 1,
                    'stage': '智能天线开', 'device': 'A',
                },
            )
            session.nic.command_runner = lambda: netsh
            session.nic.dbm_provider = lambda ssid='': {
                'rssi_dbm': -55.0, 'rssi_source': 'demo',
            }
            session.telnet.client = FakeTelnetClient()
            session.start()
            # 测速前同步首采：start 返回时就应有 antenna_initial
            baseline = [
                e for e in session.telnet.events()
                if e.get('type') == 'antenna_initial'
            ]
            self.assertEqual(len(baseline), 1)
            self.assertEqual(baseline[0]['parsed_fields'].get('tx_ant'), '65535')
            time.sleep(0.7)
            result = session.stop(iperf_intervals=[
                {'sum': {'start': 0, 'end': 1, 'mbits_per_second': 100}},
                {'sum': {'start': 1, 'end': 2, 'mbits_per_second': 90}},
            ])
            self.assertTrue(os.path.exists(result['nic_csv']))
            self.assertTrue(os.path.exists(result['png']))
            self.assertTrue(os.path.exists(result['meta_json']))
            self.assertTrue(os.path.exists(result['iperf_json']))
            self.assertGreater(os.path.getsize(result['png']), 1000)
            self.assertTrue(session.telnet.client.closed)
            self.assertTrue(any(
                e.get('type') == 'antenna_initial' for e in result['antenna_events']
            ))


if __name__ == '__main__':
    unittest.main()
