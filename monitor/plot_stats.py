# coding=utf-8
"""单次监控图吞吐统计文案。"""

from __future__ import annotations

from typing import Optional, Sequence, Tuple


def throughput_avg_max(values: Sequence[float]) -> Tuple[Optional[float], Optional[float]]:
    nums = [float(v) for v in (values or []) if v is not None]
    if not nums:
        return None, None
    return sum(nums) / len(nums), max(nums)


def title_with_thr_stats(title: str, avg_mbps=None, max_mbps=None) -> str:
    base = str(title or '').strip() or '监控曲线'
    if avg_mbps is None or max_mbps is None:
        return base
    return f'{base}  ·  平均 {avg_mbps:.1f} / 最大 {max_mbps:.1f} Mbps'
