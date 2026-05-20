#!/usr/bin/env python3
# 示例：使用 pywifi 扫描 wifi 并尽可能获取 channel（信道）
# 依赖: pywifi（pip install pywifi）
import time
import platform
import subprocess
import re
from typing import Optional, Dict, Tuple, List

import pywifi
from pywifi import PyWiFi, const

# 步骤2: 频率 -> 信道 的转换函数（支持常见 2.4GHz 和 5GHz）
def freq_to_channel(freq: Optional[int]) -> Optional[int]:
    if freq is None:
        return None
    try:
        f = int(freq)
    except (ValueError, TypeError):
        return None
    f=f/1000
    # 2.4 GHz channels
    if 2412 <= f <= 2472:
        # channels 1..13: 2412..2472 step 5
        return (f - 2407) // 5
    if f == 2484:
        # channel 14 special case
        return 14
    # 5 GHz (common mapping)
    if 5000 <= f <= 6000:
        return (f - 5000) // 5
    return None

# 步骤3: Windows 备用解析：调用 netsh 并解析 SSID + BSSID -> Channel 的映射
def parse_netsh_networks() -> Dict[Tuple[str, str], int]:
    """
    返回字典：(ssid, bssid) -> channel
    如果解析失败则返回空字典。
    """
    mapping: Dict[Tuple[str, str], int] = {}
    try:
        out = subprocess.check_output(
            ["netsh", "wlan", "show", "networks", "mode=bssid"],
            encoding="utf-8",
            errors="ignore",
        )
    except Exception:
        return mapping

    current_ssid = None
    current_bssid = None
    # 遍历每行，记录 SSID、BSSID 和 Channel
    for line in out.splitlines():
        line = line.strip()
        m_ssid = re.match(r"^SSID\s+\d+\s*:\s*(.*)$", line)
        if m_ssid:
            current_ssid = m_ssid.group(1).strip()
            current_bssid = None
            continue
        m_bssid = re.match(r"^BSSID\s+\d+\s*:\s*(.*)$", line)
        if m_bssid:
            current_bssid = m_bssid.group(1).strip()
            continue
        m_channel = re.match(r"^Channel\s*:\s*(\d+)", line)
        if m_channel and current_ssid is not None and current_bssid is not None:
            ch = int(m_channel.group(1))
            mapping[(current_ssid, current_bssid.lower())] = ch
            # keep current_bssid for potential multiple attributes, but mapping set
            continue
    return mapping

# 步骤1 & 4: 使用 pywifi 扫描并合并结果（优先使用 profile 中的频率，其次使用 netsh 解析）
def scan_wifi_with_channels(iface_index: int = 0, scan_wait: float = 2.0) -> List[dict]:
    wifi = PyWiFi()
    ifaces = wifi.interfaces()
    if not ifaces:
        raise RuntimeError("No WiFi interface found")
    if iface_index >= len(ifaces):
        raise IndexError("iface_index out of range")
    iface = ifaces[iface_index]

    # 发起扫描（步骤1）
    iface.scan()
    time.sleep(scan_wait)
    results = iface.scan_results()

    # 如果在 Windows 平台，准备 netsh 解析结果（步骤3备用）
    netsh_map: Dict[Tuple[str, str], int] = {}
    if platform.system().lower().startswith("win"):
        netsh_map = parse_netsh_networks()

    final: List[dict] = []
    for prof in results:
        # pywifi Profile 可能有 freq 或 channel 字段，尝试获取
        freq = getattr(prof, "freq", None)
        # fallback: some pywifi variants may have 'channel' attr already
        ch_attr = getattr(prof, "channel", None)
        channel = None
        if ch_attr:
            try:
                channel = int(ch_attr)
            except Exception:
                channel = None

        # 如果只有频率，则转为信道（步骤2）
        if channel is None and freq is not None:
            channel = freq_to_channel(freq)

        ssid = getattr(prof, "ssid", "") or ""
        bssid = getattr(prof, "bssid", "") or ""
        bssid_lower = bssid.lower()

        # 如果仍未得到 channel，尝试从 netsh 解析中查找（步骤3）
        if channel is None and netsh_map:
            channel = netsh_map.get((ssid, bssid_lower)) or netsh_map.get((ssid, bssid))

        final.append({
            "ssid": ssid,
            "bssid": bssid,
            "signal": getattr(prof, "signal", None),
            "freq": freq,
            "channel": channel,
            "akm": getattr(prof, "akm", None),
            "cipher": getattr(prof, "cipher", None),
        })
    return final

# 简单示例调用
if __name__ == "__main__":
    try:
        results = scan_wifi_with_channels()
        for ap in results:
            print(f"SSID: {ap['ssid']!r}, BSSID: {ap['bssid']}, Signal: {ap['signal']}, "
                  f"Freq: {ap['freq']}, Channel: {ap['channel']}")
    except Exception as e:
        print("扫描失败:", e)