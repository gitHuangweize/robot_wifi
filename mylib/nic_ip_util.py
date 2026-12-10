# coding=utf-8
"""网卡 IPv4 / 同网段匹配。"""
import re
from typing import Iterable, List, Optional


_IPV4_RE = re.compile(r'^\d{1,3}(?:\.\d{1,3}){3}$')


def is_ipv4(text: str) -> bool:
    return bool(_IPV4_RE.match(str(text or '').strip()))


def iter_ipv4(addresses: Optional[Iterable]) -> List[str]:
    """从 WMI/字符串列表中只取出 IPv4，跳过 IPv6。"""
    out = []
    for item in addresses or []:
        text = str(item or '').strip()
        if is_ipv4(text):
            out.append(text)
    return out


def same_segment_ip(addresses: Optional[Iterable], onu_ip: str, octets: int = 3) -> Optional[str]:
    """返回与 onu_ip 前 octets 段相同的本机 IPv4；没有则 None。"""
    target = str(onu_ip or '').strip()
    if not is_ipv4(target):
        return None
    want = target.split('.')[:octets]
    for ip in iter_ipv4(addresses):
        parts = ip.split('.')
        if parts[:octets] == want:
            return ip
    return None


def parse_ipconfig_ipv4_blocks(text: str) -> dict:
    """解析 ipconfig 输出：适配器标题 -> IPv4 列表。"""
    blocks = {}
    current = None
    for raw in (text or '').splitlines():
        line = raw.rstrip()
        if not line:
            continue
        if line.startswith(' ') or line.startswith('\t'):
            if current is None:
                continue
            if 'IPv4' in line or 'IP Address' in line or 'IP 地址' in line:
                if ':' in line:
                    ip = line.split(':', 1)[1].strip()
                    if is_ipv4(ip):
                        blocks.setdefault(current, []).append(ip)
            continue
        # 新适配器标题，如 "无线局域网适配器 WLAN:"
        title = line[:-1] if line.endswith(':') else line
        current = title.strip()
        blocks.setdefault(current, [])
    return blocks


def find_ips_for_adapter(blocks: dict, adapter_name: str) -> List[str]:
    """按网卡名/描述模糊匹配 ipconfig 块。"""
    key = str(adapter_name or '').strip().lower()
    if not key:
        return []
    exact = []
    fuzzy = []
    for title, ips in (blocks or {}).items():
        low = title.lower()
        if key == low or key in low or low.endswith(key):
            exact.extend(ips or [])
        elif any(part and part in low for part in key.split() if len(part) > 3):
            fuzzy.extend(ips or [])
    return exact or fuzzy
