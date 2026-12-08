# coding=utf-8
import os
import tempfile
import unittest

import xlwt

from mylib.oper_charts import (
    _cell_empty,
    _xtick_style,
    load_roaming_rows,
    safe_convert_to_float,
    save_roaming_charts_png,
)


def _write_sample_xls(path: str):
    book = xlwt.Workbook()
    sheet = book.add_sheet('打流结果')
    sheet.write(0, 0, 'tester')
    sheet.write(0, 5, 'nic-a')
    sheet.write(1, 1, '起点')
    sheet.write(1, 2, '终点')
    rows = [
        ('A', 'B', 10.5, 4.2, 12.0),
        ('B', 'C', 8.0, 3.1, 9.5),
    ]
    for idx, (start, end, down, up, move_t) in enumerate(rows, start=2):
        sheet.write(idx, 1, start)
        sheet.write(idx, 2, end)
        sheet.write(idx, 5, down)
        sheet.write(idx, 6, up)
        sheet.write(idx, 9, move_t)
    book.save(path)


class OperChartsTests(unittest.TestCase):
    def test_safe_convert_and_empty(self):
        self.assertTrue(_cell_empty(None))
        self.assertTrue(_cell_empty(''))
        self.assertEqual(safe_convert_to_float('1.5'), 1.5)
        self.assertEqual(safe_convert_to_float(None), 0.0)
        self.assertEqual(safe_convert_to_float('x'), 0.0)

    def test_xtick_style(self):
        self.assertEqual(_xtick_style(3)[0], 15)
        self.assertEqual(_xtick_style(16)[0], 60)

    def test_load_and_save_chart(self):
        with tempfile.TemporaryDirectory() as tmp:
            xls_path = os.path.join(tmp, 'roaming_report.xls')
            _write_sample_xls(xls_path)
            data, sheet = load_roaming_rows(xls_path)
            self.assertEqual(sheet.name, '打流结果')
            self.assertEqual(data['起点'], ['A', 'B'])
            self.assertEqual(data['路径'][0], 'A → B')
            self.assertEqual(data['wifi发送/下载速率'][0], 10.5)
            png_path = save_roaming_charts_png(xls_path)
            self.assertTrue(os.path.isfile(png_path))
            self.assertGreater(os.path.getsize(png_path), 1000)


if __name__ == '__main__':
    unittest.main()
