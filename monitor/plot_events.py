# coding=utf-8
"""监控图事件竖线标注。"""

from __future__ import annotations

from datetime import datetime
from typing import Optional


def _to_float(value):
    if value is None or value == '':
        return None
    try:
        return float(value)
    except (TypeError, ValueError):
        return None


def parse_event_epoch(event) -> Optional[float]:
    epoch = _to_float(event.get('epoch'))
    if epoch is not None:
        return epoch
    text = event.get('timestamp') or ''
    if not text:
        return None
    try:
        return datetime.fromisoformat(text.replace('Z', '+00:00')).timestamp()
    except ValueError:
        return None


def event_label(event) -> str:
    event_type = event.get('type') or 'event'
    changed = event.get('changed_fields') or {}
    parsed = event.get('parsed_fields') or {}
    if event_type == 'antenna_initial':
        parts = [f'{k}={parsed.get(k, "")}' for k in ('tx_ant', 'rx_ant') if parsed.get(k)]
        return '初始天线 ' + ','.join(parts) if parts else '初始天线'
    if 'tx_ant' in changed or 'rx_ant' in changed:
        parts = []
        for key in ('tx_ant', 'rx_ant'):
            if key in changed:
                parts.append(
                    f"{key}:{changed[key].get('before')}→{changed[key].get('after')}"
                )
        return '天线 ' + ','.join(parts)
    if event_type == 'roam' or 'bssid' in changed:
        detail = changed.get('bssid') or {}
        return f"漫游 {detail.get('before', '')}→{detail.get('after', '')}".strip()
    return event_type


def draw_event_lines(axis, events, base_t0):
    colors = {
        'antenna_initial': '#17becf',
        'state_change': '#ff7f0e',
        'roam': '#2ca02c',
        'telnet_warning': '#7f7f7f',
    }
    used = set()
    for event in events or []:
        epoch = parse_event_epoch(event)
        if epoch is None:
            continue
        x = epoch - base_t0
        event_type = event.get('type') or 'event'
        if event_type == 'state_change':
            changed = event.get('changed_fields') or {}
            if changed and not any(k in changed for k in ('tx_ant', 'rx_ant', 'antenna')):
                continue
        if event_type not in colors and event_type != 'event':
            continue
        color = colors.get(event_type, '#9467bd')
        label = event_label(event)
        key = (round(x, 3), label)
        if key in used:
            continue
        used.add(key)
        axis.axvline(x=x, color=color, linestyle='--', linewidth=1.2, alpha=0.85)
        axis.text(
            x, 0.98, label, transform=axis.get_xaxis_transform(),
            rotation=90, va='top', ha='right', fontsize=8, color=color,
        )
