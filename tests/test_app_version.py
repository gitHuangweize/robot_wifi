# coding=utf-8
import importlib
import sys
import types
import unittest
from datetime import datetime
from unittest import mock

from mylib import app_version


class AppVersionTests(unittest.TestCase):
    def test_fallback_uses_today(self):
        fake = types.ModuleType('mylib._build_version')
        # 无 APP_VERSION 时回退
        with mock.patch.dict(sys.modules, {'mylib._build_version': fake}):
            importlib.reload(app_version)
            self.assertEqual(app_version.get_app_version(), datetime.now().strftime('%y%m%d'))

    def test_build_version_injected(self):
        fake = types.ModuleType('mylib._build_version')
        fake.APP_VERSION = '261208'
        with mock.patch.dict(sys.modules, {'mylib._build_version': fake}):
            importlib.reload(app_version)
            self.assertEqual(app_version.get_app_version(), '261208')
            self.assertEqual(app_version.get_window_title(), 'robot wifi 261208 hhh')
            self.assertEqual(app_version.get_window_title(''), 'robot wifi 261208')

    def tearDown(self):
        sys.modules.pop('mylib._build_version', None)
        importlib.reload(app_version)


if __name__ == '__main__':
    unittest.main()
