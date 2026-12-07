# coding=utf-8
import argparse
import csv
import json
import os
import re
import subprocess
import sys
import threading
import time
from dataclasses import asdict, dataclass
from datetime import datetime


@dataclass
class NicSample:
    timestamp: str
    epoch: float
    interface: str = ''
    state: str = ''
    ssid: str = ''
    bssid: str = ''
    signal_pct: float = None
    rssi_dbm: float = None
    rssi_source: str = ''
    channel: int = None
    band: str = ''
    link_tx_mbps: float = None
    link_rx_mbps: float = None
    radio_type: str = ''

    def to_row(self):
        row = asdict(self)
        row['signal_pct'] = '' if self.signal_pct is None else f'{self.signal_pct:.0f}'
        row['rssi_dbm'] = '' if self.rssi_dbm is None else f'{self.rssi_dbm:.1f}'
        row['channel'] = '' if self.channel is None else self.channel
        row['link_tx_mbps'] = '' if self.link_tx_mbps is None else f'{self.link_tx_mbps:.1f}'
        row['link_rx_mbps'] = '' if self.link_rx_mbps is None else f'{self.link_rx_mbps:.1f}'
        return row


_SIGNAL_RE = re.compile(r'(-?\d+(?:\.\d+)?)\s*%?')
_NUMBER_RE = re.compile(r'(-?\d+(?:\.\d+)?)')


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


def parse_netsh_wlan_interfaces(output):
    """解析 netsh wlan show interfaces 的输出，兼容中英文格式。"""
    items = {}
    for raw_line in output.splitlines():
        line = raw_line.strip()
        if not line or ':' not in line:
            continue
        key, value = line.split(':', 1)
        key = key.strip().lower().replace('（', '(').replace('）', ')').replace(' ', '')
        value = value.strip()
        if key:
            items[key] = value

    signal_raw = _lookup(items, 'signal', '信号')
    signal_match = _SIGNAL_RE.search(signal_raw) if signal_raw else None
    signal_pct = float(signal_match.group(1)) if signal_match else None

    channel = _to_int(_lookup(items, 'channel', '信道'))
    band = _lookup(items, 'band', '频段')
    if not band:
        band = _band_from_channel(channel)

    rssi_dbm = None
    rssi_source = ''
    if signal_pct is not None:
        # Windows 只给百分比时，用常见经验公式估算 dBm。
        rssi_dbm = signal_pct / 2.0 - 100.0
        rssi_source = 'estimated_from_signal_pct'

    tx_rate = _to_float(_lookup(
        items,
        'transmitrate(mbps)', 'transmitrate', '传输速率(mbps)', '传输速率',
    ))
    rx_rate = _to_float(_lookup(
        items,
        'receiverate(mbps)', 'receiverate', '接收速率(mbps)', '接收速率',
    ))

    return {
        'interface': _lookup(items, 'interfacename', '接口名称', 'name', '名称'),
        'state': _lookup(items, 'state', '状态'),
        'ssid': _lookup(items, 'ssid'),
        'bssid': _lookup(items, 'bssid', 'ap bssid'),
        'signal_pct': signal_pct,
        'rssi_dbm': rssi_dbm,
        'rssi_source': rssi_source,
        'channel': channel,
        'band': band,
        'link_tx_mbps': tx_rate,
        'link_rx_mbps': rx_rate,
        'radio_type': _lookup(items, 'radiotype', '无线电类型'),
    }


def _decode_output(raw):
    if not raw:
        return ''
    if isinstance(raw, str):
        return raw
    for encoding in ('utf-8', 'gbk', 'mbcs', 'latin-1'):
        try:
            return raw.decode(encoding)
        except (UnicodeDecodeError, LookupError):
            continue
    return raw.decode('utf-8', errors='ignore')


def _run_netsh():
    creationflags = 0
    if hasattr(subprocess, 'CREATE_NO_WINDOW'):
        creationflags = subprocess.CREATE_NO_WINDOW
    result = subprocess.run(
        ['netsh', 'wlan', 'show', 'interfaces'],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        creationflags=creationflags,
    )
    return _decode_output(result.stdout) + _decode_output(result.stderr)


class NicSampler:
    """后台采集网卡状态。command_runner 可注入，便于离线测试。"""

    def __init__(self, interval=1.0, command_runner=None, dbm_provider=None,
                 use_wlanapi=True):
        self.interval = max(0.1, float(interval))
        self.command_runner = command_runner or _run_netsh
        self._owns_dbm_provider = False
        if dbm_provider is None and use_wlanapi:
            from .wlan_api import default_provider
            dbm_provider = default_provider()
            self._owns_dbm_provider = dbm_provider is not None
        self.dbm_provider = dbm_provider
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = None
        self._samples = []
        self._callbacks = []

    def sample(self):
        output = self.command_runner()
        if not output:
            return None
        parsed = parse_netsh_wlan_interfaces(output)
        if not any(parsed.get(key) for key in ('ssid', 'bssid', 'interface', 'state')):
            return None

        if self.dbm_provider:
            try:
                dbm_info = self.dbm_provider(parsed.get('ssid', '')) or {}
                if dbm_info.get('rssi_dbm') is not None:
                    parsed['rssi_dbm'] = float(dbm_info['rssi_dbm'])
                    parsed['rssi_source'] = dbm_info.get('rssi_source', 'pywifi')
                    if dbm_info.get('bssid'):
                        parsed['bssid'] = dbm_info['bssid']
            except Exception:
                pass

        now = time.time()
        return NicSample(
            timestamp=datetime.fromtimestamp(now).isoformat(timespec='milliseconds'),
            epoch=now,
            **parsed,
        )

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self):
        while not self._stop.is_set():
            sample = self.sample()
            if sample is not None:
                with self._lock:
                    self._samples.append(sample)
                    callbacks = list(self._callbacks)
                for callback in callbacks:
                    try:
                        callback(sample)
                    except Exception:
                        pass
            self._stop.wait(self.interval)

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=self.interval + 2)
            self._thread = None
        if self._owns_dbm_provider and self.dbm_provider:
            close = getattr(self.dbm_provider, 'close', None)
            if close:
                try:
                    close()
                except Exception:
                    pass

    def samples(self):
        with self._lock:
            return list(self._samples)

    def latest(self):
        with self._lock:
            return self._samples[-1] if self._samples else None

    def subscribe(self, callback):
        self._callbacks.append(callback)


def _cmd_once(args):
    sampler = NicSampler(interval=args.interval)
    if args.once:
        sample = sampler.sample()
        print(json.dumps(asdict(sample) if sample else {}, ensure_ascii=False, indent=2))
        return

    sampler.start()
    try:
        time.sleep(args.duration)
    finally:
        sampler.stop()

    rows = [sample.to_row() for sample in sampler.samples()]
    if args.csv:
        os.makedirs(os.path.dirname(os.path.abspath(args.csv)), exist_ok=True)
        with open(args.csv, 'w', newline='', encoding='utf-8-sig') as f:
            writer = csv.DictWriter(f, fieldnames=list(NicSample.__dataclass_fields__.keys()))
            writer.writeheader()
            writer.writerows(rows)
        print(f'CSV: {args.csv}')
    print(json.dumps(rows[-1] if rows else {}, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser(description='采集 Windows 网卡状态')
    parser.add_argument('--interval', type=float, default=1.0)
    parser.add_argument('--duration', type=float, default=5.0)
    parser.add_argument('--csv', default='')
    parser.add_argument('--once', action='store_true')
    args = parser.parse_args()
    try:
        _cmd_once(args)
    except FileNotFoundError:
        print('未找到 netsh，当前系统不是 Windows 或 netsh 不可用。', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
