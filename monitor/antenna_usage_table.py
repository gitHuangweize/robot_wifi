# coding=utf-8
"""天线学习使用情况：从 events 汇总，并输出点位透视表。"""
from __future__ import annotations

import csv
import os
from typing import Dict, List, Optional, Sequence, Tuple

from .natural_sort import natural_sort_key

AUTO_ANT = '65535'


def format_ant(value) -> str:
    text = str(value if value is not None else '').strip()
    if not text:
        return ''
    return 'AUTO' if text == AUTO_ANT else text


def summarize_antenna_events(events: Sequence[Dict]) -> Dict:
    """统计单次 run 的天线学习：初始/最终 TX·RX、切换次数、是否学习。"""
    items = list(events or [])
    ant_events = []
    for event in items:
        event_type = event.get('type')
        changed = event.get('changed_fields') or {}
        if event_type == 'antenna_initial':
            ant_events.append(event)
        elif event_type == 'state_change' and (
            'tx_ant' in changed or 'rx_ant' in changed
        ):
            ant_events.append(event)
    init = (ant_events[0].get('parsed_fields') if ant_events else {}) or {}
    final = (ant_events[-1].get('parsed_fields') if ant_events else {}) or {}
    switches = sum(
        1 for event in ant_events
        if event.get('type') == 'state_change'
    )
    init_tx = str(init.get('tx_ant') or '')
    final_tx = str(final.get('tx_ant') or '')
    init_rx = str(init.get('rx_ant') or '')
    final_rx = str(final.get('rx_ant') or '')
    learned = int(
        (init_tx == AUTO_ANT and final_tx not in ('', AUTO_ANT))
        or (init_rx == AUTO_ANT and final_rx not in ('', AUTO_ANT))
        or switches > 0
    )
    return {
        'antenna_init_tx': init_tx,
        'antenna_final_tx': final_tx,
        'antenna_init_rx': init_rx,
        'antenna_final_rx': final_rx,
        'antenna_switches': switches,
        'antenna_learned': learned,
        'antenna_summary': _format_summary(init_tx, final_tx, switches, learned),
    }


def _format_summary(init_tx: str, final_tx: str, switches: int, learned: int) -> str:
    init_s = format_ant(init_tx)
    final_s = format_ant(final_tx)
    if not init_s and not final_s:
        return ''
    if init_s and final_s and init_s != final_s:
        path = f'{init_s}→{final_s}'
    else:
        path = final_s or init_s
    mark = '学习' if learned else '固定'
    return f'{path}({mark},切{switches})'


def build_antenna_usage_table(
    rows: Sequence[Dict],
    direction: Optional[str] = None,
    stage_order: Sequence[str] = ('原始', '改参后'),
    value_key: str = 'antenna_summary',
    first_col: str = '天线学习',
) -> Tuple[List[str], List[Dict[str, object]]]:
    """点位 × 阶段透视；单元格默认是可读摘要。"""
    direction = direction.lower() if direction else None
    stages: List[str] = []
    for name in stage_order:
        stages.append(str(name))
    buckets: Dict[Tuple[str, str], List[object]] = {}
    points: List[str] = []
    for row in rows:
        if direction and str(row.get('direction') or '').lower() != direction:
            continue
        value = row.get(value_key, '')
        if value == '' or value is None:
            continue
        point = str(row.get('point') or '').strip() or '点位'
        stage = str(row.get('stage') or '').strip() or '未命名'
        if point not in points:
            points.append(point)
        if stage not in stages:
            stages.append(stage)
        buckets.setdefault((point, stage), []).append(value)
    points = sorted(points, key=natural_sort_key)
    headers = [first_col] + stages
    table_rows: List[Dict[str, object]] = []
    for point in points:
        item: Dict[str, object] = {first_col: point}
        for stage in stages:
            vals = buckets.get((point, stage)) or []
            item[stage] = vals[-1] if vals else ''
        table_rows.append(item)
    return headers, table_rows


def write_antenna_usage_csv(
    rows: Sequence[Dict],
    path: str,
    direction: Optional[str] = None,
    value_key: str = 'antenna_summary',
    first_col: str = '天线学习',
) -> str:
    headers, table_rows = build_antenna_usage_table(
        rows, direction=direction, value_key=value_key, first_col=first_col,
    )
    os.makedirs(os.path.dirname(os.path.abspath(path)) or '.', exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in table_rows:
            writer.writerow({key: row.get(key, '') for key in headers})
    return path


def write_antenna_detail_csv(rows: Sequence[Dict], path: str) -> str:
    """明细表，便于筛选；按点位自然序。"""
    fieldnames = [
        'point', 'stage', 'direction', 'device', 'round',
        'antenna_init_tx', 'antenna_final_tx',
        'antenna_init_rx', 'antenna_final_rx',
        'antenna_switches', 'antenna_learned', 'antenna_summary',
    ]
    ordered = sorted(
        rows,
        key=lambda row: (
            natural_sort_key(row.get('point', '')),
            str(row.get('stage') or ''),
            str(row.get('direction') or ''),
        ),
    )
    os.makedirs(os.path.dirname(os.path.abspath(path)) or '.', exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        for row in ordered:
            writer.writerow({key: row.get(key, '') for key in fieldnames})
    return path
