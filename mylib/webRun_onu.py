import os
import sys
import pyautogui
from selenium import webdriver

from web_page.base_method import *
from web_page import base_page
from web_page.HG5020 import HG5020
from web_page.HG323DAC import HG323DAC
from web_page.HG3221D import HG3221D
from web_page.HG3232AXT import HG3232AXT


from web_page.Globe_HG3221D import Globe_HG3221D
from web_page.HG5013 import HG5013
from tcp_remote.report_excel import *
from mythread import *

class webRun_onu:
    def __init__(self):
    #     os.system('chcp 65001')
        import logging
        urllib3_logger = logging.getLogger('urllib3')
        urllib3_logger.setLevel(logging.ERROR)
        self.https=False

    @base_page.screen_img
    def new_init(self, hide_web, mydriver):
        if 'mode' not in dir(self):
            self.mode = 0
        print2('init onu web')
        options = webdriver.ChromeOptions()
        options.add_argument('lang=en_US')
        options.add_experimental_option('excludeSwitches', ['enable-automation'])
        self.driver_width, self.driver_height = pyautogui.size()  # 通过pyautogui方法获得屏幕尺寸
        print2('web width',self.driver_width, self.driver_height)
        if hide_web:
              #屏蔽箱旁边的电脑不能后台运行
            options.add_argument('--headless')  # 后台运行

            options.add_argument('--window-size=%sx%s' % (self.driver_width, self.driver_height))  # 设置浏览器窗口大小
        else:
            options.add_argument('--start-maximized')

        options.add_argument('--ignore-certificate-errors')  # 忽略证书告警
        options.add_argument('--ignore-ssl-errors')

        options.add_argument("--disable-extensions")   #Selenium Python 接收渲染器错误消息超时Timed out receiving message from renderer: 10.000
        options.add_argument('--dns-prefetch-disable')
        # options.add_experimental_option('extensionLoadTimeout', 60000)
        # 下面四行供调试时使用
        path = r'D:\auto_chrome'
        options.add_argument("--remote-debugging-port=9223")
        options.add_argument(r"--user-data-dir={}".format(path))
        # options.add_experimental_option("debuggerAddress", "127.0.0.1:9223")
        # s = Service(executable_path=mydriver)  #python3.77  selenium==4.11.200000
        # self.driver = webdriver.Chrome(service=s, options=options)  #3.77
        print2('浏览器驱动路径', os.path.abspath(mydriver))
        try:
            self.driver = webdriver.Chrome(executable_path=mydriver, options=options)
            self.driver.set_window_size(self.driver_width, self.driver_height)
        except Exception as e:
            print2(traceback.format_exc())
            raise
        self.bp = base_page.base_page(self.driver)
        self.onu_web = base_method(self.driver)
        print2('init onu web success')

    @base_page.screen_img
    def open_web(self, ip, init=True, hide_web=True, func='', mydriver=sys.path[0] + r'\..\chromedriver.exe'):
        if init:
            self.new_init(hide_web, mydriver)  #True的时候最大化

        print2('open %s' % ip)
        self.ip = ip
        if not self.https:
            self.driver.set_page_load_timeout(5)
            try:
                self.driver.get('http://'+ip)
            except:
                self.driver.get('https://' + ip)
                self.https = True
        else:
            self.driver.get('https://' + ip)
        self.driver.execute_script(f"window.innerWidth={self.driver_width};")
        self.driver.execute_script(f"window.innerHeight={self.driver_height};")
        self.driver.set_page_load_timeout(60)
        print2('open %s success' % ip)
        time.sleep(1)
        if len(self.bp.find_elements('//title[text()="Privacy error"]')) > 0:
            self.bp.click('details-button', id)
            time.sleep(0.5)
            self.bp.click('proceed-link', id)
            time.sleep(0.5)

    def _check_logged_page(self):
        '''根据登录后的页面判断页面类型'''
        print2('已登录，检查登录后页面类型')
        # url1 = self.bp.get_current_url()  # 获取登录后的url地址
        # if 'start.ghtml' in url1:
        #     self.mode = 6
        #     print2('2801s')
        #     self.onu = V2801S(self.driver, self.bp)  # url判断
        # elif 'index.htm' == url1[-9:]:
        #     self.mode = 5
        #     print2('v2801rd')
        #     self.onu = V2801RD(self.driver, self.bp)  # url判断
        # if self.mode == 0:
        # try:
        current_url = self.bp.get_current_url()
        if 'luci/admin/newweb' in current_url:
            self.mode = 9
            print2('login after is 3232axt')
            self.onu = HG3232AXT(self.driver, self.bp)
        elif 'status/device_status/device_info' in current_url or 'user/user_network' in current_url:
            self.mode = 10
            print2('login after is HG5013')
            self.onu = HG5013(self.driver, self.bp)
        elif 'dashboard/dashboard' in current_url:
            self.mode = 10
            print2('login after is HG5013')
            time.sleep(0.5)
            self.bp.execute_script('''document.evaluate('//*[text()="Config Panel"]',document).iterateNext().click();''')
            time.sleep(1)
            self.onu = HG5013(self.driver, self.bp)
            if self.https:
                self.onu.r3610=True
        elif self.bp.find_elements('//*[@id="accordionTop"]'):
            self.mode = 7
            print2('login after is hg5020/hg5033')
            self.onu = HG5020(self.driver, self.bp)
        elif self.bp.find_elements('//*[@id="accordionSidebar"]'):
            # self.mode = 8
            # print2('login after is HG3110AX/325ax')
            # self.onu = HG3110AX(self.driver, self.bp)
            if len(self.bp.find_elements('//*[contains(@href,"globeathome")]'))>0:
                self.mode = 11
                print2('login after is Globe onu')
                self.onu = Globe_HG3221D(self.driver, self.bp)
            else:
                self.mode = 3
                print2('login after is HG3110AX/325ax/HG3221D')
                self.onu = HG3221D(self.driver, self.bp)
        else:
            self.bp.switch_out_iframe()  # 多次登录时没跳出frame
            cont = self.bp.get_attributes('//frame[@src]',xpath ,"src")
            for i in range(len(cont)):
                cont[i] = cont[i].split('/')[-1]
            if 'left.html' in cont:
                self.mode = 2
                print2('login after is HG323DAC')
                self.onu = HG323DAC(self.driver, self.bp)
        if 'psw24' in dir(self) and 'psw5' in dir(self):
            self.onu.psw24 = self.psw24
            self.onu.psw5 = self.psw5
        # except:
        #     self.bp.switch_out_iframe()  # 多次登录时没跳出frame
        #     cont = self.bp.get_attributes('//frame[@src]', "src")
        #     if len(cont) == 0:
        #         try:
        #             self.bp.find_element('//a[contains(@href,".html")]')
        #             self.mode = 3
        #             print2('v280x-3.1/HG3221D/323dac_v2/325dac')
        #             self.onu = HG3221D(self.driver, self.bp)
        #         except:
        #             pass
        #     else:
        #         try:
        #             for i in range(len(cont)):
        #                 cont[i] = cont[i].split('/')[-1]
        #         except:
        #             pass
        #         else:
        #             if 'left_en.html' in cont:
        #                 self.mode = 1
        #                 print2('323rwplus/323rw/v2801rw_1.1/2801rew')
        #                 self.onu = HG323RW(self.driver, self.bp)
        #             elif 'left.html' in cont:
        #                 self.mode = 2
        #                 print2('hg323dac/v2801rgw2.2/2801rw_3.1/2802rw_2.4/2802gwt_2.4')
        #                 self.onu = HG32xDAC(self.driver, self.bp)
        #             elif 'title.asp' in cont:
        #                 self.mode = 4
        #                 print2('v280xwt-1.5')
        #                 self.onu = V2802RGWT(self.driver, self.bp)

    def _check_log_page(self):
        '''通过登录页面检查onu型号'''
        current_url = self.bp.get_current_url()
        print2('检查登录页面型号')
        # if 'login.asp' in current_url:
        #     try:
        #         self.bp.find_element('//input[@name="username1"]')
        #         self.mode = 2  # 323dac/2801rgw2.2
        #         print2('xxxDac/2801rgw2.2')
        #         self.onu = HG32xDAC(self.driver, self.bp)
        #     except:
        #         self.bp.find_element('//input[@name="username"]')
        #         self.mode = 4  # 2801rwt
        #         print2('v280rwt_1.5/v2802rwt')
        #         self.onu = V2802RGWT(self.driver, self.bp)
        if 'login.html' in current_url:
            # try:
            #     self.bp.find_elements(id, 'canvas')
            # except:
            #     self.mode = 3  # 3221d
            #     print2('v2804rwt3.1/HG3221D/hg5022')
            #     self.onu = HG3221D(self.driver, self.bp)
            # else:
            if self.bp.find_elements('//input[@id="login_username" and (@readonly or @type="hidden")]'):
                self.mode = 7
                print2('login web is hg5020/hg5033')
                self.onu = HG5020(self.driver, self.bp)
            else:
                # '1111111'
                # self.mode = 8
                # print2('login web is HG3110AX/325ax')
                # self.onu = HG3110AX(self.driver, self.bp)
                self.mode = 3
                print2('login web is HG3110AX/325ax/HG3221D')
                self.onu = HG3221D(self.driver, self.bp)
        elif 'login.asp' in current_url:
            self.mode = 2
            print2('login web is HG323DAC')
            self.onu = HG323DAC(self.driver, self.bp)
        elif 'luci/admin/newweb' in current_url:
            self.mode = 9
            print2('login web is 3232axt')
            self.onu = HG3232AXT(self.driver, self.bp)
        elif 'cgi-bin/luci/admin/status/index.html' in current_url or len(self.bp.find_elements('//*[@class="row justify-content-center"]'))==2:
            self.mode = 7
            print2('login web is hg5033-4g')
            self.onu = HG5020(self.driver, self.bp)
        elif '/login' in current_url:
            self.mode = 10
            print2('login web is hg5013')
            self.onu = HG5013(self.driver, self.bp)
            self.onu.url = self.ip
            self.onu.r3610 = True
        else:
            if len(self.bp.find_elements('//*[@class="login-details-panel"]'))>0:
                print2('login web is Globe')
                self.mode = 11
                self.onu = Globe_HG3221D(self.driver, self.bp)
        if 'psw24' in dir(self) and 'psw5' in dir(self):
            self.onu.psw24 = self.psw24
            self.onu.psw5 = self.psw5
        # elif 'login_en.asp' in current_url:
        #     try:
        #         self.bp.find_element('//input[@name="username1"]')
        #         self.mode = 2  # 323dac,2有两个
        #         print2('xxxDac/2801rgw2.2')
        #         self.onu = HG32xDAC(self.driver, self.bp)
        #     except:
        #         self.mode = 1  # 323rw
        #         print2('32xrw')
        #         self.onu = HG323RW(self.driver, self.bp)
        # elif 'login.htm' == current_url[-9:]:
        #     self.mode = 5  # 2801rd
        #     print2('v2801rd')
        #     self.onu = V2801RD(self.driver, self.bp)
        # else:  # 只有网址没有子目录，判断为2801s类型
        #     self.mode = 6
        #     print2('v2801s')
        #     self.onu = V2801S(self.driver, self.bp)

    def _check_page(self):
        '''找到账号输入框，返回True，否则返回False'''
        current_url = self.bp.get_current_url()
        for i in range(5):
            print2('current_url',current_url)
            if current_url=='https://'+self.ip+'/index.html':
                time.sleep(1)
                current_url = self.bp.get_current_url()
            else:
                break

        if 'login' in current_url:
            print2('find login username page')
            return True
        try:
            key1_list = ['@name', '@id', '@placeholder']
            username_list = ['name', 'user', 'canvas','password']
            self.bp.find_ele_in_list1(key1_list, username_list, '//input').text
        except:
            print2('can not find login username page')
            if self.mode == 7:
                self.onu.check_feidie_type()
            return False
        else:
            print2('find login username page')
            return True

    def check_onu_type(self):
        try:
            self.bp.click('//div[@id="normaldisplay"]//b')  # 点击2801rgw右上角的back login
        except:
            pass
        is_login_page = self._check_page()  # 查看是否有用户名输入框，False是没有，True是有
        if not is_login_page:  # 如果找不到账号输入框
            if len(self.bp.find_elements('login_password', id)) > 0:  # hg5020只有密码和验证码
                print2('find password input page')
                is_login_page = True
        if self.mode == 0:
            if is_login_page:  # 判断登录页面
                self._check_log_page()
            else:  # 判断登录后页面，并给self.onu赋值
                self._check_logged_page()
        if self.mode == 0:  # 已登录页面无法根据登录页判断型号，需要根据登录后页面判断型号
            raise Exception('识别onu型号失败')
        return is_login_page  # False已登录，True未登录

    @base_page.screen_img
    def login_web(self, usr='admin', psw='admin123',check_mode=False):
        if 'usr' not in dir(self):
            self.usr = usr
            self.psw = psw
        ping_succ = False
        try:
            self.driver.refresh()
        except:
            s = time.time()
            print2('刷新onu页面失败，开始尝试最多120秒ping')
            while time.time() - s < 120:
                ping_rs = os.popen(f'ping {self.ip} -S {self.client_pc_ip}').read()
                ttl_len = len(ping_rs.split('TTL'))
                print2(ttl_len, ping_rs)
                if ttl_len == 5:
                    ping_succ = True
                    time.sleep(10)
                    break
            if not ping_succ:
                raise Exception(f'120秒内仍无法ping通onu {self.ip}），终止测试')
        if check_mode:  #如果已经获取了型号，不用每次登录都判断一次，不用mode变量来判断是因为可能不关闭客户端，使用多种onu
            self.mode = 0
            self.onu = None
            self.login_web_statu = self.check_onu_type()
            if self.login_web_statu:
                status = self.onu.login(usr, psw)
                time.sleep(2)
                cur_url = self.bp.get_current_url()
                if 'dashboard/dashboard' in cur_url:
                    self.bp.execute_script(
                        '''document.evaluate('//*[text()="Config Panel"]',document).iterateNext().click();''')
                    time.sleep(1)
                if status == 2:
                    return 2  # 登录失败
                return status
        else:
            print2('跳过页面类型识别，当前onu mode为',self.mode)
            # if self.mode == 7:
                # self.onu = HG5020(self.driver, self.bp)

            # elif self.mode == 8:
                # self.onu = HG3110AX(self.driver, self.bp)
            if self.mode == 10:
                # self.onu = HG5013(self.driver, self.bp)
                cur_url = self.bp.get_current_url()
                if 'dashboard/dashboard' in cur_url:
                    self.bp.execute_script(
                        '''document.evaluate('//*[text()="Config Panel"]',document).iterateNext().click();''')
                    time.sleep(1)
                self.onu.url = self.ip
            is_login_page = self._check_page()
            if is_login_page:
                status = self.onu.login(usr, psw)
                if self.mode == 10:
                    cur_url = self.bp.get_current_url()
                    if 'dashboard/dashboard' in cur_url:
                        self.bp.execute_script(
                            '''document.evaluate('//*[text()="Config Panel"]',document).iterateNext().click();''')
                time.sleep(2)
                if status == 2:
                    return 2  # 登录失败
                return status

    def close_all_driver(self):
        '''关闭改驱动打开的浏览器'''
        os.system('taskkill /f /t /im chromedriver.exe')

    def driver_quit(self):
        if self.check_driver():
            try:
                self.onu.logout_web()
                print2('logout web')
                self.driver.quit()
                print2('driver quit')
            except:
                try:
                    self.driver.quit()
                    print2('driver quit2')
                except:
                    pass

    @base_page.screen_img
    def get_onu_type(self):
        '''返回onu的类型'''
        if self.mode == 0:
            self.check_onu_type()
        onu_type_dic = {1: 'HG323RW', 2: 'HG323DAC', 3: 'HG3221D', 4: 'V2802RGWT', 5: 'V2801RD', 6: 'V2801S',
                        7: 'HG5020',9: 'HG3232AXT',10: 'HG5013',11: 'Globe'}
        return onu_type_dic[self.mode]

    # '''一级目录'''
    #
    # def to_LAN(self):
    #     self.onu.to_LAN()
    #
    # def to_Advance(self):
    #     self.onu.to_Advance()
    #
    # '''二级目录'''
    #
    # def to_wifi_advance_24(self):
    #     self.onu.to_wifi_advance_24()
    #
    # def to_wifi_advance_5(self):
    #     self.onu.to_wifi_advance_5()

    '''wifi部分'''

    def try2(func):  # func接收body
        @wraps(func)
        def wrapper(self, *args, **kwargs):  # self,接收body里的self,也就是类实例
            try:
                return func(self, *args, **kwargs)
            except Exception as e:
                print2(f'{e}')
                ping_succ = False
                print2(f'执行web操作失败1次，开始ping onu，ping通后等待5秒执行登录后再次执行web操作{e}')
                s = time.time()
                print2('刷新onu页面失败，开始尝试最多30秒ping')
                while time.time() - s < 30:
                    ping_rs = os.popen(f'ping {self.ip} -S {self.client_pc_ip}').read()
                    ttl_len = len(ping_rs.split('TTL'))
                    print2(ttl_len, ping_rs)
                    if ttl_len == 5:
                        ping_succ = True
                        time.sleep(5)
                        break
                if not ping_succ:
                    print2(f'try2 30秒内无法ping通onu（{self.ip}）')
                try:
                    self.login_web(self.usr, self.psw)
                    return func(self, *args, **kwargs)
                except Exception as e:
                    print2(f'{e}')
                    ping_succ = False
                    print2(f'执行web操作失败2次，开始ping onu，ping通后等待5秒执行登录后再次执行web操作{e}')
                    s = time.time()
                    print2('刷新onu页面失败，开始尝试最多30秒ping')
                    while time.time() - s < 30:
                        ping_rs = os.popen(f'ping {self.ip} -S {self.client_pc_ip}').read()
                        ttl_len = len(ping_rs.split('TTL'))
                        print2(ttl_len, ping_rs)
                        if ttl_len == 5:
                            ping_succ = True
                            time.sleep(5)
                            break
                    if not ping_succ:
                        print2(f'try2 30秒内无法ping通onu（{self.ip}）')
                    self.login_web(self.usr, self.psw)
                    return func(self, *args, **kwargs)
        return wrapper

    @base_page.screen_img
    @try2
    def get_ssid(self):
        return self.onu.get_ssid()

    @base_page.screen_img
    @try2
    def set_encrypt(self, encrypt, text='24'):
        self.onu.set_encrypt(encrypt, text)

    @base_page.screen_img
    @try2
    def get_encrypt(self, text='24', in_dir=True):
        '''返回当前加密方式以及全部加密方式'''
        return self.onu.get_encrypt(text, in_dir)

    @base_page.screen_img
    @try2
    def set_channelNumber(self, channelNumber, text='24', in_dir=True, submit=True):
        self.onu.set_channelNumber(channelNumber, text, in_dir, submit)

    @base_page.screen_img
    @try2
    def set_ctlband(self, ctlband, text='24', in_dir=True, submit=True):
        self.onu.set_ctlband(ctlband, text, in_dir, submit)

    @base_page.screen_img
    @try2
    def set_channelWidth(self, channelWidth, text='24', submit=True):
        self.onu.set_channelWidth(channelWidth, text, submit)

    @base_page.screen_img
    @try2
    def get_channelWidth(self, text='24'):
        return self.onu.get_channelWidth(text)

    @base_page.screen_img
    @try2
    def get_ctlband(self, text='24', in_dir=True):
        return self.onu.get_ctlband(text, in_dir)

    @base_page.screen_img
    @try2
    def get_channelNumber(self, text='24', in_dir=True):
        return self.onu.get_channelNumber(text, in_dir)

    @base_page.screen_img
    @try2
    def get_wifi_pro(self, text='24', in_dir=True):
        return self.onu.get_wifi_pro(text, in_dir)

    def _check_driver(self):
        if 'driver_True' in dir(self):
            del self.driver_True
        try:
            self.driver.execute_script('javascript:void(0);')
            self.driver_True = 1
        except:
            pass

    def check_driver(self):
        '''检查浏览器是否存在，存在返回True'''
        import threading
        a = threading.Thread(target=self._check_driver,)
        a.start()
        time.sleep(0.1)
        if 'driver_True' in dir(self):
            return True
        else:
            stop_thread(a)
            return False

    def test(self):
        tmp = f'//*[@name="2_4Adv"]//*[text()="Channel Width"]'
        # self.bp.js_slide(f'{tmp}/../div/div[1]/*')
        self.bp.js_slide(f'//*[@name="2_4Adv"]')
        self.bp.click(f'{tmp}/../div/div[1]/*')


# if __name__ == '__main__':
#     # os.system('chcp 65001')
#     # os.system('taskkill /f /t /im chromedriver.exe')
# #     # print2('sys.path45645', sys.path)
#     ts = webRun_onu()
#     ts.client_pc_ip='192.168.1.26'
#     ts.usr='admin'
#     ts.psw='admin123'
#
#     # ts.new_init(hide_web=False,mydriver=sys.path[0] + r'\..\Tools\chromedriver.exe')
#     ts.open_web('192.168.1.1',hide_web=False,mydriver=sys.path[0] + r'\..\Tools\chromedriver.exe')
#     ts.login_web(check_mode=True)
#     # ts.onu = HG5013(ts.driver,ts.bp)
#     # ts.onu.url = '192.168.131.1'
#     # ts.onu.login()
#     ts.bp.screenshot_img('98')
#     ts.bp.add_cookie()
# #     print2(ts.get_encrypt())
# # # # #     # ts.driver.refresh()
# #     ts.mode = 10
# # # # # #     ts.onu = Globe_HG3221D(ts.driver,ts.bp)
# # # # # # #     ts.bp.screenshot_img('dkkk')
# # # #     ts.check_onu_type()
# #     rs = ts.login_web(usr="admin",psw='admin123',check_mode=True)
# # #     print2(ts.get_ssid())
#     ts.onu.psw24 = '12345678'
#     ts.onu.psw5 = '123456799'
# # #     rs = ts.get_encrypt()
# # #     print2(rs)
# #     # for v in rs[1]:
# #     #     print2('encrypt',v)
# #     #     ts.set_encrypt(v, '24')
# #     #     rs = ts.get_encrypt()
# #     #     if rs[0]!=v:
# #     #         raise Exception(f'{rs[0]}!={v}')
# #     #     break
# #     #
# #     # rs = ts.get_channelWidth()
# #     # print2(rs)
# #     # for v in rs[1]:
# #     #     print2('set_channelWidth', v)
# #     #     ts.set_channelWidth(v, '24')
# #     #     rs = ts.get_channelWidth()
# #     #     if rs[0] != v:
# #     #         raise Exception(f'{rs[0]}!={v}')
# #     #     break
# #     #
# #     # rs = ts.get_channelNumber()
# #     # print2(rs)
# #     # for v in rs[1]:
# #     #     print2('set_channelWidth', v)
# #     #     ts.set_channelNumber(v, '24')
# #     #     rs = ts.get_channelNumber()
# #     #     if rs[0] != v:
# #     #         raise Exception(f'{rs[0]}!={v}')
# #     #     break
#     rs = ts.get_encrypt('5')
#     print2(rs)
#     for v in rs[1]:
#         if v=='None':
#             continue
#         print2('encrypt',v)
#         ts.set_encrypt(v, '5')
#         rs = ts.get_encrypt('5')
#         if rs[0]!=v:
#             raise Exception(f'{rs[0]}!={v}')

    # rs = ts.get_channelWidth()
    # print2(rs)
    # for v in rs[1]:
    #     print2('set_channelWidth', v)
    #     ts.set_channelWidth(v, '5')
    #     rs = ts.get_channelWidth('5')
    #     if rs[0] != v:
    #         raise Exception(f'{rs[0]}!={v}')
    #     break
    #
    # rs = ts.get_channelNumber()
    # print2(rs)
    # for v in rs[1]:
    #     print2('set_channelWidth', v)
    #     ts.set_channelNumber(v, '5')
    #     rs = ts.get_channelNumber('5')
    #     if rs[0] != v:
    #         raise Exception(f'{rs[0]}!={v}')
    #     break

    # ts.set_encrypt('WPA2-PSK', '5')
    # rs=ts.get_encrypt('5')
    # print2(rs)
    # ts.set_channelWidth('20/40 MHz', '5', submit=True)
    # rs=ts.get_channelWidth('5')
    # print2(rs)
    # # ts.set_channelNumber('157', '5', submit=True)
    # rs=ts.get_channelNumber('5')
    # print2(rs)

#     ts.get_wifi_pro()
#     # ctlband_l = ts.get_ctlband(in_dir=False)



