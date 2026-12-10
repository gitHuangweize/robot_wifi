# coding=utf-8
"""自然排序：test1 < test2 < test10。"""
import re
from typing import List, Tuple


_SPLIT_RE = re.compile(r'(\d+)')


def natural_sort_key(text: str) -> Tuple:
    parts: List = []
    for chunk in _SPLIT_RE.split(str(text or '')):
        if not chunk:
            continue
        if chunk.isdigit():
            parts.append((0, int(chunk)))
        else:
            parts.append((1, chunk.lower()))
    return tuple(parts)
