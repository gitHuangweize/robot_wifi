# coding:utf-8

import re
import time

import xlrd
import xlwt
from xlutils.copy import copy
from tcp_remote.report_excel import print2


class oper_excel():
    def __init__(self):
        self.file_name = ''

    def create_file(self, name, sheet):
        workbook = xlwt.Workbook(encoding="utf-8")  # 实例化book对象
        workbook.add_sheet(sheet)  # 生成sheet
        workbook.save(name)

    def set_file(self, file_name, sheet_name):
        if not file_name:  # 否则write_value会不停新建文件
            file_name = self.file_name
        self.wb = xlrd.open_workbook(filename=file_name, formatting_info=True)  # 打开excel文件
        self.sheet = self.wb.sheet_by_name(sheet_name)  # 获取sheet名单
        self.file_name = file_name
        self.sheet_name = sheet_name

    def get_write_obj(self):
        self.wb1 = copy(self.wb)  # 将xlrd的对象转化为xlwt的对象
        self.sheet1 = self.wb1.get_sheet(self.sheet_name)

    def write_value(self, row, col, value,red=False,back=False):
        # style = "font:colour_index red;"
        # red_style = xlwt.easyxf(style)
        # self.sheet1.write(row, col, value, red_style)
        self.sheet1.write(row, col, value, self.set_style(red=red,back=back))
        try:
            self.wb1.save(self.file_name)
        except PermissionError as e:
            # a = re.sub('\d', '', self.file_name.split('.')[0])
            old = self.file_name
            # self.file_name = a + time.strftime('%H%M%S') + '.xls'
            a = self.file_name.split('/')[-1]
            self.file_name = self.file_name.replace(a, a.replace('.xls', f'_new_{time.strftime("%H%M%S")}.xls'))
            print2(f'文件{old}被其他程序打开，无法保存，另存为{self.file_name}')
            self.wb1.save(self.file_name)
            time.sleep(1)
            self.set_file(self.file_name,self.sheet_name)
            self.get_write_obj()


    def get_cell_value(self, row, col):
        data = self.sheet.cell_value(int(row), int(col))
        try:
            return int(data)
        except:
            return str(data)

    def get_max_lines(self):
        '''获取行数'''
        return self.sheet.nrows

    def get_max_cols(self):
        '''获取列数'''
        return self.sheet.ncols

    def get_line_value(self, row, start_colx=0, end_colx=None):
        '''获取行数据'''
        return self.sheet.row_values(row, start_colx, end_colx)

    def get_col_value(self, col, start_rowx=0, end_rowx=None):
        '''获取列数据'''
        return self.sheet.col_values(col, start_rowx, end_rowx)

    def get_excel_data(self):
        '''获取excel表中的数据，返回从左到右，从上到下的数据的列表'''
        list1 = []
        self.line_num = self.get_max_lines()
        self.col_num = self.get_max_cols()
        for i in range(self.get_max_lines() - 1):
            for j in range(self.get_max_cols()):
                list1.append(self.get_cell_value(i + 1, j))
        return list1

    @staticmethod
    def set_style(name='宋体', height=220, bold=False, red=False, back=False):
        style = xlwt.XFStyle()  # 初始化样式
        font = xlwt.Font()  # 为样式创建字体
        font.name = name  # 定义具体的字体
        font.bold = bold  # 定义是否加粗
        # font.bold = True
        if red:
            font.colour_index = 0x0A # 定义字体颜色 xlwt\Style.py 308行 0x08是黑色，0x0A是是红色
        font.height = height  # 定义字体大小  220就是11号字体，大概就是11*20得来的吧
        style.font = font  # 最终把自定义的字体，定义到风格里面

        alignment = xlwt.Alignment()  # 设置字体在单元格的位置
        # alignment.horz = xlwt.Alignment.HORZ_CENTER  # 水平方向 居中：HORZ_CENTER  左对齐：HORZ_LEFT  右对齐：HORZ_RIGHT
        alignment.vert = xlwt.Alignment.VERT_CENTER  # 垂直方向 居中：VERT_CENTER  顶部对齐：VERT_TOP  底部对齐：VERT_BOTTOM
        alignment.horz = xlwt.Alignment.HORZ_LEFT  # 水平左对齐
        style.alignment = alignment

        border = xlwt.Borders()  # 给单元格加框线
        border.left = xlwt.Borders.THIN  # 左
        border.top = xlwt.Borders.THIN  # 上
        border.right = xlwt.Borders.THIN  # 右
        border.bottom = xlwt.Borders.THIN  # 下
        border.left_colour = 0x40  # 设置框线颜色，0x40是黑色，颜色真的巨多，都晕了
        border.right_colour = 0x40
        border.top_colour = 0x40
        border.bottom_colour = 0x40
        style.borders = border

        if back:
            pattern = xlwt.Pattern()
            pattern.pattern = pattern.SOLID_PATTERN
            pattern.pattern_fore_colour = 0x12A  #浅绿色
            style.pattern = pattern

        return style
#
# if __name__ == '__main__':
#     o = oper_excel()
#     o.create_file('123.xls', 'Sheet1')
#     o.set_file('123.xls', 'Sheet1')
#     o.get_write_obj()
#     for i in range(5):
#         # o.set_file('123.xls', 'Sheet1')
#         print2(i, o.get_max_lines() + 2)
#         # o.write_value(i, 0, i,True,back=True)
#         o.write_value(i, 0, 'aaa')



