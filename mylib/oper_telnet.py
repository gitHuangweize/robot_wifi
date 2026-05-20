# coding=utf-8
import re
import telnetlib


class oper_telnet:
    def __init__(self):
        self.tn = None
        self.prompt = b"#"

    def _expect(self, patterns, timeout=10):
        index, match, data = self.tn.expect(patterns, timeout)
        if index < 0:
            raise TimeoutError(f"telnet 等待提示超时: {patterns}")
        return match, data

    def connect(self, host, port=23, username="", password="", prompt="#", timeout=10):
        self.close()
        self.tn = telnetlib.Telnet(host, int(port), timeout)
        self.prompt = prompt.encode("utf-8")

        if username:
            self._expect(
                [
                    re.compile(rb"[Ll]ogin[: ]*$"),
                    re.compile(rb"[Uu]ser(name)?[: ]*$"),
                ],
                timeout,
            )
            self.tn.write(username.encode("utf-8") + b"\n")

        if password:
            self._expect([re.compile(rb"[Pp]assword[: ]*$")], timeout)
            self.tn.write(password.encode("utf-8") + b"\n")

        self.tn.read_until(self.prompt, timeout)
        return True

    def run_commands(self, commands, timeout=10):
        results = []
        for cmd in commands:
            cmd = cmd.strip()
            if not cmd:
                continue
            self.tn.write(cmd.encode("utf-8") + b"\n")
            output = self.tn.read_until(self.prompt, timeout).decode("utf-8", errors="ignore")
            results.append(output)
        return results

    def close(self):
        if self.tn:
            try:
                self.tn.close()
            finally:
                self.tn = None
