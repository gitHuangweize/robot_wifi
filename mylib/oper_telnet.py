# coding=utf-8
import re
import telnetlib


class oper_telnet:
    def __init__(self):
        self.tn = None
        self.prompt = b"#"
        self.login_patterns = [
            re.compile(rb"[Ll]ogin[: ]*$"),
            re.compile(rb"[Uu]ser(name)?[: ]*$"),
        ]
        self.password_patterns = [re.compile(rb"[Pp]assword[: ]*$")]
        self.auth_fail_patterns = [
            re.compile(rb"incorrect", re.IGNORECASE),
            re.compile(rb"fail(ed|ure)?", re.IGNORECASE),
            re.compile(rb"invalid", re.IGNORECASE),
            re.compile(rb"denied", re.IGNORECASE),
            re.compile(rb"bad password", re.IGNORECASE),
        ]

    def _expect(self, patterns, timeout=10):
        index, match, data = self.tn.expect(patterns, timeout)
        if index < 0:
            raise TimeoutError(f"telnet 等待提示超时: {patterns}")
        return match, data

    def _wait_for_shell(self, timeout=10):
        patterns = [re.escape(self.prompt)] + self.auth_fail_patterns + self.password_patterns + self.login_patterns
        index, match, data = self.tn.expect(patterns, timeout)
        if index < 0:
            raise TimeoutError("telnet 登录超时，未进入命令行提示符")
        if index == 0:
            return True
        text = data.decode("utf-8", errors="ignore").strip()
        if index <= len(self.auth_fail_patterns):
            raise PermissionError(f"Telnet用户名或密码错误: {text or '认证失败'}")
        raise PermissionError(f"Telnet未登录成功，设备重新请求认证: {text or '请检查用户名、密码或提示符'}")

    def connect(self, host, port=23, username="", password="", prompt="#", timeout=10):
        self.close()
        self.tn = telnetlib.Telnet(host, int(port), timeout)
        self.prompt = prompt.encode("utf-8")

        if username:
            self._expect(self.login_patterns, timeout)
            self.tn.write(username.encode("utf-8") + b"\n")

        if password:
            self._expect(self.password_patterns, timeout)
            self.tn.write(password.encode("utf-8") + b"\n")

        self._wait_for_shell(timeout)
        return True

    def run_commands(self, commands, timeout=10):
        results = []
        for cmd in commands:
            cmd = cmd.strip()
            if not cmd:
                continue
            output = self.run_command(cmd, timeout)
            results.append(output)
        return results

    def run_command(self, cmd, timeout=10):
        self.tn.write(cmd.encode("utf-8") + b"\n")
        output = self.tn.read_until(self.prompt, timeout).decode("utf-8", errors="ignore")
        if self.prompt.decode("utf-8", errors="ignore") not in output:
            raise TimeoutError(f"Telnet命令执行超时: {cmd}")
        return output

    def close(self):
        if self.tn:
            try:
                self.tn.close()
            finally:
                self.tn = None
