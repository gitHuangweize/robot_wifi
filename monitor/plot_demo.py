# coding=utf-8
"""M4 曲线模拟数据：多点多轮逐次结果 + 同点位设备/阶段对比汇总。"""

from __future__ import annotations

import csv
import json
import os
from datetime import datetime
from typing import Dict, List, Sequence

from .plot_summary import (
    plot_summary_overview,
    summarize_runs,
    write_summary_csv,
    write_summary_json,
)


DEFAULT_POINTS = ('点位1', '点位2', '点位3', '点位4')
# 常规只比两条线：同设备开/关，或 A/B 智能天线对比
COMPARE_PRESETS = {
    'antenna': (
        {'device': 'A', 'stage': '智能天线开', 'base_mbps': 450.0, 'rssi0': -40.0},
        {'device': 'A', 'stage': '智能天线关', 'base_mbps': 370.0, 'rssi0': -44.0},
    ),
    'device': (
        {'device': 'A', 'stage': '智能天线', 'base_mbps': 420.0, 'rssi0': -42.0},
        {'device': 'B', 'stage': '智能天线', 'base_mbps': 480.0, 'rssi0': -38.0},
    ),
}
DEFAULT_SERIES = COMPARE_PRESETS['antenna']
COMPARE_TITLES = {
    'antenna': '同点位对比：同设备智能天线开/关',
    'device': '同点位对比：A/B 智能天线',
}


def resolve_demo_series(compare: str = 'antenna', series=None):
    """选择两条对比线：antenna=开/关，device=A/B。"""
    if series is not None:
        return tuple(series), '同点位对比：自定义系列'
    key = (compare or 'antenna').strip().lower()
    if key not in COMPARE_PRESETS:
        raise ValueError("compare 仅支持 'antenna' 或 'device'")
    return COMPARE_PRESETS[key], COMPARE_TITLES[key]


def _initial_antenna_event(t0: float) -> Dict:
    return {
        'type': 'antenna_initial',
        'timestamp': datetime.fromtimestamp(t0).isoformat(timespec='milliseconds'),
        'epoch': t0,
        'command': 'cat /proc/vap8/sta_info',
        'parsed_fields': {'tx_ant': '65535', 'rx_ant': '65535'},
        'after': 'TX ant sel: 65535\nRX ant sel: 65535',
    }


def _antenna_switch_event(t0: float, offset: int) -> Dict:
    return {
        'type': 'state_change',
        'timestamp': datetime.fromtimestamp(t0 + offset).isoformat(timespec='milliseconds'),
        'epoch': t0 + offset,
        'command': 'cat /proc/vap8/sta_info',
        'parsed_fields': {'tx_ant': '1', 'rx_ant': '1'},
        'changed_fields': {
            'tx_ant': {'before': '65535', 'after': '1'},
            'rx_ant': {'before': '65535', 'after': '1'},
        },
        'before': 'TX ant sel: 65535\nRX ant sel: 65535',
        'after': 'TX ant sel: 1\nRX ant sel: 1',
    }


def build_demo_dataset(t0=1_700_000_000.0, seconds=60, *,
                       point='点位1', device='A', stage='智能天线开', round_no=1,
                       direction='rx', base_mbps=420.0, rssi0=-42.0):
    """构造单次 run 的 NIC / iperf / 事件模拟数据。"""
    nic, intervals = [], []
    ant_switch_at = max(8, seconds // 5)
    roam_at = max(20, seconds // 2)
    drop_start, drop_end = ant_switch_at - 1, ant_switch_at + 3
    events = [_initial_antenna_event(t0)]
    for i in range(seconds):
        bssid = 'aa:bb:cc:dd:ee:01' if i < roam_at else 'aa:bb:cc:dd:ee:02'
        rssi = rssi0 - i * (18.0 / max(seconds - 1, 1)) - (3 if round_no > 1 else 0)
        nic.append({
            'timestamp': datetime.fromtimestamp(t0 + i).isoformat(timespec='milliseconds'),
            'epoch': t0 + i, 'interface': 'WLAN', 'state': 'connected', 'ssid': 'DEMO-AP',
            'bssid': bssid, 'signal_pct': max(20, int(90 - i * 0.5)),
            'rssi_dbm': round(rssi, 2), 'rssi_source': 'demo', 'channel': 149, 'band': '5G',
            'link_tx_mbps': 866, 'link_rx_mbps': 866, 'radio_type': '802.11ac',
            'point': point, 'device': device, 'stage': stage,
            'round': round_no, 'direction': direction,
        })
        drop = 45 if drop_start <= i <= drop_end else 0
        mbps = max(80.0, base_mbps - drop - i * 1.2 - (round_no - 1) * 8)
        intervals.append({
            'sum': {
                'start': float(i), 'end': float(i + 1),
                'bits_per_second': mbps * 1e6, 'mbits_per_second': mbps,
            }
        })
        if i == ant_switch_at and '开' in str(stage):
            events.append(_antenna_switch_event(t0, i))
    return {
        't0': t0, 'nic': nic, 'intervals': intervals, 'events': events,
        'point': point, 'device': device, 'stage': stage,
        'round': round_no, 'direction': direction,
    }


def build_demo_campaign(
    points: Sequence[str] = DEFAULT_POINTS,
    series: Sequence[Dict] = DEFAULT_SERIES,
    rounds: int = 3,
    seconds: int = 60,
    directions: Sequence[str] = ('rx', 'tx'),
    t0: float = 1_700_000_000.0,
) -> List[Dict]:
    """构造 设备/阶段 × 点位 × 多轮 × 双向 模拟数据。"""
    runs = []
    cursor = t0
    for item in series:
        for point in points:
            for round_no in range(1, rounds + 1):
                for direction in directions:
                    bias = 12.0 if direction == 'tx' else 0.0
                    run = build_demo_dataset(
                        t0=cursor, seconds=seconds, point=point,
                        device=item['device'], stage=item.get('stage', ''),
                        round_no=round_no, direction=direction,
                        base_mbps=item['base_mbps'] - bias, rssi0=item['rssi0'],
                    )
                    runs.append(run)
                    cursor += seconds + 5
    return runs


def _safe_tag(text) -> str:
    return str(text).replace('/', '_').replace(' ', '')


def _write_run_files(output_dir: str, prefix: str, run: Dict) -> Dict:
    from .plotter import MonitorPlotter

    tag = (
        f"{prefix}_{_safe_tag(run['device'])}_{_safe_tag(run.get('stage') or 'nostage')}_"
        f"{_safe_tag(run['point'])}_r{run['round']}_{run['direction']}"
    )
    nic_csv = os.path.join(output_dir, f'{tag}_monitor.csv')
    events_json = os.path.join(output_dir, f'{tag}_events.json')
    iperf_json = os.path.join(output_dir, f'{tag}_iperf.json')
    png_path = os.path.join(output_dir, f'{tag}_monitor.png')
    with open(nic_csv, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=list(run['nic'][0].keys()))
        writer.writeheader()
        writer.writerows(run['nic'])
    with open(events_json, 'w', encoding='utf-8') as f:
        json.dump(run['events'], f, ensure_ascii=False, indent=2)
    with open(iperf_json, 'w', encoding='utf-8') as f:
        json.dump({'intervals': run['intervals']}, f, ensure_ascii=False, indent=2)
    title = (
        f"{run['device']}-{run.get('stage') or ''} | {run['point']} | "
        f"第{run['round']}轮 | {run['direction']}"
    )
    MonitorPlotter().plot(
        nic_samples=run['nic'], iperf_intervals=run['intervals'],
        events=run['events'], output_path=png_path, title=title, t0=run['t0'],
    )
    run = dict(run)
    run.update({
        'png': png_path, 'nic_csv': nic_csv,
        'events_json': events_json, 'iperf_json': iperf_json,
    })
    return run


def write_demo_fixtures(output_dir, prefix='m4_demo', *,
                        points=DEFAULT_POINTS, series=None,
                        compare='antenna', devices=None, rounds=3, seconds=60):
    """输出逐次曲线 + 同点位双线对比汇总。devices 仅兼容旧参数。"""
    os.makedirs(output_dir, exist_ok=True)
    if devices is not None:
        use_series = [
            {
                'device': item['name'], 'stage': item.get('stage', ''),
                'base_mbps': item['base_mbps'], 'rssi0': item['rssi0'],
            }
            for item in devices
        ]
        title = '同点位对比：自定义系列'
    else:
        use_series, title = resolve_demo_series(compare=compare, series=series)
    if len(use_series) != 2:
        raise ValueError('对比系列必须正好 2 条线（开/关 或 A/B）')
    runs = build_demo_campaign(
        points=points, series=use_series, rounds=rounds, seconds=seconds,
    )
    written = [_write_run_files(output_dir, prefix, run) for run in runs]
    summary_rows = summarize_runs(written)
    summary_csv = write_summary_csv(
        summary_rows, os.path.join(output_dir, f'{prefix}_summary.csv'),
    )
    summary_json = write_summary_json(
        summary_rows, os.path.join(output_dir, f'{prefix}_summary.json'),
    )
    summary_png = plot_summary_overview(
        summary_rows,
        os.path.join(output_dir, f'{prefix}_summary.png'),
        title=title,
    )
    first = written[0]
    return {
        'nic_csv': first['nic_csv'], 'events_json': first['events_json'],
        'iperf_json': first['iperf_json'], 'png': first['png'],
        'runs': len(written), 'summary_csv': summary_csv,
        'summary_json': summary_json, 'summary_png': summary_png,
        'output_dir': output_dir,
    }
