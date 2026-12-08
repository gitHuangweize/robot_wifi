# coding=utf-8
"""已连接 WiFi 的功率查询：优先 wlanapi，不触发扫描。"""

from __future__ import annotations


def query_connected_rssi_dbm(interface_description: str = ''):
    """返回 (ok, rssi_dbm|None, source)。"""
    try:
        from monitor.wlan_api import WlanApiRssiProvider, is_available
    except Exception:
        return False, None, ''
    if not is_available():
        return False, None, ''
    try:
        with WlanApiRssiProvider(interface_description or '') as provider:
            info = provider.query() or {}
    except Exception:
        return False, None, ''
    rssi = info.get('rssi_dbm')
    if rssi is None:
        return False, None, info.get('rssi_source', '')
    return True, float(rssi), info.get('rssi_source', 'wlanapi')


def ssid_matches(current: str, expected: str) -> bool:
    cur = str(current or '').strip()
    exp = str(expected or '').strip()
    if not cur or not exp:
        return False
    return cur == exp or exp in cur or cur in exp
