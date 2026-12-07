# coding=utf-8
"""M4 曲线模拟数据生成。"""

from __future__ import annotations

import csv
import json
import os
from datetime import datetime


def build_demo_dataset(t0=1_700_000_000.0, seconds=20):
    """构造模拟 NIC / iperf / 天线切换 / 漫游数据。"""
    nic, intervals = [], []
    for i in range(seconds):
        bssid = 'aa:bb:cc:dd:ee:01' if i < 12 else 'aa:bb:cc:dd:ee:02'
        nic.append({
            'timestamp': datetime.fromtimestamp(t0 + i).isoformat(timespec='milliseconds'),
            'epoch': t0 + i,
            'interface': 'WLAN', 'state': 'connected', 'ssid': 'DEMO-AP',
            'bssid': bssid, 'signal_pct': 90 - i, 'rssi_dbm': -45 - i * 0.8,
            'rssi_source': 'demo', 'channel': 149, 'band': '5G',
            'link_tx_mbps': 866, 'link_rx_mbps': 866, 'radio_type': '802.11ac',
        })
        drop = 40 if 7 <= i <= 9 else 0
        mbps = 420 - drop - i * 2
        intervals.append({
            'sum': {
                'start': float(i), 'end': float(i + 1),
                'bits_per_second': mbps * 1e6,
                'mbits_per_second': mbps,
            }
        })
    events = [{
        'type': 'state_change',
        'timestamp': datetime.fromtimestamp(t0 + 8).isoformat(timespec='milliseconds'),
        'epoch': t0 + 8,
        'command': 'cat /proc/vap8/sta_info',
        'parsed_fields': {'tx_ant': '1', 'rx_ant': '1'},
        'changed_fields': {
            'tx_ant': {'before': '65535', 'after': '1'},
            'rx_ant': {'before': '65535', 'after': '1'},
        },
        'before': 'TX ant sel: 65535\nRX ant sel: 65535',
        'after': 'TX ant sel: 1\nRX ant sel: 1',
    }]
    return {'t0': t0, 'nic': nic, 'intervals': intervals, 'events': events}


def write_demo_fixtures(output_dir, prefix='m4_demo'):
    from .plotter import MonitorPlotter

    os.makedirs(output_dir, exist_ok=True)
    data = build_demo_dataset()
    nic_csv = os.path.join(output_dir, f'{prefix}_monitor.csv')
    events_json = os.path.join(output_dir, f'{prefix}_events.json')
    iperf_json = os.path.join(output_dir, f'{prefix}_iperf.json')
    png_path = os.path.join(output_dir, f'{prefix}_monitor.png')
    with open(nic_csv, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=list(data['nic'][0].keys()))
        writer.writeheader()
        writer.writerows(data['nic'])
    with open(events_json, 'w', encoding='utf-8') as f:
        json.dump(data['events'], f, ensure_ascii=False, indent=2)
    with open(iperf_json, 'w', encoding='utf-8') as f:
        json.dump({'intervals': data['intervals']}, f, ensure_ascii=False, indent=2)
    MonitorPlotter().plot(
        nic_samples=data['nic'], iperf_intervals=data['intervals'],
        events=data['events'], output_path=png_path,
        title='M4 模拟数据验证', t0=data['t0'],
    )
    return {
        'nic_csv': nic_csv, 'events_json': events_json,
        'iperf_json': iperf_json, 'png': png_path,
    }
