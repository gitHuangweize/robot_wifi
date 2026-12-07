# coding=utf-8
import csv
import json
import os

from .nic_sampler import NicSample


class MonitorRecorder:
    """把采样结果写入测速报告目录。"""

    NIC_FIELDS = list(NicSample.__dataclass_fields__.keys())
    TELNET_FIELDS = [
        'timestamp', 'command', 'output', 'output_hash',
        'changed', 'parsed_fields', 'epoch', 'error',
    ]

    def __init__(self, output_dir, prefix):
        self.output_dir = output_dir
        self.prefix = prefix
        os.makedirs(output_dir, exist_ok=True)
        self.nic_csv_path = os.path.join(output_dir, f'{prefix}_monitor.csv')
        self.telnet_csv_path = os.path.join(output_dir, f'{prefix}_telnet.csv')
        self.events_json_path = os.path.join(output_dir, f'{prefix}_events.json')
        self._nic_file = None
        self._nic_writer = None
        self._telnet_file = None
        self._telnet_writer = None
        self._events = []

    def _ensure_nic_writer(self):
        if self._nic_writer is not None:
            return
        self._nic_file = open(self.nic_csv_path, 'w', newline='', encoding='utf-8-sig')
        self._nic_writer = csv.DictWriter(self._nic_file, fieldnames=self.NIC_FIELDS)
        self._nic_writer.writeheader()
        self._nic_file.flush()

    def _ensure_telnet_writer(self):
        if self._telnet_writer is not None:
            return
        os.makedirs(os.path.dirname(os.path.abspath(self.telnet_csv_path)) or '.', exist_ok=True)
        self._telnet_file = open(self.telnet_csv_path, 'w', newline='', encoding='utf-8-sig')
        self._telnet_writer = csv.DictWriter(self._telnet_file, fieldnames=self.TELNET_FIELDS)
        self._telnet_writer.writeheader()
        self._telnet_file.flush()

    def add_nic_sample(self, sample):
        self._ensure_nic_writer()
        self._nic_writer.writerow(sample.to_row())
        self._nic_file.flush()

    def add_telnet_sample(self, sample):
        self._ensure_telnet_writer()
        self._telnet_writer.writerow(sample.to_row())
        self._telnet_file.flush()

    def add_event(self, event):
        self._events.append(event)

    def save_events(self):
        with open(self.events_json_path, 'w', encoding='utf-8') as f:
            json.dump(self._events, f, ensure_ascii=False, indent=2)
        return self.events_json_path

    def close(self):
        if self._nic_file:
            self._nic_file.close()
            self._nic_file = None
            self._nic_writer = None
        if self._telnet_file:
            self._telnet_file.close()
            self._telnet_file = None
            self._telnet_writer = None
        if self._events:
            self.save_events()

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        self.close()
