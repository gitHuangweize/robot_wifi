# coding=utf-8
"""应用版本号：优先读取编译注入的 _build_version，否则用当天日期。"""

from __future__ import annotations

from datetime import datetime


def get_app_version() -> str:
    try:
        from mylib._build_version import APP_VERSION  # type: ignore
        text = str(APP_VERSION or '').strip()
        if text:
            return text
    except Exception:
        pass
    return datetime.now().strftime('%y%m%d')


def get_window_title(suffix: str = 'hhh') -> str:
    version = get_app_version()
    extra = str(suffix or '').strip()
    if extra:
        return f'robot wifi {version} {extra}'
    return f'robot wifi {version}'
