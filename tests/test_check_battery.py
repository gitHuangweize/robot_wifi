# coding=utf-8
import unittest

from mylib.check_battery import should_warn_low_battery


class CheckBatteryTest(unittest.TestCase):
    def test_no_battery_dict_no_warn(self):
        info = {
            "电量百分比": None,
            "是否接通电源": "未知",
            "剩余时间（秒）": "未检测到电池",
        }
        self.assertFalse(should_warn_low_battery(info))

    def test_legacy_string_no_warn(self):
        self.assertFalse(should_warn_low_battery("未检测到电池"))

    def test_unplugged_low_battery_warns(self):
        info = {"电量百分比": 90, "是否接通电源": "否"}
        self.assertTrue(should_warn_low_battery(info))

    def test_plugged_no_warn(self):
        info = {"电量百分比": 50, "是否接通电源": "是"}
        self.assertFalse(should_warn_low_battery(info))


if __name__ == '__main__':
    unittest.main()
