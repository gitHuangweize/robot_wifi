# coding=utf-8
"""协商/链路速率解析。"""

from __future__ import annotations

from typing import List, Optional, Sequence, Tuple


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


def link_keys_for_direction(direction='') -> Tuple[str, ...]:
    text = str(direction or '').lower()
    if text == 'rx':
        return ('link_tx_mbps',)
    if text == 'tx':
        return ('link_rx_mbps',)
    return ('link_tx_mbps', 'link_rx_mbps')


def collect_link_rates(nic_samples: Sequence = (), direction='') -> List[float]:
    keys = link_keys_for_direction(direction)
    values = []
    for item in nic_samples or []:
        row = _as_dict(item)
        for key in keys:
            rate = _to_float(row.get(key))
            if rate is not None and rate > 0:
                values.append(rate)
                break
    return values


def link_rate_series(
    nic_samples: Sequence = (),
    direction: str = '',
    t0: float = 0.0,
) -> List[Tuple[float, float]]:
    """从网卡 1s 采样提取 (相对秒, Mbps)，供实时协商虚线。"""
    keys = link_keys_for_direction(direction)
    base = float(t0 or 0.0)
    points = []
    for item in nic_samples or []:
        row = _as_dict(item)
        epoch = _to_float(row.get('epoch'))
        if epoch is None:
            continue
        for key in keys:
            rate = _to_float(row.get(key))
            if rate is not None and rate > 0:
                points.append((epoch - base, rate))
                break
    return points


def resolve_negotiated_mbps(nic_samples: Sequence = (), preferred=None, direction='') -> Optional[float]:
    """优先用监控期 link_* 中位数（实时）；没有样本再回退测速前读数。"""
    values = collect_link_rates(nic_samples, direction=direction)
    if values:
        values.sort()
        return values[len(values) // 2]
    value = _to_float(preferred)
    if value is not None and value > 0:
        return value
    return None
