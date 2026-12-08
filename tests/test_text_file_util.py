# coding=utf-8
import os
import tempfile
import unittest

from mylib.text_file_util import read_text_file, sanitize_init_script, write_text_file


class TextFileUtilTest(unittest.TestCase):
    def test_read_utf8(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'a.txt')
            write_text_file(path, "#默认值\nping='1'\n")
            text = read_text_file(path)
            self.assertIn('默认值', text)
            self.assertIn("ping='1'", text)

    def test_read_gbk(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = os.path.join(tmp, 'b.txt')
            raw = "#默认值\nping='1'\n".encode('gbk')
            with open(path, 'wb') as f:
                f.write(raw)
            text = read_text_file(path)
            self.assertIn('默认值', text)
            self.assertIn("ping='1'", text)

    def test_sanitize_broken_comment(self):
        text = sanitize_init_script("\n默认值\nping='1'\n")
        self.assertTrue(text.lstrip().startswith('#默认值'))
        compile(text, 'init', 'exec')


if __name__ == '__main__':
    unittest.main()
