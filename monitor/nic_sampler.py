# coding=utf-8
import argparse
import csv
import json
import os
import subprocess
import sys
import threading
import time
from dataclasses import asdict, dataclass
from datetime import datetime

from .wlan_select import parse_netsh_wlan_interfaces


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
                 use_wlanapi=True, preferred_ssid='', preferred_interface=''):
        self.interval = max(0.1, float(interval))
        self.command_runner = command_runner or _run_netsh
        self.preferred_ssid = preferred_ssid or ''
        self.preferred_interface = preferred_interface or ''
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
        parsed = parse_netsh_wlan_interfaces(
            output,
            preferred_ssid=self.preferred_ssid,
            preferred_interface=self.preferred_interface,
        )
        if not any(parsed.get(key) for key in ('ssid', 'bssid', 'interface', 'state')):
            return None

        if self.dbm_provider:
            try:
                description = parsed.get('description') or parsed.get('interface') or ''
                if hasattr(self.dbm_provider, 'interface_description'):
                    self.dbm_provider.interface_description = description
                dbm_info = self.dbm_provider(parsed.get('ssid', '')) or {}
                if dbm_info.get('rssi_dbm') is not None:
                    parsed['rssi_dbm'] = float(dbm_info['rssi_dbm'])
                    parsed['rssi_source'] = dbm_info.get('rssi_source', 'wlanapi')
                    if dbm_info.get('bssid'):
                        parsed['bssid'] = dbm_info['bssid']
            except Exception:
                pass

        now = time.time()
        sample_fields = {
            key: parsed.get(key) for key in NicSample.__dataclass_fields__
            if key not in ('timestamp', 'epoch')
        }
        return NicSample(
            timestamp=datetime.fromtimestamp(now).isoformat(timespec='milliseconds'),
            epoch=now,
            **sample_fields,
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
    sampler = NicSampler(
        interval=args.interval,
        preferred_ssid=args.ssid,
        preferred_interface=args.interface,
    )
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
    parser.add_argument('--ssid', default='', help='按 SSID 选择无线网卡')
    parser.add_argument('--interface', default='', help='按网卡名/描述选择')
    args = parser.parse_args()
    try:
        _cmd_once(args)
    except FileNotFoundError:
        print('未找到 netsh，当前系统不是 Windows 或 netsh 不可用。', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
