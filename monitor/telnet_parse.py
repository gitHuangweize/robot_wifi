# coding=utf-8
"""telnet 输出解析与变化判断辅助。"""

from __future__ import annotations

import hashlib
import re


def hash_output(text):
    return hashlib.sha256((text or '').encode('utf-8', errors='ignore')).hexdigest()


def parse_extract_specs(specs):
    """解析 --extract name=pattern 列表为 {name: compiled_re}。"""
    extractors = {}
    for spec in specs or []:
        if '=' not in spec:
            raise ValueError(f'无效 --extract 参数: {spec}')
        name, pattern = spec.split('=', 1)
        name = name.strip()
        if not name or not pattern:
            raise ValueError(f'无效 --extract 参数: {spec}')
        extractors[name] = re.compile(pattern, re.MULTILINE)
    return extractors


def extract_fields(output, extractors):
    parsed = {}
    for name, pattern in (extractors or {}).items():
        match = pattern.search(output or '')
        if match:
            parsed[name] = match.group(1) if match.lastindex else match.group(0)
    return parsed


def summarize_output(text, max_len=200):
    text = (text or '').strip().replace('\r\n', '\n')
    if len(text) <= max_len:
        return text
    return text[: max_len - 3] + '...'


def pick_fields(parsed, keys):
    return {key: parsed.get(key, '') for key in keys}


def fields_changed(previous, current, keys):
    if previous is None:
        return False
    return pick_fields(previous, keys) != pick_fields(current, keys)
