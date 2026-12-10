# coding=utf-8
"""点位平均速率透视表：横轴阶段（原始/改参后），纵轴点位。"""
from __future__ import annotations

import csv
import os
from typing import Dict, List, Optional, Sequence, Tuple

from .natural_sort import natural_sort_key
from .plotter import _to_float


def build_point_avg_table(
    rows: Sequence[Dict],
    metric: str = 'avg_mbps',
    direction: Optional[str] = None,
    stage_order: Sequence[str] = ('原始', '改参后'),
) -> Tuple[List[str], List[Dict[str, object]]]:
    """返回 (表头, 行字典列表)。首列固定为「平均速率」。"""
    direction = direction.lower() if direction else None
    stages: List[str] = []
    for name in stage_order:
        if name not in stages:
            stages.append(str(name))
    buckets: Dict[Tuple[str, str], List[float]] = {}
    points: List[str] = []
    for row in rows:
        if direction and str(row.get('direction') or '').lower() != direction:
            continue
        value = _to_float(row.get(metric))
        if value is None:
            continue
        point = str(row.get('point') or '').strip() or '点位'
        stage = str(row.get('stage') or '').strip() or '未命名'
        if point not in points:
            points.append(point)
        if stage not in stages:
            stages.append(stage)
        buckets.setdefault((point, stage), []).append(value)
    points = sorted(points, key=natural_sort_key)
    headers = ['平均速率'] + stages
    table_rows: List[Dict[str, object]] = []
    for point in points:
        item: Dict[str, object] = {'平均速率': point}
        for stage in stages:
            vals = buckets.get((point, stage)) or []
            item[stage] = round(sum(vals) / len(vals), 2) if vals else ''
        table_rows.append(item)
    return headers, table_rows


def write_point_avg_csv(
    rows: Sequence[Dict],
    path: str,
    metric: str = 'avg_mbps',
    direction: Optional[str] = None,
) -> str:
    headers, table_rows = build_point_avg_table(
        rows, metric=metric, direction=direction,
    )
    os.makedirs(os.path.dirname(os.path.abspath(path)) or '.', exist_ok=True)
    with open(path, 'w', newline='', encoding='utf-8-sig') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        for row in table_rows:
            writer.writerow({key: row.get(key, '') for key in headers})
    return path
