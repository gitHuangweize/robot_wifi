# coding=utf-8
"""测速监控曲线：吞吐 + RSSI 双轴，标注天线切换 / 漫游。"""

from __future__ import annotations

import argparse
import csv
import json
import os
from typing import List, Optional, Sequence

from .link_rate import link_rate_series, resolve_negotiated_mbps
from .plot_events import draw_event_lines
from .plot_stats import throughput_avg_max, title_with_thr_stats


def _as_dict(item):
    if item is None:
        return {}
    if isinstance(item, dict):
        return item
    if hasattr(item, 'to_row'):
        return item.to_row()
    if hasattr(item, '__dict__'):
        return dict(item.__dict__)
    return {}


def _to_float(value):
    if value is None or value == '':
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def normalize_iperf_intervals(intervals: Sequence) -> List[dict]:
    """统一为 {start_sec,end_sec,mid_sec,throughput_mbps}。"""
    rows = []
    for item in intervals or []:
        data = _as_dict(item)
        summary = data.get('sum') if isinstance(data.get('sum'), dict) else data
        start = _to_float(summary.get('start_sec', summary.get('start')))
        end = _to_float(summary.get('end_sec', summary.get('end')))
        mbps = _to_float(
            summary.get('throughput_mbps')
            or summary.get('mbits_per_second')
            or summary.get('mbps')
        )
        if mbps is None and summary.get('bits_per_second') is not None:
            mbps = _to_float(summary.get('bits_per_second')) / 1e6
        if start is None or end is None or mbps is None or end <= start:
            continue
        rows.append({
            'start_sec': start,
            'end_sec': end,
            'mid_sec': (start + end) / 2.0,
            'throughput_mbps': mbps,
        })
    return rows


def detect_roam_events(nic_samples: Sequence) -> List[dict]:
    events = []
    previous = ''
    for item in nic_samples or []:
        row = _as_dict(item)
        bssid = (row.get('bssid') or '').strip()
        if previous and bssid and bssid != previous:
            events.append({
                'type': 'roam',
                'timestamp': row.get('timestamp', ''),
                'epoch': _to_float(row.get('epoch')),
                'before': previous,
                'after': bssid,
                'changed_fields': {
                    'bssid': {'before': previous, 'after': bssid},
                },
            })
        if bssid:
            previous = bssid
    return events


def _load_nic_csv(path):
    with open(path, newline='', encoding='utf-8-sig') as f:
        return list(csv.DictReader(f))


def _load_events(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)


def _load_iperf_json(path):
    with open(path, encoding='utf-8') as f:
        data = json.load(f)
    return data.get('intervals') or data


class MonitorPlotter:
    """绘制吞吐 + RSSI 双轴曲线，并标注状态事件。"""

    def plot(
        self,
        nic_samples: Sequence = (),
        iperf_intervals: Sequence = (),
        events: Sequence = (),
        output_path: str = '',
        title: str = '测速监控曲线',
        t0: Optional[float] = None,
        include_roam_from_nic: bool = True,
        link_rate_mbps=None,
        direction: str = '',
    ):
        if not output_path:
            raise ValueError('output_path 不能为空')

        import matplotlib
        matplotlib.use('Agg')
        import matplotlib.pyplot as plt

        plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS', 'DejaVu Sans']
        plt.rcParams['axes.unicode_minus'] = False

        nic_rows = [_as_dict(item) for item in (nic_samples or [])]
        thr_rows = normalize_iperf_intervals(iperf_intervals)
        plot_events = list(events or [])
        if include_roam_from_nic:
            plot_events.extend(detect_roam_events(nic_rows))

        epochs = [_to_float(row.get('epoch')) for row in nic_rows]
        epochs = [value for value in epochs if value is not None]
        base_t0 = t0 if t0 is not None else (min(epochs) if epochs else 0.0)

        rssi_x, rssi_y = [], []
        for row in nic_rows:
            epoch = _to_float(row.get('epoch'))
            rssi = _to_float(row.get('rssi_dbm'))
            if epoch is None or rssi is None:
                continue
            rssi_x.append(epoch - base_t0)
            rssi_y.append(rssi)

        thr_x = [row['mid_sec'] for row in thr_rows]
        thr_y = [row['throughput_mbps'] for row in thr_rows]
        link_points = link_rate_series(nic_rows, direction=direction, t0=base_t0)
        negotiated = resolve_negotiated_mbps(
            nic_rows, preferred=link_rate_mbps, direction=direction,
        )

        fig, ax_thr = plt.subplots(figsize=(12, 5))
        ax_rssi = ax_thr.twinx()

        avg_mbps, max_mbps = throughput_avg_max(thr_y)
        if thr_x:
            ax_thr.plot(thr_x, thr_y, color='#1f77b4', linewidth=1.8, label='吞吐 Mbps')
        if avg_mbps is not None:
            ax_thr.axhline(
                y=avg_mbps, color='#1f77b4', linestyle=':', linewidth=1.3,
                alpha=0.7, label=f'平均 {avg_mbps:.1f}',
            )
        if max_mbps is not None and thr_x:
            max_i = thr_y.index(max_mbps)
            ax_thr.scatter(
                [thr_x[max_i]], [max_mbps], color='#1f77b4', s=36, zorder=5,
                label=f'最大 {max_mbps:.1f}',
            )
        if link_points:
            ax_thr.plot(
                [p[0] for p in link_points], [p[1] for p in link_points],
                color='#7f7f7f', linestyle='--', linewidth=1.5, alpha=0.9,
                label='协商 Mbps',
            )
        elif negotiated is not None:
            ax_thr.axhline(
                y=negotiated, color='#7f7f7f', linestyle='--', linewidth=1.5,
                alpha=0.9, label=f'协商 {negotiated:.0f} Mbps',
            )
        if rssi_x:
            ax_rssi.plot(rssi_x, rssi_y, color='#d62728', linewidth=1.4, label='RSSI dBm')

        draw_event_lines(ax_thr, plot_events, base_t0)
        ax_thr.set_xlabel('相对时间 (s)')
        ax_thr.set_ylabel('吞吐 (Mbps)', color='#1f77b4')
        ax_rssi.set_ylabel('RSSI (dBm)', color='#d62728')
        ax_thr.set_title(title_with_thr_stats(title, avg_mbps, max_mbps))
        ax_thr.grid(True, alpha=0.25)

        handles1, labels1 = ax_thr.get_legend_handles_labels()
        handles2, labels2 = ax_rssi.get_legend_handles_labels()
        if handles1 or handles2:
            ax_thr.legend(handles1 + handles2, labels1 + labels2, loc='best')

        os.makedirs(os.path.dirname(os.path.abspath(output_path)) or '.', exist_ok=True)
        fig.tight_layout()
        fig.savefig(output_path, dpi=160, bbox_inches='tight', facecolor='white')
        plt.close(fig)
        return output_path


def _run_cli(args):
    if args.demo:
        from .plot_demo import write_demo_fixtures
        out_dir = args.output or os.path.join('report', 'curves')
        paths = write_demo_fixtures(
            out_dir, prefix='m4_demo',
            compare=args.demo_compare,
            rounds=args.demo_rounds, seconds=args.demo_seconds,
        )
        print(json.dumps(paths, ensure_ascii=False, indent=2))
        return 0
    if not args.output:
        raise SystemExit('--output 必填（或使用 --demo）')
    nic_rows = _load_nic_csv(args.nic_csv) if args.nic_csv else []
    events = _load_events(args.events) if args.events else []
    intervals = _load_iperf_json(args.iperf_json) if args.iperf_json else []
    path = MonitorPlotter().plot(
        nic_samples=nic_rows, iperf_intervals=intervals, events=events,
        output_path=args.output, title=args.title, t0=args.t0,
    )
    print(path)
    return 0


def main():
    p = argparse.ArgumentParser(description='绘制吞吐+RSSI监控曲线')
    a = p.add_argument
    a('--demo', action='store_true', help='生成模拟数据并出图验证')
    a('--demo-compare', choices=('antenna', 'device'), default='antenna',
      help='antenna=同设备开/关双线；device=A/B 智能天线双线')
    a('--demo-rounds', type=int, default=3, help='demo 每点测试轮数')
    a('--demo-seconds', type=int, default=60, help='demo 单次采样秒数')
    a('--nic-csv', default='', help='*_monitor.csv')
    a('--events', default='', help='*_events.json')
    a('--iperf-json', default='', help='iperf intervals JSON')
    a('--output', default='', help='输出 PNG；--demo 时表示输出目录')
    a('--title', default='测速监控曲线')
    a('--t0', type=float, default=None, help='时间零点 epoch')
    return _run_cli(p.parse_args())


if __name__ == '__main__':
    raise SystemExit(main())
