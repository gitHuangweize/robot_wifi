# coding=utf-8
"""从真实 monitor 目录生成战役汇总表/图。"""

from __future__ import annotations

import json
import os
from typing import Dict, List, Optional, Sequence

from .natural_sort import natural_sort_key
from .plotter import _load_events, _load_iperf_json, _load_nic_csv
from .antenna_usage_table import write_antenna_detail_csv, write_antenna_usage_csv
from .point_avg_table import write_point_avg_csv
from .plot_summary import (
    plot_summary_overview,
    series_label,
    summarize_runs,
    write_summary_csv,
    write_summary_json,
)


def _is_setup_stage(stage: str) -> bool:
    """仅过滤天线模式的 auto 准备阶段；「原始」是改参对比基线，要保留。"""
    text = str(stage or '').strip().lower()
    return text.startswith('auto') or text in ('setup', '')


def discover_monitor_prefixes(monitor_dir: str) -> List[str]:
    prefixes = []
    if not monitor_dir or not os.path.isdir(monitor_dir):
        return prefixes
    for name in sorted(os.listdir(monitor_dir), key=natural_sort_key):
        if not name.endswith('_monitor.csv'):
            continue
        prefixes.append(name[: -len('_monitor.csv')])
    return prefixes


def _load_meta(monitor_dir: str, prefix: str) -> Dict:
    path = os.path.join(monitor_dir, f'{prefix}_meta.json')
    if not os.path.isfile(path):
        return {}
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    return data if isinstance(data, dict) else {}


def load_run_from_prefix(monitor_dir: str, prefix: str) -> Optional[Dict]:
    """读取单次监控产物，组装 summarize_run 所需结构。"""
    nic_csv = os.path.join(monitor_dir, f'{prefix}_monitor.csv')
    if not os.path.isfile(nic_csv):
        return None
    meta = _load_meta(monitor_dir, prefix)
    events_path = os.path.join(monitor_dir, f'{prefix}_events.json')
    iperf_path = os.path.join(monitor_dir, f'{prefix}_iperf.json')
    png_path = os.path.join(monitor_dir, f'{prefix}_monitor.png')
    events = _load_events(events_path) if os.path.isfile(events_path) else []
    intervals = _load_iperf_json(iperf_path) if os.path.isfile(iperf_path) else []
    nic = _load_nic_csv(nic_csv)
    return {
        'device': meta.get('device') or '',
        'stage': meta.get('stage') or '',
        'point': meta.get('point') or '',
        'round': meta.get('round') or '',
        'direction': str(meta.get('direction') or '').lower(),
        'band': meta.get('band') or '',
        'negotiated_mbps': meta.get('negotiated_mbps', ''),
        'prefix': prefix,
        'nic': nic,
        'intervals': intervals,
        'events': events,
        'png': png_path if os.path.isfile(png_path) else '',
    }


def collect_monitor_runs(monitor_dir: str) -> List[Dict]:
    runs = []
    for prefix in discover_monitor_prefixes(monitor_dir):
        run = load_run_from_prefix(monitor_dir, prefix)
        if run:
            runs.append(run)
    return runs


def filter_compare_rows(rows: Sequence[Dict]) -> List[Dict]:
    """汇总图默认去掉 auto 初始/回切等准备阶段，只保留对比方案。"""
    return [row for row in rows if not _is_setup_stage(row.get('stage', ''))]


def build_monitor_dir_summary(
    monitor_dir: str,
    prefix: str = 'monitor_campaign',
    title: str = '同点位监控汇总对比',
) -> Dict:
    """扫描 monitor 目录，输出 summary.csv/json/png。"""
    runs = collect_monitor_runs(monitor_dir)
    if not runs:
        return {}
    all_rows = summarize_runs(runs)
    all_rows = sorted(
        all_rows,
        key=lambda row: (
            natural_sort_key(row.get('point', '')),
            str(row.get('stage') or ''),
            str(row.get('direction') or ''),
            str(row.get('device') or ''),
        ),
    )
    plot_rows = filter_compare_rows(all_rows) or all_rows
    summary_csv = write_summary_csv(
        all_rows, os.path.join(monitor_dir, f'{prefix}_summary.csv'),
    )
    summary_json = write_summary_json(
        all_rows, os.path.join(monitor_dir, f'{prefix}_summary.json'),
    )
    labels = sorted({series_label(row) for row in plot_rows})
    chart_title = title if len(labels) <= 2 else f'{title}（{len(labels)} 条对比线）'
    summary_png = plot_summary_overview(
        plot_rows,
        os.path.join(monitor_dir, f'{prefix}_summary.png'),
        title=chart_title,
    )
    point_avg_csv = write_point_avg_csv(
        plot_rows,
        os.path.join(monitor_dir, f'{prefix}_point_avg.csv'),
    )
    antenna_usage_csv = write_antenna_usage_csv(
        plot_rows,
        os.path.join(monitor_dir, f'{prefix}_antenna_usage.csv'),
    )
    antenna_detail_csv = write_antenna_detail_csv(
        plot_rows,
        os.path.join(monitor_dir, f'{prefix}_antenna_detail.csv'),
    )
    point_avg_files = {'all': point_avg_csv}
    directions = sorted({
        str(row.get('direction') or '').lower()
        for row in plot_rows
        if str(row.get('direction') or '').strip()
    })
    if len(directions) > 1:
        for direction in directions:
            point_avg_files[direction] = write_point_avg_csv(
                plot_rows,
                os.path.join(monitor_dir, f'{prefix}_point_avg_{direction}.csv'),
                direction=direction,
            )
    return {
        'runs': len(runs),
        'series': labels,
        'summary_csv': summary_csv,
        'summary_json': summary_json,
        'summary_png': summary_png,
        'point_avg_csv': point_avg_csv,
        'point_avg_files': point_avg_files,
        'antenna_usage_csv': antenna_usage_csv,
        'antenna_detail_csv': antenna_detail_csv,
        'monitor_dir': os.path.abspath(monitor_dir),
    }
