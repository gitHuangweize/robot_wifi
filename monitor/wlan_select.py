# coding=utf-8
"""多无线网卡时按 SSID/网卡名选择当前连接。"""

from __future__ import annotations

import re
from typing import Dict, List, Optional


_SIGNAL_RE = re.compile(r'(-?\d+(?:\.\d+)?)\s*%?')
_NUMBER_RE = re.compile(r'(-?\d+(?:\.\d+)?)')
_NAME_KEYS = {'name', '名称', 'interfacename', '接口名称'}


def _to_float(value):
    if value is None:
        return None
    match = _NUMBER_RE.search(str(value))
    return float(match.group(1)) if match else None


def _to_int(value):
    number = _to_float(value)
    return int(number) if number is not None else None


def _band_from_channel(channel):
    if channel is None:
        return ''
    if 1 <= channel <= 14:
        return '2.4G'
    if 32 <= channel <= 177:
        return '5G'
    if channel >= 1:
        return '6G'
    return ''


def _lookup(items, *aliases):
    for alias in aliases:
        if alias in items:
            return items[alias]
    return ''


def _normalize_key(key: str) -> str:
    return (
        key.strip().lower()
        .replace('（', '(').replace('）', ')')
        .replace(' ', '')
    )


def _parse_block_items(lines) -> Dict[str, str]:
    items = {}
    for raw_line in lines:
        line = raw_line.strip()
        if not line or ':' not in line:
            continue
        key, value = line.split(':', 1)
        key = _normalize_key(key)
        value = value.strip()
        if key:
            items[key] = value
    return items


def _items_to_row(items: Dict[str, str]) -> Dict:
    signal_raw = _lookup(items, 'signal', '信号')
    signal_match = _SIGNAL_RE.search(signal_raw) if signal_raw else None
    signal_pct = float(signal_match.group(1)) if signal_match else None
    channel = _to_int(_lookup(items, 'channel', '信道'))
    band = _lookup(items, 'band', '波段', '频段') or _band_from_channel(channel)

    rssi_dbm = _to_float(_lookup(items, 'rssi'))
    rssi_source = 'netsh_rssi' if rssi_dbm is not None else ''
    if rssi_dbm is None and signal_pct is not None:
        rssi_dbm = signal_pct / 2.0 - 100.0
        rssi_source = 'estimated_from_signal_pct'

    return {
        'interface': _lookup(items, 'interfacename', '接口名称', 'name', '名称'),
        'description': _lookup(items, 'description', '描述'),
        'state': _lookup(items, 'state', '状态'),
        'ssid': _lookup(items, 'ssid'),
        'bssid': _lookup(items, 'bssid', 'apbssid', 'ap bssid'),
        'signal_pct': signal_pct,
        'rssi_dbm': rssi_dbm,
        'rssi_source': rssi_source,
        'channel': channel,
        'band': band,
        'link_tx_mbps': _to_float(_lookup(
            items, 'transmitrate(mbps)', 'transmitrate', '传输速率(mbps)', '传输速率',
        )),
        'link_rx_mbps': _to_float(_lookup(
            items, 'receiverate(mbps)', 'receiverate', '接收速率(mbps)', '接收速率',
        )),
        'radio_type': _lookup(items, 'radiotype', '无线电类型'),
    }


def parse_netsh_wlan_interface_list(output: str) -> List[Dict]:
    """把 netsh 多接口输出拆成列表。"""
    blocks: List[List[str]] = []
    current: List[str] = []
    for raw_line in (output or '').splitlines():
        line = raw_line.strip()
        if line and ':' in line:
            key = _normalize_key(line.split(':', 1)[0])
            if key in _NAME_KEYS and current:
                blocks.append(current)
                current = [raw_line]
                continue
        current.append(raw_line)
    if current:
        blocks.append(current)

    rows = []
    for block in blocks:
        row = _items_to_row(_parse_block_items(block))
        if any(row.get(k) for k in ('ssid', 'bssid', 'interface', 'state')):
            rows.append(row)
    return rows


def select_wlan_interface(
    rows: List[Dict],
    preferred_ssid: str = '',
    preferred_interface: str = '',
) -> Dict:
    """优先按 SSID，其次网卡名/描述，再取已连接接口。"""
    if not rows:
        return {}
    ssid = str(preferred_ssid or '').strip().lower()
    iface = str(preferred_interface or '').strip().lower()
    if ssid:
        for row in rows:
            if str(row.get('ssid') or '').strip().lower() == ssid:
                return row
    if iface:
        for row in rows:
            hay = f"{row.get('interface') or ''} {row.get('description') or ''}".lower()
            if iface in hay:
                return row
    for row in rows:
        state = str(row.get('state') or '').lower()
        if 'connected' in state or '已连接' in state:
            return row
    return rows[0]


def parse_netsh_wlan_interfaces(
    output: str,
    preferred_ssid: str = '',
    preferred_interface: str = '',
) -> Dict:
    """兼容旧接口：返回单个选中网卡字典。"""
    rows = parse_netsh_wlan_interface_list(output)
    return select_wlan_interface(
        rows,
        preferred_ssid=preferred_ssid,
        preferred_interface=preferred_interface,
    )
