# coding=utf-8
import json
import os
import tempfile
import unittest

from monitor.recorder import MonitorRecorder
from monitor.telnet_client import TelnetClient
from monitor.telnet_parse import (
    extract_fields,
    hash_output,
    parse_extract_specs,
    summarize_output,
)
from monitor.telnet_sampler import TelnetConfig, TelnetSampler


class FakeTelnetClient(TelnetClient):
    def __init__(self, outputs):
        self.outputs = list(outputs)
        self.commands = []
        self.connected = False
        self.closed = False

    def connect(self, host, port=23, username='', password='', prompt='#', timeout=10):
        self.connected = True
        return True

    def run_command(self, cmd, timeout=10):
        self.commands.append(cmd)
        if not self.outputs:
            raise RuntimeError('no more fake outputs')
        item = self.outputs.pop(0)
        if isinstance(item, Exception):
            raise item
        return item

    def close(self):
        self.closed = True
        self.connected = False


class TelnetHelperTests(unittest.TestCase):
    def test_hash_and_extract(self):
        self.assertEqual(hash_output('a'), hash_output('a'))
        self.assertNotEqual(hash_output('a'), hash_output('b'))
        extractors = parse_extract_specs([r'antenna=antenna\s*[:=]\s*(\d+)'])
        parsed = extract_fields('antenna: 2\nband=5G', extractors)
        self.assertEqual(parsed['antenna'], '2')
        self.assertTrue(summarize_output('x' * 300).endswith('...'))

    def test_change_detection_and_events(self):
        client = FakeTelnetClient([
            'TX ant sel: 65535\nRX ant sel: 65535\nTX packets succ: 1\n',
            'TX ant sel: 65535\nRX ant sel: 65535\nTX packets succ: 99\n',
            'TX ant sel: 1\nRX ant sel: 2\nTX packets succ: 100\n',
        ])
        extractors = parse_extract_specs([
            r'tx_ant=TX ant sel:\s*(\d+)',
            r'rx_ant=RX ant sel:\s*(\d+)',
        ])
        config = TelnetConfig(
            host='127.0.0.1',
            commands=['cat /proc/vap8/sta_info'],
            change_fields=['tx_ant', 'rx_ant'],
        )
        sampler = TelnetSampler(config, client=client, extractors=extractors)

        first = sampler.run_once()[0]
        second = sampler.run_once()[0]
        third = sampler.run_once()[0]

        self.assertFalse(first.changed)
        self.assertFalse(second.changed)  # 仅发包数变化，不记切换事件
        self.assertTrue(third.changed)
        self.assertEqual(third.parsed_fields['tx_ant'], '1')

        events = sampler.events()
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0]['type'], 'antenna_initial')
        self.assertEqual(events[0]['parsed_fields']['tx_ant'], '65535')
        self.assertEqual(events[0]['parsed_fields']['rx_ant'], '65535')
        self.assertEqual(events[1]['type'], 'state_change')
        self.assertEqual(events[1]['changed_fields']['tx_ant']['before'], '65535')
        self.assertEqual(events[1]['changed_fields']['tx_ant']['after'], '1')
        sampler.stop()
        self.assertTrue(client.closed)

    def test_initial_antenna_recorded_without_change(self):
        client = FakeTelnetClient([
            'TX ant sel: 3\nRX ant sel: 1\nTX packets succ: 1\n',
            'TX ant sel: 3\nRX ant sel: 1\nTX packets succ: 9\n',
        ])
        extractors = parse_extract_specs([
            r'tx_ant=TX ant sel:\s*(\d+)',
            r'rx_ant=RX ant sel:\s*(\d+)',
        ])
        config = TelnetConfig(
            host='127.0.0.1',
            commands=['cat /proc/vap8/sta_info'],
            change_fields=['tx_ant', 'rx_ant'],
        )
        sampler = TelnetSampler(config, client=client, extractors=extractors)
        sampler.run_once()
        sampler.run_once()
        events = sampler.events()
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['type'], 'antenna_initial')
        self.assertEqual(events[0]['parsed_fields'], {'tx_ant': '3', 'rx_ant': '1'})
        sampler.stop()

    def test_start_captures_baseline_before_iperf(self):
        """start() 同步采首轮，antenna_initial 在后台轮询之前就落盘。"""
        client = FakeTelnetClient([
            'TX ant sel: 2\nRX ant sel: 4\nTX packets succ: 1\n',
            'TX ant sel: 2\nRX ant sel: 4\nTX packets succ: 2\n',
        ])
        extractors = parse_extract_specs([
            r'tx_ant=TX ant sel:\s*(\d+)',
            r'rx_ant=RX ant sel:\s*(\d+)',
        ])
        config = TelnetConfig(
            host='127.0.0.1',
            commands=['cat /proc/vap8/sta_info'],
            change_fields=['tx_ant', 'rx_ant'],
            interval=2.0,
        )
        sampler = TelnetSampler(config, client=client, extractors=extractors)
        sampler.start(capture_initial=True)
        events = sampler.events()
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['type'], 'antenna_initial')
        self.assertEqual(events[0]['parsed_fields'], {'tx_ant': '2', 'rx_ant': '4'})
        self.assertEqual(len(client.commands), 1)
        self.assertTrue(sampler._captured_initial)
        sampler.stop()

    def test_non_strict_warning_on_failure(self):
        warnings = []
        client = FakeTelnetClient([ConnectionError('boom')])
        config = TelnetConfig(host='127.0.0.1', commands=['show'], strict=False)
        sampler = TelnetSampler(
            config, client=client, on_warning=warnings.append,
        )
        samples = sampler.run_once()
        self.assertEqual(len(samples), 1)
        self.assertTrue(samples[0].error)
        self.assertEqual(sampler.events()[0]['type'], 'telnet_warning')
        self.assertTrue(warnings)

    def test_strict_raises(self):
        client = FakeTelnetClient([ConnectionError('boom')])
        config = TelnetConfig(host='127.0.0.1', commands=['show'], strict=True)
        sampler = TelnetSampler(config, client=client, on_warning=lambda _: None)
        with self.assertRaises(ConnectionError):
            sampler.run_once()

    def test_recorder_writes_csv_and_events(self):
        with tempfile.TemporaryDirectory() as tmp:
            recorder = MonitorRecorder(tmp, 'demo')
            client = FakeTelnetClient(['antenna: 1\n#', 'antenna: 2\n#'])
            config = TelnetConfig(host='127.0.0.1', commands=['show wifi antenna'])
            sampler = TelnetSampler(config, client=client, recorder=recorder)
            sampler.run_once()
            sampler.run_once()
            sampler.stop()
            recorder.close()

            self.assertTrue(os.path.exists(recorder.telnet_csv_path))
            with open(recorder.telnet_csv_path, encoding='utf-8-sig') as f:
                content = f.read()
            self.assertIn('show wifi antenna', content)
            self.assertIn('output_hash', content)

            with open(recorder.events_json_path, encoding='utf-8') as f:
                events = json.load(f)
            self.assertEqual(events[0]['type'], 'state_change')


if __name__ == '__main__':
    unittest.main()
