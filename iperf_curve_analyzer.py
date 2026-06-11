#!/usr/bin/env python3
# coding=utf-8
import argparse
import csv
import json
import os
import statistics
from collections import defaultdict
from dataclasses import dataclass

try:
    import matplotlib.pyplot as plt
except ImportError:
    plt = None

if plt is not None:
    plt.rcParams['font.sans-serif'] = ['SimHei', 'Arial Unicode MS', 'DejaVu Sans']
    plt.rcParams['axes.unicode_minus'] = False


@dataclass
class SamplePoint:
    start_sec: float
    end_sec: float
    mid_sec: float
    throughput_mbps: float
    direction: str
    source_file: str


@dataclass
class Event:
    event_type: str
    direction: str
    start_sec: float
    end_sec: float
    duration_sec: float
    min_mbps: float
    recovery_mbps: float
    drop_ratio: float


def parse_args():
    parser = argparse.ArgumentParser(
        description='Analyze iperf3 JSON interval data and generate throughput curves.'
    )
    parser.add_argument(
        '--input',
        nargs='+',
        help='One or more iperf3 JSON result files.',
    )
    parser.add_argument(
        '--input-dir',
        help='Analyze all iperf JSON files in a directory.',
    )
    parser.add_argument(
        '--recursive',
        action='store_true',
        help='Recursively scan --input-dir.',
    )
    parser.add_argument(
        '--output-dir',
        default=os.path.join('report', 'curves'),
        help='Directory for CSV/PNG/summary outputs.',
    )
    parser.add_argument(
        '--title',
        default='iperf测速曲线',
        help='Chart title.',
    )
    parser.add_argument(
        '--direction',
        choices=['rx', 'tx', 'bidir'],
        default='bidir',
        help='Expected traffic direction labels for input files.',
    )
    parser.add_argument(
        '--prefix',
        default='iperf_curve',
        help='Output filename prefix.',
    )
    parser.add_argument(
        '--pit-threshold-ratio',
        type=float,
        default=0.7,
        help='Pit threshold as ratio of median throughput.',
    )
    parser.add_argument(
        '--recovery-threshold-ratio',
        type=float,
        default=0.9,
        help='Recovery threshold as ratio of median throughput.',
    )
    parser.add_argument(
        '--min-pit-points',
        type=int,
        default=2,
        help='Minimum consecutive points below threshold to count as a pit.',
    )
    parser.add_argument(
        '--stable-window',
        type=int,
        default=3,
        help='Consecutive points required to confirm stable recovery.',
    )
    parser.add_argument(
        '--stable-tolerance-ratio',
        type=float,
        default=0.08,
        help='Maximum relative fluctuation within the stable recovery window.',
    )
    return parser.parse_args()


def infer_direction(file_index, total_files, requested_direction):
    if requested_direction in ('rx', 'tx'):
        return requested_direction
    if total_files == 1:
        return 'bidir'
    return 'rx' if file_index == 0 else 'tx'


def read_iperf_payload(file_path):
    with open(file_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    metadata = data.get('metadata') or {}
    return data, metadata


def _extract_throughput_mbps(summary, streams):
    mbits_per_second = summary.get('mbits_per_second')
    if mbits_per_second is not None:
        return float(mbits_per_second)

    if streams:
        stream_mbps_values = [
            float(stream.get('mbits_per_second'))
            for stream in streams
            if stream.get('mbits_per_second') is not None
        ]
        if stream_mbps_values:
            return sum(stream_mbps_values)

    bits_per_second = summary.get('bits_per_second')
    if bits_per_second is None and streams:
        bits_per_second = sum((stream.get('bits_per_second') or 0) for stream in streams)
    if bits_per_second is None:
        return None
    return float(bits_per_second) / 1000 / 1000


def load_iperf_json(file_path, direction):
    data, metadata = read_iperf_payload(file_path)

    intervals = data.get('intervals') or []
    if not intervals:
        raise ValueError(f'{file_path} 缺少 intervals 数据，无法生成曲线')

    points = []
    for interval in intervals:
        streams = interval.get('streams') or []
        summary = interval.get('sum') or {}
        start_sec = summary.get('start')
        end_sec = summary.get('end')
        if start_sec is None or end_sec is None:
            if streams:
                start_sec = streams[0].get('start')
                end_sec = streams[0].get('end')
            else:
                continue

        throughput_mbps = _extract_throughput_mbps(summary, streams)
        if throughput_mbps is None:
            continue
        points.append(
            SamplePoint(
                start_sec=float(start_sec),
                end_sec=float(end_sec),
                mid_sec=(float(start_sec) + float(end_sec)) / 2,
                throughput_mbps=throughput_mbps,
                direction=direction,
                source_file=os.path.basename(file_path),
            )
        )

    if not points:
        raise ValueError(f'{file_path} 中未解析到有效 interval 速率数据')
    return points, metadata


def calculate_series_stats(points):
    values = [point.throughput_mbps for point in points]
    median_value = statistics.median(values)
    avg_value = statistics.mean(values)
    min_value = min(values)
    max_value = max(values)
    return {
        'median': median_value,
        'avg': avg_value,
        'min': min_value,
        'max': max_value,
    }


def is_stable_window(values, start_index, stable_window, tolerance_ratio):
    window = values[start_index:start_index + stable_window]
    if len(window) < stable_window:
        return False
    avg_value = statistics.mean(window)
    if avg_value <= 0:
        return False
    fluctuation = (max(window) - min(window)) / avg_value
    return fluctuation <= tolerance_ratio


def detect_events(points, pit_threshold_ratio, recovery_threshold_ratio, min_pit_points,
                  stable_window, stable_tolerance_ratio):
    stats = calculate_series_stats(points)
    median_value = stats['median']
    pit_threshold = median_value * pit_threshold_ratio
    recovery_threshold = median_value * recovery_threshold_ratio

    values = [point.throughput_mbps for point in points]
    events = []
    index = 0
    while index < len(points):
        if values[index] >= pit_threshold:
            index += 1
            continue

        pit_start = index
        while index < len(points) and values[index] < pit_threshold:
            index += 1
        pit_end = index - 1

        if pit_end - pit_start + 1 < min_pit_points:
            continue

        recovery_index = None
        for probe_index in range(pit_end + 1, len(points)):
            if values[probe_index] < recovery_threshold:
                continue
            if is_stable_window(values, probe_index, stable_window, stable_tolerance_ratio):
                recovery_index = probe_index
                break

        pit_slice = values[pit_start:pit_end + 1]
        min_value = min(pit_slice)
        recovery_value = values[recovery_index] if recovery_index is not None else values[pit_end]
        drop_ratio = 0.0 if median_value <= 0 else (median_value - min_value) / median_value
        event_end_index = recovery_index if recovery_index is not None else pit_end
        events.append(
            Event(
                event_type='pit',
                direction=points[0].direction,
                start_sec=points[pit_start].start_sec,
                end_sec=points[event_end_index].end_sec,
                duration_sec=points[event_end_index].end_sec - points[pit_start].start_sec,
                min_mbps=min_value,
                recovery_mbps=recovery_value,
                drop_ratio=drop_ratio,
            )
        )
    return events, stats


def write_csv(output_path, series_map):
    with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.writer(f)
        writer.writerow([
            'direction', 'time_start_sec', 'time_end_sec', 'time_mid_sec',
            'throughput_mbps', 'source_file'
        ])
        for direction in sorted(series_map.keys()):
            for point in series_map[direction]:
                writer.writerow([
                    direction,
                    f'{point.start_sec:.3f}',
                    f'{point.end_sec:.3f}',
                    f'{point.mid_sec:.3f}',
                    f'{point.throughput_mbps:.3f}',
                    point.source_file,
                ])


def write_summary(output_path, analysis_results):
    lines = []
    for direction in sorted(analysis_results.keys()):
        stats = analysis_results[direction]['stats']
        events = analysis_results[direction]['events']
        lines.append(f'方向: {direction}')
        lines.append(
            '统计: 平均={avg:.2f} Mbps, 中位数={median:.2f} Mbps, 最小={min:.2f} Mbps, 最大={max:.2f} Mbps'.format(
                avg=stats['avg'],
                median=stats['median'],
                min=stats['min'],
                max=stats['max'],
            )
        )
        if not events:
            lines.append('掉坑: 未检测到')
        else:
            lines.append(f'掉坑次数: {len(events)}')
            longest_recovery = max(event.duration_sec for event in events)
            deepest_drop = max(event.drop_ratio for event in events)
            lines.append(f'最长恢复时间: {longest_recovery:.2f} 秒')
            lines.append(f'最深掉坑幅度: {deepest_drop * 100:.1f}%')
            for index, event in enumerate(events, start=1):
                lines.append(
                    '事件{idx}: start={start:.2f}s end={end:.2f}s duration={duration:.2f}s '
                    'min={min_value:.2f}Mbps recovery={recovery:.2f}Mbps drop={drop:.1f}%'.format(
                        idx=index,
                        start=event.start_sec,
                        end=event.end_sec,
                        duration=event.duration_sec,
                        min_value=event.min_mbps,
                        recovery=event.recovery_mbps,
                        drop=event.drop_ratio * 100,
                    )
                )
        lines.append('')

    with open(output_path, 'w', encoding='utf-8') as f:
        f.write('\n'.join(lines).rstrip() + '\n')


def plot_series(output_path, title, series_map, analysis_results):
    if plt is None:
        return False

    directions = sorted(series_map.keys())
    fig, axes = plt.subplots(len(directions), 1, figsize=(14, 5 * len(directions)), sharex=True)
    if len(directions) == 1:
        axes = [axes]

    colors = {
        'rx': '#D94841',
        'tx': '#2B6CB0',
        'bidir': '#2F855A',
    }

    for axis, direction in zip(axes, directions):
        points = series_map[direction]
        stats = analysis_results[direction]['stats']
        events = analysis_results[direction]['events']
        x_values = [point.mid_sec for point in points]
        y_values = [point.throughput_mbps for point in points]
        line_color = colors.get(direction, '#4A5568')

        axis.plot(
            x_values,
            y_values,
            color=line_color,
            linewidth=2.2,
            marker='o',
            markersize=4.5,
            markerfacecolor='white',
            label=f'{direction} throughput',
        )
        axis.fill_between(x_values, y_values, alpha=0.12, color=line_color)
        axis.axhline(stats['median'], linestyle='--', linewidth=1.2, color='#718096', label='median')

        for event in events:
            axis.axvspan(event.start_sec, event.end_sec, color='#F6AD55', alpha=0.18)
            axis.scatter(
                [event.start_sec + event.duration_sec / 2],
                [event.min_mbps],
                color='#C53030',
                zorder=4,
            )
            axis.annotate(
                'pit\n{min_value:.1f}Mbps'.format(min_value=event.min_mbps),
                xy=(event.start_sec + event.duration_sec / 2, event.min_mbps),
                xytext=(0, 12),
                textcoords='offset points',
                ha='center',
                fontsize=9,
                color='#742A2A',
            )

        axis.set_ylabel('Mbps')
        axis.set_title(f'{title} - {direction}')
        axis.grid(True, linestyle='--', alpha=0.3)
        axis.legend(loc='upper right')

    axes[-1].set_xlabel('Time (s)')
    plt.tight_layout()
    plt.savefig(output_path, dpi=220, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return True


def ensure_output_dir(output_dir):
    os.makedirs(output_dir, exist_ok=True)


def analyze_series_map(series_map, pit_threshold_ratio, recovery_threshold_ratio, min_pit_points,
                       stable_window, stable_tolerance_ratio):
    analysis_results = {}
    for direction, points in series_map.items():
        points.sort(key=lambda point: (point.mid_sec, point.source_file))
        events, stats = detect_events(
            points,
            pit_threshold_ratio,
            recovery_threshold_ratio,
            min_pit_points,
            stable_window,
            stable_tolerance_ratio,
        )
        analysis_results[direction] = {
            'events': events,
            'stats': stats,
        }
    return analysis_results


def analyze_input_files(file_paths, direction, pit_threshold_ratio, recovery_threshold_ratio,
                        min_pit_points, stable_window, stable_tolerance_ratio):
    series_map = {}
    metadata_map = {}
    for index, file_path in enumerate(file_paths):
        inferred_direction = infer_direction(index, len(file_paths), direction)
        points, metadata = load_iperf_json(file_path, inferred_direction)
        series_map.setdefault(inferred_direction, []).extend(points)
        metadata_map[file_path] = metadata
    analysis_results = analyze_series_map(
        series_map,
        pit_threshold_ratio,
        recovery_threshold_ratio,
        min_pit_points,
        stable_window,
        stable_tolerance_ratio,
    )
    return series_map, analysis_results, metadata_map


def collect_json_files(input_dir, recursive=False):
    json_files = []
    for root, dirs, files in os.walk(input_dir):
        for file_name in sorted(files):
            if file_name.lower().endswith('.json'):
                json_files.append(os.path.join(root, file_name))
        if not recursive:
            break
    return json_files


def write_batch_csv(output_path, rows):
    fieldnames = [
        'source_file', 'mode', 'direction', 'stage_name', 'display_name', 'start_name', 'end_name',
        'cycle_num', 'try_index', 'source_side', 'avg_mbps', 'median_mbps', 'min_mbps', 'max_mbps',
        'pit_count', 'deepest_drop_pct', 'longest_recovery_sec', 'is_abnormal'
    ]
    with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def write_grouped_batch_csv(output_path, rows):
    fieldnames = [
        'display_name', 'stage_name', 'direction', 'sample_count',
        'avg_mbps_mean', 'min_mbps_min', 'max_mbps_max',
        'pit_count_sum', 'deepest_drop_pct_max', 'longest_recovery_sec_max',
    ]
    with open(output_path, 'w', encoding='utf-8-sig', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in rows:
            writer.writerow(row)


def build_grouped_batch_rows(summary_rows):
    grouped = defaultdict(list)
    for row in summary_rows:
        key = (
            row.get('display_name', ''),
            row.get('stage_name', ''),
            row.get('direction', ''),
        )
        grouped[key].append(row)

    grouped_rows = []
    for (display_name, stage_name, direction), rows in grouped.items():
        grouped_rows.append({
            'display_name': display_name,
            'stage_name': stage_name,
            'direction': direction,
            'sample_count': len(rows),
            'avg_mbps_mean': f'{statistics.mean(float(row["avg_mbps"]) for row in rows):.3f}',
            'min_mbps_min': f'{min(float(row["min_mbps"]) for row in rows):.3f}',
            'max_mbps_max': f'{max(float(row["max_mbps"]) for row in rows):.3f}',
            'pit_count_sum': str(sum(int(row['pit_count']) for row in rows)),
            'deepest_drop_pct_max': f'{max(float(row["deepest_drop_pct"]) for row in rows):.2f}',
            'longest_recovery_sec_max': f'{max(float(row["longest_recovery_sec"]) for row in rows):.3f}',
        })

    grouped_rows.sort(
        key=lambda row: (
            row['display_name'],
            row['stage_name'],
            row['direction'],
        )
    )
    return grouped_rows


def _build_group_label(row):
    display_name = row.get('display_name') or '未命名点位'
    stage_name = row.get('stage_name') or '未标记阶段'
    direction = row.get('direction') or '未知方向'
    return f'{display_name}\n{stage_name}\n{direction}'


def plot_batch_overview_avg(output_path, grouped_rows, title='iperf批量速率总览'):
    if plt is None or not grouped_rows:
        return False

    labels = [_build_group_label(row) for row in grouped_rows]
    avg_values = [float(row['avg_mbps_mean']) for row in grouped_rows]
    min_values = [float(row['min_mbps_min']) for row in grouped_rows]
    x_positions = list(range(len(grouped_rows)))
    bar_colors = []
    for row in grouped_rows:
        direction = row.get('direction', '')
        if direction == 'tx':
            bar_colors.append('#2B6CB0')
        elif direction == 'rx':
            bar_colors.append('#D94841')
        else:
            bar_colors.append('#2F855A')

    fig_width = max(12, len(grouped_rows) * 0.9)
    fig, axis = plt.subplots(figsize=(fig_width, 7))
    axis.bar(x_positions, avg_values, color=bar_colors, alpha=0.88, label='平均速率')
    axis.plot(x_positions, min_values, color='#F6AD55', marker='o', linewidth=2, label='最低速率')

    for index, value in enumerate(avg_values):
        axis.text(index, value, f'{value:.1f}', ha='center', va='bottom', fontsize=8)

    axis.set_title(title)
    axis.set_ylabel('Mbps')
    axis.set_xticks(x_positions)
    axis.set_xticklabels(labels, rotation=25, ha='right')
    axis.grid(True, axis='y', linestyle='--', alpha=0.3)
    axis.legend(loc='upper right')
    plt.tight_layout()
    plt.savefig(output_path, dpi=220, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return True


def plot_batch_overview_abnormal(output_path, grouped_rows, title='iperf异常掉坑总览'):
    if plt is None or not grouped_rows:
        return False

    labels = [_build_group_label(row) for row in grouped_rows]
    drop_values = [float(row['deepest_drop_pct_max']) for row in grouped_rows]
    x_positions = list(range(len(grouped_rows)))
    bar_colors = ['#C53030' if value > 0 else '#A0AEC0' for value in drop_values]

    fig_width = max(12, len(grouped_rows) * 0.9)
    fig, axis = plt.subplots(figsize=(fig_width, 7))
    axis.bar(x_positions, drop_values, color=bar_colors, alpha=0.9)

    for index, value in enumerate(drop_values):
        axis.text(index, value, f'{value:.1f}', ha='center', va='bottom', fontsize=8)

    axis.set_title(title)
    axis.set_ylabel('最深掉坑 (%)')
    axis.set_xticks(x_positions)
    axis.set_xticklabels(labels, rotation=25, ha='right')
    axis.grid(True, axis='y', linestyle='--', alpha=0.3)
    plt.tight_layout()
    plt.savefig(output_path, dpi=220, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    return True


def batch_analyze_directory(input_dir, output_dir=None, recursive=False, prefix='batch',
                            pit_threshold_ratio=0.7, recovery_threshold_ratio=0.9,
                            min_pit_points=2, stable_window=3, stable_tolerance_ratio=0.08):
    json_files = collect_json_files(input_dir, recursive=recursive)
    if not json_files:
        return {}

    output_dir = output_dir or input_dir
    ensure_output_dir(output_dir)
    summary_rows = []
    abnormal_rows = []
    summary_lines = []

    for file_path in json_files:
        _, metadata = read_iperf_payload(file_path)
        direction = metadata.get('direction') or 'bidir'
        points, _ = load_iperf_json(file_path, direction)
        analysis_results = analyze_series_map(
            {direction: points},
            pit_threshold_ratio,
            recovery_threshold_ratio,
            min_pit_points,
            stable_window,
            stable_tolerance_ratio,
        )
        stats = analysis_results[direction]['stats']
        events = analysis_results[direction]['events']
        deepest_drop = max((event.drop_ratio for event in events), default=0.0)
        longest_recovery = max((event.duration_sec for event in events), default=0.0)
        row = {
            'source_file': os.path.basename(file_path),
            'mode': metadata.get('mode', ''),
            'direction': direction,
            'stage_name': metadata.get('stage_name', ''),
            'display_name': metadata.get('display_name', ''),
            'start_name': metadata.get('start_name', ''),
            'end_name': metadata.get('end_name', ''),
            'cycle_num': metadata.get('cycle_num', ''),
            'try_index': metadata.get('try_index', ''),
            'source_side': metadata.get('source_side', ''),
            'avg_mbps': f'{stats["avg"]:.3f}',
            'median_mbps': f'{stats["median"]:.3f}',
            'min_mbps': f'{stats["min"]:.3f}',
            'max_mbps': f'{stats["max"]:.3f}',
            'pit_count': len(events),
            'deepest_drop_pct': f'{deepest_drop * 100:.2f}',
            'longest_recovery_sec': f'{longest_recovery:.3f}',
            'is_abnormal': '1' if events else '0',
        }
        summary_rows.append(row)
        if events:
            abnormal_rows.append(row)
        summary_lines.append(
            '{file_name}: dir={direction} avg={avg:.2f} min={min_value:.2f} pits={pits} '
            'drop={drop:.1f}% recovery={recovery:.2f}s'.format(
                file_name=row['source_file'],
                direction=direction,
                avg=stats['avg'],
                min_value=stats['min'],
                pits=len(events),
                drop=deepest_drop * 100,
                recovery=longest_recovery,
            )
        )

    summary_rows.sort(
        key=lambda row: (
            int(row['is_abnormal']),
            float(row['deepest_drop_pct']),
            float(row['longest_recovery_sec']),
        ),
        reverse=True,
    )
    abnormal_rows.sort(
        key=lambda row: (
            float(row['deepest_drop_pct']),
            float(row['longest_recovery_sec']),
        ),
        reverse=True,
    )

    summary_csv = os.path.join(output_dir, f'{prefix}_summary.csv')
    abnormal_csv = os.path.join(output_dir, f'{prefix}_abnormal.csv')
    summary_txt = os.path.join(output_dir, f'{prefix}_summary.txt')
    overview_grouped_csv = os.path.join(output_dir, f'{prefix}_overview_grouped.csv')
    overview_avg_png = os.path.join(output_dir, f'{prefix}_overview_avg.png')
    overview_abnormal_png = os.path.join(output_dir, f'{prefix}_overview_abnormal.png')
    write_batch_csv(summary_csv, summary_rows)
    write_batch_csv(abnormal_csv, abnormal_rows)
    with open(summary_txt, 'w', encoding='utf-8') as f:
        f.write('\n'.join(summary_lines) + ('\n' if summary_lines else ''))
    grouped_rows = build_grouped_batch_rows(summary_rows)
    write_grouped_batch_csv(overview_grouped_csv, grouped_rows)
    avg_plot_created = plot_batch_overview_avg(
        overview_avg_png,
        grouped_rows,
        title='iperf批量速率总览',
    )
    abnormal_plot_created = plot_batch_overview_abnormal(
        overview_abnormal_png,
        grouped_rows,
        title='iperf异常掉坑总览',
    )

    result = {
        'json_count': len(json_files),
        'summary_csv': os.path.abspath(summary_csv),
        'abnormal_csv': os.path.abspath(abnormal_csv),
        'summary_txt': os.path.abspath(summary_txt),
        'overview_grouped_csv': os.path.abspath(overview_grouped_csv),
    }
    if avg_plot_created:
        result['overview_avg_png'] = os.path.abspath(overview_avg_png)
    if abnormal_plot_created:
        result['overview_abnormal_png'] = os.path.abspath(overview_abnormal_png)
    return result


def main():
    args = parse_args()
    ensure_output_dir(args.output_dir)

    if args.input_dir:
        batch_result = batch_analyze_directory(
            args.input_dir,
            output_dir=args.output_dir,
            recursive=args.recursive,
            prefix=args.prefix,
            pit_threshold_ratio=args.pit_threshold_ratio,
            recovery_threshold_ratio=args.recovery_threshold_ratio,
            min_pit_points=args.min_pit_points,
            stable_window=args.stable_window,
            stable_tolerance_ratio=args.stable_tolerance_ratio,
        )
        if not batch_result:
            raise SystemExit(f'未在目录中找到可分析的 JSON: {args.input_dir}')
        print(f'BATCH_JSON_COUNT: {batch_result["json_count"]}')
        print(f'BATCH_SUMMARY_CSV: {batch_result["summary_csv"]}')
        print(f'BATCH_ABNORMAL_CSV: {batch_result["abnormal_csv"]}')
        print(f'BATCH_SUMMARY_TXT: {batch_result["summary_txt"]}')
        print(f'BATCH_OVERVIEW_GROUPED_CSV: {batch_result["overview_grouped_csv"]}')
        if batch_result.get('overview_avg_png'):
            print(f'BATCH_OVERVIEW_AVG_PNG: {batch_result["overview_avg_png"]}')
        elif plt is None:
            print('BATCH_OVERVIEW_AVG_PNG: skipped, matplotlib is not installed')
        if batch_result.get('overview_abnormal_png'):
            print(f'BATCH_OVERVIEW_ABNORMAL_PNG: {batch_result["overview_abnormal_png"]}')
        elif plt is None:
            print('BATCH_OVERVIEW_ABNORMAL_PNG: skipped, matplotlib is not installed')
        return

    if not args.input:
        raise SystemExit('请提供 --input 或 --input-dir')

    series_map, analysis_results, _ = analyze_input_files(
        args.input,
        args.direction,
        args.pit_threshold_ratio,
        args.recovery_threshold_ratio,
        args.min_pit_points,
        args.stable_window,
        args.stable_tolerance_ratio,
    )

    csv_path = os.path.join(args.output_dir, f'{args.prefix}_curve.csv')
    png_path = os.path.join(args.output_dir, f'{args.prefix}_curve.png')
    summary_path = os.path.join(args.output_dir, f'{args.prefix}_summary.txt')

    write_csv(csv_path, series_map)
    plot_created = plot_series(png_path, args.title, series_map, analysis_results)
    write_summary(summary_path, analysis_results)

    print(f'CSV: {os.path.abspath(csv_path)}')
    if plot_created:
        print(f'PNG: {os.path.abspath(png_path)}')
    else:
        print('PNG: skipped, matplotlib is not installed')
    print(f'SUMMARY: {os.path.abspath(summary_path)}')
    for direction in sorted(analysis_results.keys()):
        stats = analysis_results[direction]['stats']
        events = analysis_results[direction]['events']
        print(
            '{direction}: avg={avg:.2f}Mbps median={median:.2f}Mbps min={min_value:.2f}Mbps '
            'max={max_value:.2f}Mbps pits={pits}'.format(
                direction=direction,
                avg=stats['avg'],
                median=stats['median'],
                min_value=stats['min'],
                max_value=stats['max'],
                pits=len(events),
            )
        )


if __name__ == '__main__':
    main()
