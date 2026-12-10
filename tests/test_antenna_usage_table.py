# coding=utf-8
import csv
import os
import tempfile
import unittest

from monitor.antenna_usage_table import (
    build_antenna_usage_table,
    summarize_antenna_events,
    write_antenna_usage_csv,
)
from monitor.summary_builder import build_monitor_dir_summary
from tests.test_summary_builder import _write_run


class AntennaUsageTableTests(unittest.TestCase):
    def test_summarize_learning_from_auto(self):
        events = [
            {
                'type': 'antenna_initial',
                'parsed_fields': {'tx_ant': '65535', 'rx_ant': '65535'},
            },
            {
                'type': 'state_change',
                'parsed_fields': {'tx_ant': '4', 'rx_ant': '65535'},
                'changed_fields': {'tx_ant': {'before': '65535', 'after': '4'}},
            },
        ]
        info = summarize_antenna_events(events)
        self.assertEqual(info['antenna_init_tx'], '65535')
        self.assertEqual(info['antenna_final_tx'], '4')
        self.assertEqual(info['antenna_switches'], 1)
        self.assertEqual(info['antenna_learned'], 1)
        self.assertIn('AUTO→4', info['antenna_summary'])

    def test_build_pivot_table(self):
        rows = [
            {
                'point': 'test10', 'stage': '原始',
                'antenna_summary': 'AUTO→4(学习,切1)',
            },
            {
                'point': 'test1', 'stage': '原始',
                'antenna_summary': 'AUTO→4(学习,切1)',
            },
            {
                'point': 'test1', 'stage': '改参后',
                'antenna_summary': '4(固定,切0)',
            },
        ]
        headers, table = build_antenna_usage_table(rows)
        self.assertEqual(headers[0], '天线学习')
        self.assertEqual([row['天线学习'] for row in table], ['test1', 'test10'])
        self.assertEqual(table[0]['改参后'], '4(固定,切0)')

    def test_summary_writes_antenna_csv(self):
        with tempfile.TemporaryDirectory() as tmp:
            _write_run(
                tmp, 't1_raw', point='test1', stage='原始',
                device='A', direction='tx',
            )
            _write_run(
                tmp, 't1_new', point='test1', stage='改参后',
                device='A', direction='tx',
            )
            result = build_monitor_dir_summary(tmp, prefix='campaign')
            self.assertTrue(os.path.isfile(result['antenna_usage_csv']))
            self.assertTrue(os.path.isfile(result['antenna_detail_csv']))
            with open(result['antenna_usage_csv'], encoding='utf-8-sig') as f:
                data = list(csv.DictReader(f))
            self.assertEqual(data[0]['天线学习'], 'test1')
            self.assertTrue(data[0]['原始'])


if __name__ == '__main__':
    unittest.main()
