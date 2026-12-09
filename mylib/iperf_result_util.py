# coding=utf-8
"""iperf 文本结果解析与结束判定。"""

from __future__ import annotations

import re
from typing import Optional


_SEP = '- - - - - - - - - - - - - - - - - - - - - - - - -'
_FINAL_RE = re.compile(r'bits/sec\s+(receiver|sender)\b', re.I)


def iperf_log_has_final_summary(text: str) -> bool:
    return bool(_FINAL_RE.search(text or ''))


def parse_sum_receiver_mbps(log_text: str) -> Optional[float]:
    """从最终汇总段解析 SUM receiver 速率（Mbps）。"""
    text = (log_text or '').split(_SEP)[-1]
    patterns = [
        (r'SUM(.*?)Mbits/sec\s*receiver', 1.0),
        (r'SUM(.*?)Gbits/sec\s*receiver', 1000.0),
        (r'SUM(.*?)Kbits/sec\s*receiver', 0.001),
        (r'SUM(.*?)(?<![GMK])bits/sec\s*receiver', 1e-6),
    ]
    for pattern, factor in patterns:
        match = re.search(pattern, text, flags=re.I | re.S)
        if not match:
            continue
        token = match.group(1).split()[-1] if match.group(1).split() else ''
        try:
            return float(token) * factor
        except ValueError:
            continue
    return None
