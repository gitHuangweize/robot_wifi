# coding=utf-8
"""Telnet 客户端抽象与标准库实现。"""

from __future__ import annotations

import re
from abc import ABC, abstractmethod


class TelnetClient(ABC):
    """抽象接口，便于后续替换 telnetlib（Python 3.13+）。"""

    @abstractmethod
    def connect(self, host, port=23, username='', password='', prompt='#', timeout=10):
        raise NotImplementedError

    @abstractmethod
    def run_command(self, cmd, timeout=10):
        raise NotImplementedError

    @abstractmethod
    def close(self):
        raise NotImplementedError


class StdlibTelnetClient(TelnetClient):
    """基于标准库 telnetlib 的实现（Python 3.11）。"""

    def __init__(self):
        self._tn = None
        self._prompt = b'#'
        self._login_patterns = [
            re.compile(rb'[Ll]ogin[: ]*$'),
            re.compile(rb'[Uu]ser(name)?[: ]*$'),
        ]
        self._password_patterns = [re.compile(rb'[Pp]assword[: ]*$')]
        self._auth_fail_patterns = [
            re.compile(rb'incorrect', re.IGNORECASE),
            re.compile(rb'fail(ed|ure)?', re.IGNORECASE),
            re.compile(rb'invalid', re.IGNORECASE),
            re.compile(rb'denied', re.IGNORECASE),
            re.compile(rb'bad password', re.IGNORECASE),
        ]

    def _telnetlib(self):
        import telnetlib
        return telnetlib

    def connect(self, host, port=23, username='', password='', prompt='#', timeout=10):
        self.close()
        telnetlib = self._telnetlib()
        self._tn = telnetlib.Telnet(host, int(port), timeout)
        self._prompt = prompt.encode('utf-8')
        if username:
            self._expect(self._login_patterns, timeout)
            self._tn.write(username.encode('utf-8') + b'\n')
        if password:
            self._expect(self._password_patterns, timeout)
            self._tn.write(password.encode('utf-8') + b'\n')
        self._wait_for_shell(timeout)
        return True

    def _expect(self, patterns, timeout=10):
        index, match, data = self._tn.expect(patterns, timeout)
        if index < 0:
            raise TimeoutError(f'telnet 等待提示超时: {patterns}')
        return match, data

    def _wait_for_shell(self, timeout=10):
        patterns = (
            [re.escape(self._prompt)]
            + self._auth_fail_patterns
            + self._password_patterns
            + self._login_patterns
        )
        index, match, data = self._tn.expect(patterns, timeout)
        if index < 0:
            raise TimeoutError('telnet 登录超时，未进入命令行提示符')
        if index == 0:
            return True
        text = data.decode('utf-8', errors='ignore').strip()
        if index <= len(self._auth_fail_patterns):
            raise PermissionError(f'Telnet用户名或密码错误: {text or "认证失败"}')
        raise PermissionError(
            f'Telnet未登录成功，设备重新请求认证: {text or "请检查用户名、密码或提示符"}'
        )

    def run_command(self, cmd, timeout=10):
        self._tn.write(cmd.encode('utf-8') + b'\n')
        output = self._tn.read_until(self._prompt, timeout).decode('utf-8', errors='ignore')
        prompt_text = self._prompt.decode('utf-8', errors='ignore')
        if prompt_text not in output:
            raise TimeoutError(f'Telnet命令执行超时: {cmd}')
        return output

    def close(self):
        if self._tn:
            try:
                self._tn.close()
            finally:
                self._tn = None
