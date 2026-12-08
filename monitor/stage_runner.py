# coding=utf-8
"""单次 iperf 阶段的监控编排：网卡采样 + telnet 天线采样 + 出图。"""

from __future__ import annotations

import os
import re
from typing import Dict, List, Optional

from .nic_sampler import NicSampler
from .plotter import MonitorPlotter
from .recorder import MonitorRecorder
from .telnet_parse import parse_extract_specs
from .telnet_sampler import TelnetConfig, TelnetSampler


DEFAULT_EXTRACTS = [
    r'tx_ant=TX ant sel:\s*(\d+)',
    r'rx_ant=RX ant sel:\s*(\d+)',
]
DEFAULT_CHANGE_FIELDS = ['tx_ant', 'rx_ant']


def sta_info_command_for_band(band: str = '') -> str:
    text = str(band or '').lower()
    if '2.4' in text or text in ('24', '2.4g'):
        return 'cat /proc/vap0/sta_info'
    return 'cat /proc/vap8/sta_info'


def build_monitor_prefix(parts: List[str]) -> str:
    cleaned = []
    for part in parts:
        value = re.sub(r'[\\/:*?"<>|]+', '_', str(part).strip())
        value = re.sub(r'\s+', '_', value)
        value = re.sub(r'_+', '_', value).strip('_')
        if value:
            cleaned.append(value)
    return '_'.join(cleaned) or 'monitor'


class StageMonitorSession:
    """覆盖一次打流方向的采样会话。"""

    def __init__(
        self,
        output_dir: str,
        prefix: str,
        telnet_cfg: Optional[Dict] = None,
        band: str = '',
        nic_interval: float = 1.0,
        telnet_interval: float = 3.0,
        title: str = '',
    ):
        self.output_dir = output_dir
        self.prefix = prefix
        self.title = title or prefix
        self.recorder = MonitorRecorder(output_dir, prefix)
        self.nic = NicSampler(interval=nic_interval)
        self.nic.subscribe(self.recorder.add_nic_sample)
        self.telnet = None
        self.png_path = os.path.join(output_dir, f'{prefix}_monitor.png')
        self._init_telnet(telnet_cfg or {}, band, telnet_interval)

    def _init_telnet(self, telnet_cfg, band, interval):
        host = (telnet_cfg.get('host') or '').strip()
        if not host:
            return
        command = telnet_cfg.get('monitor_cmd') or sta_info_command_for_band(band)
        config = TelnetConfig(
            host=host,
            port=int(telnet_cfg.get('port') or 23),
            username=telnet_cfg.get('username') or '',
            password=telnet_cfg.get('password') or '',
            prompt=telnet_cfg.get('prompt') or '#',
            commands=[command],
            interval=interval,
            timeout=float(telnet_cfg.get('timeout') or 10),
            strict=False,
            change_fields=list(DEFAULT_CHANGE_FIELDS),
        )
        self.telnet = TelnetSampler(
            config,
            recorder=self.recorder,
            extractors=parse_extract_specs(DEFAULT_EXTRACTS),
            on_warning=lambda msg: None,
        )

    def start(self):
        self.nic.start()
        if self.telnet:
            self.telnet.start()
        return self

    def stop(self, iperf_intervals=None):
        try:
            self.nic.stop()
        finally:
            if self.telnet:
                try:
                    self.telnet.stop()
                except Exception:
                    pass
        events = self.telnet.events() if self.telnet else []
        nic_samples = self.nic.samples()
        self.recorder.close()
        png = ''
        try:
            png = MonitorPlotter().plot(
                nic_samples=nic_samples,
                iperf_intervals=iperf_intervals or [],
                events=events,
                output_path=self.png_path,
                title=self.title,
            )
        except Exception:
            png = ''
        return {
            'nic_csv': self.recorder.nic_csv_path,
            'telnet_csv': self.recorder.telnet_csv_path,
            'events_json': self.recorder.events_json_path,
            'png': png,
            'antenna_events': [
                e for e in events
                if e.get('type') == 'antenna_initial' or (
                    e.get('type') == 'state_change' and (
                        'tx_ant' in (e.get('changed_fields') or {})
                        or 'rx_ant' in (e.get('changed_fields') or {})
                    )
                )
            ],
        }
