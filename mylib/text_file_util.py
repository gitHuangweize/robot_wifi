# coding=utf-8
"""文本配置文件读写：兼容 UTF-8 / GBK。"""

from __future__ import annotations

from typing import Iterable, Optional


_DEFAULT_ENCODINGS = ('utf-8-sig', 'utf-8', 'gbk', 'cp936')


def read_text_file(path: str, encodings: Optional[Iterable[str]] = None) -> str:
    """按候选编码读取文本；全部失败时用 utf-8 replace，避免启动直接崩溃。"""
    candidates = tuple(encodings or _DEFAULT_ENCODINGS)
    raw = open(path, 'rb').read()
    last_error = None
    for enc in candidates:
        try:
            return raw.decode(enc)
        except UnicodeDecodeError as exc:
            last_error = exc
    _ = last_error
    return raw.decode('utf-8', errors='replace')


def write_text_file(path: str, content: str, encoding: str = 'utf-8') -> None:
    with open(path, 'w', encoding=encoding, newline='\n') as f:
        f.write(content)


def sanitize_init_script(text: str) -> str:
    """修复 init.txt 中丢失 # 的注释行（如「默认值」被当成变量名）。"""
    lines = []
    for line in (text or '').splitlines():
        stripped = line.strip()
        if (
            stripped
            and not stripped.startswith('#')
            and '=' not in stripped
            and not stripped.startswith(('import ', 'from ', 'def ', 'class ', '@'))
        ):
            lines.append('#' + stripped)
        else:
            lines.append(line.rstrip('\r'))
    return '\n'.join(lines).strip() + '\n'
