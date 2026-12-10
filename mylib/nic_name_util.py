# coding=utf-8
"""无线网卡名称过滤与下拉默认选中。"""


_VIRTUAL_MARKERS = (
    'virtual', 'wintun', 'tap-windows', 'vpn', 'hyper-v', 'loopback',
    'bluetooth', 'wi-fi direct', 'wifi direct', 'hosted network',
    'microsoft wi-fi direct', 'npcap', 'zerotier', 'wireguard',
)

_WIRELESS_MARKERS = (
    'wireless', 'wi-fi', 'wifi', 'wlan', '802.11', '无线',
)


def _norm(name: str) -> str:
    return str(name or '').strip().lower()


def is_virtual_nic_name(name: str) -> bool:
    text = _norm(name)
    return any(marker in text for marker in _VIRTUAL_MARKERS)


def is_wireless_nic_name(name: str) -> bool:
    """真实无线网卡：含无线特征且排除虚拟/隧道网卡。"""
    text = _norm(name)
    if not text or is_virtual_nic_name(text):
        return False
    return any(marker in text for marker in _WIRELESS_MARKERS)


def pick_preferred_nic_index(names, prefer_substr=('wifi7', 'wifi 7', 'be200')) -> int:
    """按偏好关键字选中；找不到则返回 0，空列表返回 -1。"""
    items = [str(n or '') for n in (names or [])]
    if not items:
        return -1
    for i, name in enumerate(items):
        low = name.lower()
        if any(key in low for key in prefer_substr):
            return i
    return 0
