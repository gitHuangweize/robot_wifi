# coding=utf-8
"""测速阶段内的 telnet 状态采样与变化检测。"""

from __future__ import annotations

import argparse
import json
import os
import re
import threading
import time
from dataclasses import asdict, dataclass, field
from datetime import datetime
from typing import Callable, Dict, List, Optional

from .telnet_client import StdlibTelnetClient, TelnetClient
from .telnet_parse import (
    extract_fields,
    fields_changed,
    hash_output,
    parse_extract_specs,
    summarize_output,
)


@dataclass
class TelnetConfig:
    host: str
    port: int = 23
    username: str = ''
    password: str = ''
    prompt: str = '#'
    commands: List[str] = field(default_factory=list)
    interval: float = 3.0
    timeout: float = 10.0
    strict: bool = False
    # 非空时只按这些提取字段判断变化（用于天线切换）；空则回退全文 hash
    change_fields: List[str] = field(default_factory=list)


@dataclass
class TelnetSample:
    timestamp: str
    command: str
    output: str
    output_hash: str
    changed: bool
    parsed_fields: Dict[str, str] = field(default_factory=dict)
    epoch: float = 0.0
    error: str = ''

    def to_row(self):
        row = asdict(self)
        row['parsed_fields'] = json.dumps(self.parsed_fields, ensure_ascii=False)
        row['changed'] = '1' if self.changed else '0'
        return row


class TelnetSampler:
    """每个测试阶段维持一条 telnet 连接，串行执行查询命令。"""

    def __init__(self, config: TelnetConfig, client: Optional[TelnetClient] = None,
                 recorder=None, extractors: Optional[Dict[str, re.Pattern]] = None,
                 on_warning: Optional[Callable[[str], None]] = None):
        self.config = config
        self.client = client or StdlibTelnetClient()
        self.recorder = recorder
        self.extractors = extractors or {}
        self.on_warning = on_warning or (lambda msg: print(msg))
        self._lock = threading.Lock()
        self._stop = threading.Event()
        self._thread = None
        self._samples: List[TelnetSample] = []
        self._events: List[dict] = []
        self._last_hash: Dict[str, str] = {}
        self._last_output: Dict[str, str] = {}
        self._last_fields: Dict[str, Dict[str, str]] = {}
        self._initial_emitted: Dict[str, bool] = {}
        self._connected = False

    def connect(self):
        cfg = self.config
        self.client.connect(
            cfg.host, port=cfg.port, username=cfg.username,
            password=cfg.password, prompt=cfg.prompt, timeout=cfg.timeout,
        )
        self._connected = True

    def close(self):
        try:
            self.client.close()
        finally:
            self._connected = False

    def _handle_error(self, err):
        self.on_warning(f'telnet 采样告警: {err}')
        event = {
            'type': 'telnet_warning',
            'timestamp': datetime.now().isoformat(timespec='milliseconds'),
            'message': str(err),
        }
        with self._lock:
            self._events.append(event)
        if self.recorder:
            self.recorder.add_event(event)
        if self.config.strict:
            raise err

    def _ensure_connected(self):
        if not self._connected:
            self.connect()

    def _detect_changed(self, command, output_hash, parsed):
        keys = list(self.config.change_fields or [])
        previous_fields = self._last_fields.get(command)
        if keys:
            return fields_changed(previous_fields, parsed, keys), previous_fields
        previous_hash = self._last_hash.get(command)
        changed = previous_hash is not None and previous_hash != output_hash
        return changed, previous_fields

    def _build_sample(self, command, output, error=''):
        now = time.time()
        output_hash = hash_output(output)
        parsed = extract_fields(output, self.extractors)
        previous_hash = self._last_hash.get(command)
        previous_output = self._last_output.get(command, '')
        changed, previous_fields = self._detect_changed(command, output_hash, parsed)
        sample = TelnetSample(
            timestamp=datetime.fromtimestamp(now).isoformat(timespec='milliseconds'),
            command=command, output=output, output_hash=output_hash,
            changed=changed, parsed_fields=parsed, epoch=now, error=error,
        )
        self._last_hash[command] = output_hash
        self._last_output[command] = output
        self._last_fields[command] = dict(parsed)
        return sample, previous_hash, previous_output, previous_fields

    def _append_event(self, event):
        with self._lock:
            self._events.append(event)
        if self.recorder:
            self.recorder.add_event(event)
        return event

    def _emit_initial_event(self, sample):
        """首轮成功解析到关注字段时，即使不变化也记录初始天线选择。"""
        keys = list(self.config.change_fields or [])
        if not keys or self._initial_emitted.get(sample.command):
            return None
        snapshot = {key: sample.parsed_fields.get(key, '') for key in keys}
        if not any(snapshot.values()):
            return None
        self._initial_emitted[sample.command] = True
        return self._append_event({
            'type': 'antenna_initial',
            'timestamp': sample.timestamp,
            'epoch': sample.epoch,
            'command': sample.command,
            'output_hash': sample.output_hash,
            'parsed_fields': snapshot,
            'after': summarize_output(sample.output),
        })

    def _emit_change_event(self, sample, previous_hash, previous_output, previous_fields):
        keys = list(self.config.change_fields or [])
        changed_fields = {}
        for key in keys or sample.parsed_fields.keys():
            before = (previous_fields or {}).get(key, '')
            after = sample.parsed_fields.get(key, '')
            if before != after:
                changed_fields[key] = {'before': before, 'after': after}
        return self._append_event({
            'type': 'state_change', 'timestamp': sample.timestamp,
            'epoch': sample.epoch,
            'command': sample.command, 'output_hash': sample.output_hash,
            'previous_hash': previous_hash, 'parsed_fields': sample.parsed_fields,
            'changed_fields': changed_fields,
            'before': summarize_output(previous_output),
            'after': summarize_output(sample.output),
        })

    def _store_sample(self, sample):
        with self._lock:
            self._samples.append(sample)
        if self.recorder:
            self.recorder.add_telnet_sample(sample)

    def run_once(self):
        """串行执行配置中的全部命令，返回本轮样本列表。"""
        round_samples = []
        try:
            self._ensure_connected()
        except Exception as err:
            self._handle_error(err)
            return round_samples

        for command in self.config.commands:
            command = (command or '').strip()
            if not command:
                continue
            try:
                with self._lock:
                    output = self.client.run_command(command, timeout=self.config.timeout)
                sample, previous_hash, previous_output, previous_fields = (
                    self._build_sample(command, output)
                )
                if previous_fields is None:
                    self._emit_initial_event(sample)
                if sample.changed:
                    self._emit_change_event(
                        sample, previous_hash, previous_output, previous_fields,
                    )
                self._store_sample(sample)
                round_samples.append(sample)
            except Exception as err:
                sample, _, _, _ = self._build_sample(command, '', error=str(err))
                self._store_sample(sample)
                round_samples.append(sample)
                self._handle_error(err)
        return round_samples

    def start(self):
        if self._thread and self._thread.is_alive():
            return
        self._stop.clear()
        try:
            self.connect()
        except Exception as err:
            self._handle_error(err)
            if self.config.strict:
                return
        self._thread = threading.Thread(target=self._run, daemon=True)
        self._thread.start()

    def _run(self):
        while not self._stop.is_set():
            self.run_once()
            self._stop.wait(max(0.1, float(self.config.interval)))

    def stop(self):
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=float(self.config.interval) + 2)
            self._thread = None
        self.close()

    def samples(self):
        with self._lock:
            return list(self._samples)

    def events(self):
        with self._lock:
            return list(self._events)


def _run_cli(args):
    from .recorder import MonitorRecorder
    if not args.cmd:
        raise SystemExit('至少需要一条 --cmd')
    config = TelnetConfig(
        host=args.host, port=args.port, username=args.username,
        password=args.password, prompt=args.prompt,
        commands=list(args.cmd or []), interval=args.interval,
        timeout=args.timeout, strict=args.strict,
        change_fields=list(args.change_field or []),
    )
    recorder = None
    if args.csv:
        out_dir = os.path.dirname(os.path.abspath(args.csv)) or '.'
        prefix = os.path.splitext(os.path.basename(args.csv))[0]
        recorder = MonitorRecorder(out_dir, prefix)
        recorder.telnet_csv_path = args.csv
    sampler = TelnetSampler(
        config, recorder=recorder, extractors=parse_extract_specs(args.extract),
    )
    try:
        if args.duration <= 0:
            rows = sampler.run_once()
        else:
            sampler.start()
            time.sleep(args.duration)
            rows = sampler.samples()
    finally:
        sampler.stop()
        if recorder:
            recorder.close()
    print(json.dumps([asdict(s) for s in rows], ensure_ascii=False, indent=2))
    if recorder:
        print(f'CSV: {recorder.telnet_csv_path}')
        print(f'Events: {recorder.events_json_path}')
    return 0


def main():
    p = argparse.ArgumentParser(description='telnet 状态采样与变化检测')
    add = p.add_argument
    add('--host', required=True)
    add('--port', type=int, default=23)
    add('--username', default='')
    add('--password', default='')
    add('--prompt', default='#')
    add('--cmd', action='append', default=[])
    add('--interval', type=float, default=3.0)
    add('--duration', type=float, default=0.0)
    add('--timeout', type=float, default=10.0)
    add('--csv', default='')
    add('--extract', action='append', default=[])
    add('--change-field', action='append', default=[])
    add('--strict', action='store_true')
    return _run_cli(p.parse_args())


if __name__ == '__main__':
    raise SystemExit(main())
