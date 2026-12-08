# coding=utf-8
"""telnet 采样命令行入口。"""

from __future__ import annotations

import argparse
import json
import os
import time
from dataclasses import asdict

from .recorder import MonitorRecorder
from .telnet_parse import parse_extract_specs
from .telnet_sampler import TelnetConfig, TelnetSampler


def _run_cli(args):
    if not args.cmd:
        raise SystemExit('至少需要一条 --cmd')
    config = TelnetConfig(
        host=args.host, port=args.port, username=args.username,
        password=args.password, prompt=args.prompt, commands=list(args.cmd or []),
        interval=args.interval, timeout=args.timeout, strict=args.strict,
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
    a = p.add_argument
    a('--host', required=True)
    a('--port', type=int, default=23)
    a('--username', default='')
    a('--password', default='')
    a('--prompt', default='#')
    a('--cmd', action='append', default=[])
    a('--interval', type=float, default=3.0)
    a('--duration', type=float, default=0.0)
    a('--timeout', type=float, default=10.0)
    a('--csv', default='')
    a('--extract', action='append', default=[])
    a('--change-field', action='append', default=[])
    a('--strict', action='store_true')
    return _run_cli(p.parse_args())


if __name__ == '__main__':
    raise SystemExit(main())
