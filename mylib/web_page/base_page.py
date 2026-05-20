# coding:utf-8
import os, time

import selenium.webdriver.support.ui as ui
from selenium import webdriver
from selenium.webdriver.support.wait import WebDriverWait
from selenium.webdriver.support.ui import Select
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.common.action_chains import ActionChains
from tcp_remote.report_excel import *


# 在类里定义一个装饰器，报错的时候就截图
def screen_img(func):  # func接收body
    @wraps(func)
    def wrapper(self, *args, **kwargs):  # self,接收body里的self,也就是类实例
        try:
            return func(self, *args, **kwargs)
        except Exception as e:
            if 'bp' in dir(self):
                err_path = self.bp.screenshot_img()
                url = self.driver.current_url
                print2('e',e)
                if 'ERR_CONNECTION_TIMED_OUT' in e.args[0]:
                    raise Exception('报错信息: %s,截图路径:%s' % ('打开%s失败，' % url + e.args[0], err_path))
                elif 'open_web' == func.__name__ and 'Timed out receiving message' in str(e):
                    # if 'func' in kwargs:
                    #     kwargs['func']('打开%s失败' % args[0])
                    raise Exception('报错信息: %s,截图路径:%s' % ('打开%s失败，' % args[0] + e.args[0], err_path))
                else:
                    raise Exception('报错信息: %s,url:%s,截图路径:%s' % (e, url, err_path))
            else:
                raise
    return wrapper

class base_page(object):
    def __init__(self, driver):
        self.driver = driver
        self.timeout = 5
        self.t = 5

    def highlight_element(self, loc, by='xpath'):
        '''元素高亮显示'''
        element = self.driver.find_element(by, loc)
        self.driver.execute_script("arguments[0].setAttribute('style', arguments[1]);", element,
                                   "background: yellow; border: 2px solid red;")

    def find_element(self, loc, by='xpath', display=True):
        '''显式等待，查找元素，返回元素对象'''
        if display:
            self.highlight_element(loc, by)  # 元素高亮
        ele = WebDriverWait(self.driver, self.timeout, self.t).until(EC.presence_of_element_located((by, loc)))
        return ele

    def find_elements(self, loc, by='xpath'):
        '''显式等待，查找元素，返回对象列表'''
        try:
            eles = WebDriverWait(self.driver, self.timeout, self.t).until(
                EC.presence_of_all_elements_located((by, loc)))
            return eles
        except:
            return ''

    def get(self, url):
        self.driver.get(url)

    def screenshot_img(self, methodName='img'):
        '''错误截图'''
        file_path = os.getcwd() + os.sep
        if not os.path.exists(file_path):
            os.mkdir(file_path)
        date_time = time.strftime('%Y%m%d %H%M%S', time.localtime(time.time()))
        img_name = file_path + date_time + ' ' + methodName + '.png'
        print2('截图路径',img_name)
        # try:
        self.driver.get_screenshot_as_file(img_name)
        # except NameError as e:
        #     self.driver.get_windows_img()
        return img_name

    def clear_and_input(self, loc, by='xpath', value=''):
        '''清空并输入内容'''
        # print2('loc', loc, by, value)
        self.find_element(loc, by).clear()
        self.find_element(loc, by).send_keys(value)

    def get_text(self, loc, by='xpath'):
        '''获取文本 '''
        return self.find_element(loc, by).text


    def get_cont(self, loc, by='xpath'):
        try:
            a = self.get_text(loc, by)
            # print2('text', a)
            if a == '':
                a = self.get_attribute(loc, by, 'value')
                # print2('value', a)
            return a
        except Exception as e:
            print2('get_cont',e)

    def find_ele_in_list1(self, key_list, value_list, start='//*', end=""):
        """
        返回key_list, value_list配对的xpath表达式，中间用or连接
        如果找到表达式的值，返回元素对象，否则返回False。使用xpath路径
        key_list=['@name','text()']
        value_list=['apply','name']
        ts.find_ele_in_list1(key_list, value_list,"//input","/td")
        """
        cont0 = ''
        for key in key_list:
            for arg in value_list:
                cont1 = 'contains(%s,"%s")' % (key, arg)
                if cont0 == "":
                    cont0 = cont1
                else:
                    cont0 += ' or ' + cont1
            cont2 = '%s[%s]%s' % (start, cont0, end)
            # print2(cont2)
        try:
            ele = self.find_element(cont2)
        except:
            return False
        else:
            return ele  # 这里不会报错，通过在该方法的返回值后面添加.text使获取到非元素的时候报错

    def refresh(self):
        self.driver.refresh()

    #     # 切换进入表单
    #
    # def switch_in_iframe(self, index_locator):
    #     '''切出iframe后再切入iframe'''
    #     try:
    #         self.switch_out_iframe()
    #         self.driver.switch_to.frame(index_locator)
    #         # driver.switch_to.frame(self.find_element(xpath,loc))
    #     except Exception as e:
    #         print2("iframe切换异常，%s" % index_locator)
    #
    # def switch_out_iframe(self):
    #     '''切出iframe'''
    #     self.driver.switch_to.default_content()
    #
    # def switch_in_iframe0(self, index_locator):
    #     '''在当前frame中直接切入下一层iframe'''
    #     try:
    #         self.driver.switch_to.frame(index_locator)
    #     except Exception as e:
    #         print2('切换%s异常' % index_locator)

    def get_select_all_option(self, loc, by='xpath'):
        '''获取select所有选项'''
        ele = self.find_element(loc, by)
        l = []
        # print2(Select(ele).options)
        for t in Select(ele).options:
            l.append(t.text)
        return l

    def exists_element(self, loc, by='xpath'):
        '''判断元素是否存在'''
        try:
            self.driver.find_element(loc, by)
            return True
        except:
            return False

    # def switch_handel(self):
    #     '''浏览器切换窗口'''
    #     all_handles = self.driver.window_handles
    #     for handle in all_handles:
    #         self.driver.switch_to.window(handle)

    def input_and_KeyEnter(self, loc, by='xpath', value=''):
        '''输入并回车'''
        self.find_element(loc, by).send_keys(value)
        self.find_element(loc, by).send_keys(Keys.ENTER)

    def click(self, loc, by='xpath'):
        '''点击元素'''
        self.find_element(loc, by).click()

    def click_ele(self, ele):
        ele.click()

    def switch_out_iframe(self):
        '''切出iframe'''
        self.driver.switch_to.default_content()

    def switch_in_iframe(self, index_locator):
        '''切出iframe后再切入iframe'''
        try:
            self.switch_out_iframe()
            self.driver.switch_to.frame(index_locator)
            # driver.switch_to.frame(self.find_element(xpath,loc))
        except Exception as e:
            print2("iframe切换异常，%s"%index_locator)

    def switch_in_iframe0(self, index_locator):
        '''在当前frame中直接切入下一层iframe'''
        try:
            self.driver.switch_to.frame(index_locator)
        except Exception as e:
            print2('切换%s异常' % index_locator)
    # def get_col_text(self, loc, by='xpath', row, col):
    #     '''传入table定位，by,loc 获取table中row行，col列的文本 '''
    #     table_ele = self.find_element(loc, by)
    #     try:
    #         rows = table_ele.find_elements(By.TAG_NAME("tr"))
    #         cols = rows(row).find_elements(By.TAG_NAME("td"))
    #         return cols(col).text
    #     except:
    #         return None
    # return self.find_element(loc, by).text

    def get_title(self):
        '''获取title'''
        return self.driver.title

    def get_attribute(self, loc, by='xpath', name=''):
        '''获取元素属性值'''
        return self.find_element(loc, by).get_attribute(name)

    def get_attributes(self, loc, by='xpath', name=''):
        '''通过tag_name获取多个位置的属性值'''
        eles = self.find_elements(loc, by)
        list1 = []
        for i in range(len(eles)):
            list1.append(eles[i].get_attribute(name))
        return list1

    # 移动鼠标悬停在某元素上
    def move_to_element_and_click(self, loc, by='xpath'):
        '''移动鼠标悬停在某元素上'''
        xm = self.find_element(loc, by)
        webdriver.ActionChains(self.driver).click(xm).perform()

    def move_to_element(self, loc, by='xpath'):
        '''鼠标悬停操作'''
        ele = self.find_element(loc, by)
        webdriver.ActionChains(self.driver).move_to_element(ele).perform()

    def is_alert(self, timeout=3):
        '''判断alert,存在返回alert实例，不存在，返回false'''
        try:
            result = WebDriverWait(self.driver, timeout, 5).until(EC.alert_is_present())
            return result
        except:
            return False

    def check_alert(self):
        '''发现alert，返回alert文本。否则返回False'''
        alert = self.is_alert()
        if alert:
            alert = self.driver.switch_to.alert
            print2(alert.text)
            return alert.text
        else:
            return False

    def switch_alert(self):
        '''切换alert'''
        r = self.is_alert()
        if not r:
            print2("alert不存在")
        else:
            return r

    def element_is_visibility(self, loc, by='xpath', timeout=10):
        '''显式等待直到元素可见'''
        try:
            ui.WebDriverWait(self.driver, timeout).until(lambda driver: driver.find_element(loc, by).is_displayed())
            return self.find_element(loc, by)
        except TimeoutError:
            print2("未找到%s" % (loc))
            return False

    def js_slide(self, loc, by='xpath'):
        '''js滚动浏览器,滚动到指定元素位置'''
        target = self.find_element(loc, by)
        self.driver.execute_script("arguments[0].scrollIntoView();", target)

    def js_slide_top(self):
        '''滚动到顶部'''
        js = "window.scrollTo(0,0)"
        self.driver.execute_script(js)

    def js_slide_end(self, x=0):
        '''滚动到底部'''
        js = "window.scrollTo(%s,document.body.scrollHeight)" % x
        self.driver.execute_script(js)

    def kill_driver(self, driver_name):
        '''结束浏览器进程'''
        if driver_name[-4:].lower() != ".exe":
            driver_name += ".exe"
        os.system("taskkill /f /im " + driver_name)

    def select_by_index(self, loc, by='xpath', index=0):
        '''通过索引,index是索引第几个，从0开始，默认选第一个'''
        ele = self.find_element(loc, by)  # 定位select这一栏
        Select(ele).select_by_index(index)

    def select_by_value(self, loc, by='xpath', value=''):
        '''选择下拉框的某一个值'''
        ele = self.find_element(loc, by)
        Select(ele).select_by_value(value)

    def select_by_text(self, loc, by='xpath', text=''):
        '''选择下拉框的某一个值'''
        ele = self.find_element(loc, by)
        Select(ele).select_by_visible_text(text)

    def get_select_text(self, loc, by='xpath'):
        '''获取第一个挑选的select值'''
        ele = self.find_element(loc, by)
        rs = [i.text for i in Select(ele).all_selected_options]
        if rs == []:
            return ''  # 空列表即select中没有内容
        return rs[0]  # 非空则返回第一个

    def get_select_all_option(self ,loc, by='xpath'):
        '''获取select所有选项'''
        ele = self.find_element(loc,by)
        l = []
        # print2(Select(ele).options)
        for t in Select(ele).options:
            l.append(t.text)
        return l

    def get_elements_text(self, loc, by='xpath'):
        '''获取文本'''
        eles = self.find_elements(loc, by)
        text = eles.text
        return text

    # def forward(self):
    #     '''浏览器前进'''
    #     self.driver.forward()

    # def wait(self, wait_time):
    #     '''等待wait_time,调用time.sleep'''
    #     time.sleep(wait_time)
    #     print2(u"【等待】:%s秒" % wait_time)

    # def back(self):
    #     '''浏览器后退'''
    #     self.driver.back()

    def quit(self):
        '''关闭浏览器'''
        self.driver.quit()

    def get_cookies(self):
        return self.driver.get_cookies()

    # def get_attribute_ele(self, ele, name):
    #     '''获取元素属性值'''
    #     return ele.get_attribute(name)

    # def input_ele(self, ele, value):
    #     '''往输入框输入内容'''
    #     ele.send_keys(value)
    #
    # def alert_confirm(self, throw_err=True):
    #     is_alert = self.is_alert()
    #     if is_alert:
    #         alert = self.driver.switch_to.alert
    #         cont = alert.text
    #         print2(cont)
    #         alert.accept()
    #         return cont
    #     else:
    #         if throw_err:
    #             raise Exception('not found alert')
    #         else:
    #             print2('not found alert')

    def click_action_ele(self, ele):
        """模拟鼠标点击元素，因为有些元素对象不支持直接click()"""
        ActionChains(self.driver).move_to_element(ele).move_by_offset(5, 5).click().perform()

    def click_action(self, loc, by='xpath'):
        """模拟鼠标点击元素，因为有些元素对象不支持直接click()"""
        ele = self.find_element(loc, by)
        ActionChains(self.driver).move_to_element(ele).move_by_offset(5, 5).click().perform()

    def execute_script(self, loc):
        return self.driver.execute_script(loc)

    def alert_confirm(self, throw_err=True):
        is_alert = self.is_alert()
        if is_alert:
            alert = self.driver.switch_to.alert
            cont = alert.text
            print2(cont)
            alert.accept()
            return cont
        else:
            if throw_err:
                raise Exception('not found alert')
            else:
                print2('not found alert')

    # def upload(self, filePath):
    #     '''
    #     通过pywin32模块实现文件上传的操作，这里要注意的是必须在打开了上传窗口后才能用
    #     :param filePath: 文件的绝对路径
    #     :param browser_type: 浏览器类型（默认值为chrome）
    #     :return:
    #     '''
    #     title = "打开"
    #     # 找元素
    #     # 一级窗口"#32770","打开"
    #     dialog = win32gui.FindWindow("#32770", u'%s' % title)
    #     print2(dialog)
    #     # 向下传递
    #     ComboBoxEx32 = win32gui.FindWindowEx(dialog, 0, "ComboBoxEx32", None)  # 二级
    #     comboBox = win32gui.FindWindowEx(ComboBoxEx32, 0, "ComboBox", None)  # 三级
    #     # 编辑按钮
    #     edit = win32gui.FindWindowEx(comboBox, 0, 'Edit', None)  # 四级
    #     # 打开按钮
    #     button = win32gui.FindWindowEx(dialog, 0, 'Button', "打开(&O)")  # 二级
    #     # 输入文件的绝对路径，点击“打开”按钮
    #     win32gui.SendMessage(edit, win32con.WM_SETTEXT, None, filePath)  # 发送文件路径
    #     win32gui.SendMessage(dialog, win32con.WM_COMMAND, 1, button)  # 点击打开按钮

    def get_current_url(self):
        return self.driver.current_url

    # def confirm_accept(self):
    #     '''对confirm弹窗的处理，点击确认'''
    #     self.find_element("id", "confirm")
    #     self.driver.switchTo().alert().accept()

    # def get_checkbox_status(self, loc, by='xpath'):
    #     checked = self.driver.find_element(loc, by).is_selected()
    #     return checked

    # def checkbox_0_1(self, loc, by='xpath'):
    #     '''True是返回'1'，False返回'0'''''
    #     if self.get_checkbox_status(by, loc):
    #         return '1'
    #     else:
    #         return '0'

    def reload_in_frame(self):
        self.execute_script('window.location.reload(true);')

    def add_cookie(self):
        self.driver.add_cookie(cookie_dict={'name': 'sysauth','value':'01684700ffbc693cb217bf3a1883d3bb'})
        # 'f58a402ca1d411176734a019a3b7b13f'

    def wait(self, wait_time):
        '''等待wait_time,调用time.sleep'''
        time.sleep(wait_time)
        print2(u"【等待】:%s秒" % wait_time)