# coding=utf-8
"""监控/打流结果汇总：逐次统计 + 同点位双线对比（均值/最大/RSSI）。"""

from __future__ import annotations

import csv
import json
import os
from typing import Dict, List, Optional, Sequence, Tuple

from .link_rate import resolve_negotiated_mbps
from .natural_sort import natural_sort_key
from .plotter import _as_dict, _to_float, normalize_iperf_intervals

SERIES_STYLES = (
    {'color': '#2B6CB0', 'marker': 'o'},
    {'color': '#C53030', 'marker': 's'},
    {'color': '#2F855A', 'marker': '^'},
    {'color': '#DD6B20', 'marker': 'D'},
)


def series_label(row: Dict) -> str:
    """设备 + 可选阶段，例如 A / A-智能天线开。"""
    device = str(row.get('device') or '设备').strip() or '设备'
    stage = str(row.get('stage') or '').strip()
    return f'{device}-{stage}' if stage else device


def summarize_run(run: Dict) -> Dict:
    """对单次 run 计算吞吐/RSSI/事件统计。"""
    from .antenna_usage_table import summarize_antenna_events

    intervals = normalize_iperf_intervals(run.get('intervals') or [])
    mbps = [row['throughput_mbps'] for row in intervals]
    nic_rows = [_as_dict(item) for item in (run.get('nic') or [])]
    rssi = [v for v in (_to_float(r.get('rssi_dbm')) for r in nic_rows) if v is not None]
    events = list(run.get('events') or [])
    antenna = sum(1 for e in events if e.get('type') in ('state_change', 'antenna_initial'))
    roam = sum(1 for e in events if e.get('type') == 'roam')
    link = resolve_negotiated_mbps(
        nic_rows,
        preferred=run.get('negotiated_mbps'),
        direction=run.get('direction', ''),
    )
    ant = summarize_antenna_events(events)
    return {
        'device': run.get('device', ''),
        'stage': run.get('stage', ''),
        'point': run.get('point', ''),
        'round': run.get('round', ''),
        'direction': run.get('direction', ''),
        'seconds': len(nic_rows),
        'avg_mbps': round(sum(mbps) / len(mbps), 2) if mbps else '',
        'max_mbps': round(max(mbps), 2) if mbps else '',
        'min_mbps': round(min(mbps), 2) if mbps else '',
        'link_mbps': round(link, 1) if link is not None else '',
        'avg_rssi': round(sum(rssi) / len(rssi), 2) if rssi else '',
        'min_rssi': round(min(rssi), 2) if rssi else '',
        'antenna_events': antenna,
        'roam_events': roam,
        'png': run.get('png', ''),
        **ant,
    }


def summarize_runs(runs: Sequence[Dict]) -> List[Dict]:
    return [summarize_run(run) for run in runs]


def write_summary_csv(rows: Sequence[Dict], path: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)) or '.', exist_ok=True)
    fieldnames = [
        'device', 'stage', 'point', 'round', 'direction', 'seconds',
        'avg_mbps', 'max_mbps', 'min_mbps', 'link_mbps', 'avg_rssi', 'min_rssi',
        'antenna_events', 'roam_events',
        'antenna_init_tx', 'antenna_final_tx', 'antenna_init_rx', 'antenna_final_rx',
        'antenna_switches', 'antenna_learned', 'antenna_summary',
        'png',
    ]
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow({key: row.get(key, '') for key in fieldnames})
    return path


def write_summary_json(rows: Sequence[Dict], path: str) -> str:
    os.makedirs(os.path.dirname(os.path.abspath(path)) or '.', exist_ok=True)
    with open(path, 'w', encoding='utf-8') as f:
        json.dump(list(rows), f, ensure_ascii=False, indent=2)
    return path


def _mean(values: Sequence[float]) -> float:
    return sum(values) / len(values)


def build_point_series_matrix(
    rows: Sequence[Dict],
    metric: str = 'avg_mbps',
    direction: Optional[str] = None,
) -> Tuple[List[str], List[str], Dict[str, List]]:
    """横轴点位，系列=设备/阶段；可按方向过滤，metric 支持 avg/max/rssi。"""
    direction = direction.lower() if direction else None
    points: List[str] = []
    series: List[str] = []
    buckets: Dict[Tuple[str, str], List[float]] = {}
    for row in rows:
        if direction and str(row.get('direction') or '').lower() != direction:
            continue
        value = _to_float(row.get(metric))
        if value is None:
            continue
        point = str(row.get('point') or '点位')
        label = series_label(row)
        if point not in points:
            points.append(point)
        if label not in series:
            series.append(label)
        buckets.setdefault((label, point), []).append(value)
    points = sorted(points, key=natural_sort_key)
    matrix = {
        label: [
            _mean(buckets[(label, point)]) if (label, point) in buckets else None
            for point in points
        ]
        for label in series
    }
    return points, series, matrix


def _annotate(axis, x_positions, values, color, fmt='{:.0f}'):
    for x, value in zip(x_positions, values):
        if value is None:
            continue
        axis.text(x, value, fmt.format(value), ha='center', va='bottom', fontsize=8, color=color)


def _plot_throughput_axis(axis, points, series, avg_matrix, max_matrix, title, link_matrix=None):
    x = list(range(len(points)))
    for index, label in enumerate(series):
        style = SERIES_STYLES[index % len(SERIES_STYLES)]
        avg_values = avg_matrix.get(label, [])
        max_values = max_matrix.get(label, [])
        axis.plot(
            x, avg_values, color=style['color'], marker=style['marker'],
            linestyle='-', linewidth=2.2, markersize=8, label=f'{label} 平均',
        )
        axis.plot(
            x, max_values, color=style['color'], marker=style['marker'],
            linestyle=':', linewidth=1.8, markersize=6, alpha=0.85, label=f'{label} 最大',
        )
        if link_matrix:
            link_values = link_matrix.get(label, [])
            axis.plot(
                x, link_values, color=style['color'], marker=None,
                linestyle='--', linewidth=1.6, alpha=0.75, label=f'{label} 协商',
            )
            _annotate(axis, x, link_values, style['color'])
        _annotate(axis, x, avg_values, style['color'])
        _annotate(axis, x, max_values, style['color'])
    axis.set_title(title)
    axis.set_ylabel('吞吐 (Mbps)')
    axis.set_xticks(x)
    axis.set_xticklabels(points, rotation=20, ha='right')
    axis.grid(True, linestyle='--', alpha=0.3)
    axis.legend(loc='best', fontsize=8, ncol=2)


def _plot_rssi_axis(axis, points, series, rssi_matrix, title):
    x = list(range(len(points)))
    for index, label in enumerate(series):
        style = SERIES_STYLES[index % len(SERIES_STYLES)]
        values = rssi_matrix.get(label, [])
        axis.plot(
            x, values, color=style['color'], marker=style['marker'],
            linestyle='-', linewidth=2.2, markersize=8, label=f'{label} 平均RSSI',
        )
        _annotate(axis, x, values, style['color'], fmt='{:.1f}')
    axis.set_title(title)
    axis.set_ylabel('平均 RSSI (dBm)')
    axis.set_xlabel('测试点位')
    axis.set_xticks(x)
    axis.set_xticklabels(points, rotation=20, ha='right')
    axis.grid(True, linestyle='--', alpha=0.3)
    axis.legend(loc='best', fontsize=8)


def plot_summary_overview(rows: Sequence[Dict], output_path: str, title='监控结果汇总') -> str:
    """RX/TX 吞吐（平均+最大）+ 平均 RSSI，同点位双线对比。"""
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt

    plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False
    rx_p, rx_s, rx_avg = build_point_series_matrix(rows, 'avg_mbps', 'rx')
    _, _, rx_max = build_point_series_matrix(rows, 'max_mbps', 'rx')
    _, _, rx_link = build_point_series_matrix(rows, 'link_mbps', 'rx')
    tx_p, tx_s, tx_avg = build_point_series_matrix(rows, 'avg_mbps', 'tx')
    _, _, tx_max = build_point_series_matrix(rows, 'max_mbps', 'tx')
    _, _, tx_link = build_point_series_matrix(rows, 'link_mbps', 'tx')
    rssi_p, rssi_s, rssi_avg = build_point_series_matrix(rows, 'avg_rssi', None)
    if not rx_p and not tx_p and not rssi_p:
        raise ValueError('没有可汇总的速率/RSSI 数据')
    points = rx_p or tx_p or rssi_p
    fig_width = max(10, len(points) * 1.6)
    fig, axes = plt.subplots(3, 1, figsize=(fig_width, 12), sharex=False)
    if rx_p:
        _plot_throughput_axis(
            axes[0], rx_p, rx_s, rx_avg, rx_max, f'{title} · RX', link_matrix=rx_link,
        )
    else:
        axes[0].set_title(f'{title} · RX（无数据）')
    if tx_p:
        _plot_throughput_axis(
            axes[1], tx_p, tx_s, tx_avg, tx_max, f'{title} · TX', link_matrix=tx_link,
        )
    else:
        axes[1].set_title(f'{title} · TX（无数据）')
    if rssi_p:
        _plot_rssi_axis(axes[2], rssi_p, rssi_s, rssi_avg, f'{title} · 平均 RSSI')
    else:
        axes[2].set_title(f'{title} · 平均 RSSI（无数据）')
    plt.tight_layout()
    os.makedirs(os.path.dirname(os.path.abspath(output_path)) or '.', exist_ok=True)
    fig.savefig(output_path, dpi=180, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return output_path
