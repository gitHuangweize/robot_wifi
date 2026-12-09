# coding=utf-8
"""iperf 打流方向选择。"""

from __future__ import annotations

from typing import List, Sequence


def resolve_iperf_directions(
    enable_rx=True,
    enable_tx=True,
    requested: str = '',
) -> List[str]:
    """按勾选与请求方向，返回要执行的 ['rx'/'tx'] 列表。

    requested 为空：返回全部已勾选方向；为 rx/tx 时仅在已勾选时保留。
    两边都未勾选时返回空列表，由上层提示用户。
    """
    selected = []
    if enable_rx:
        selected.append('rx')
    if enable_tx:
        selected.append('tx')
    req = str(requested or '').strip().lower()
    if req in ('rx', 'tx'):
        return [req] if req in selected else []
    return list(selected)


def direction_label(directions: Sequence[str]) -> str:
    items = [str(item).lower() for item in (directions or []) if item]
    if items == ['rx']:
        return 'rx'
    if items == ['tx']:
        return 'tx'
    if set(items) == {'rx', 'tx'}:
        return 'rx+tx'
    return '+'.join(items) if items else 'none'
