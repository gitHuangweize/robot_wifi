# coding=utf-8
import json
import os
import tempfile
import unittest

from monitor.recorder import MonitorRecorder
from monitor.telnet_client import TelnetClient
from monitor.telnet_sampler import (
    TelnetConfig,
    TelnetSampler,
    extract_fields,
    hash_output,
    parse_extract_specs,
    summarize_output,
)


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
            'antenna: 1\n#',
            'antenna: 1\n#',
            'antenna: 2\n#',
        ])
        extractors = parse_extract_specs([r'antenna=antenna:\s*(\d+)'])
        config = TelnetConfig(host='127.0.0.1', commands=['show wifi antenna'])
        sampler = TelnetSampler(config, client=client, extractors=extractors)

        first = sampler.run_once()[0]
        second = sampler.run_once()[0]
        third = sampler.run_once()[0]

        self.assertFalse(first.changed)
        self.assertFalse(second.changed)
        self.assertTrue(third.changed)
        self.assertEqual(third.parsed_fields['antenna'], '2')

        events = sampler.events()
        self.assertEqual(len(events), 1)
        self.assertEqual(events[0]['type'], 'state_change')
        self.assertIn('antenna: 1', events[0]['before'])
        self.assertIn('antenna: 2', events[0]['after'])
        sampler.stop()
        self.assertTrue(client.closed)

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
