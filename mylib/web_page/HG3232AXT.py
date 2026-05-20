# coding=utf-8
import time
from base_method import *
from tcp_remote.report_excel import print2,print_txt

# 除bind port的值为列表，其它项均为字符串。如果是可以勾选的项，'1'为勾选，'0'为不勾选。字典中的值均为小写。
wlan_d = {
    'ssid': '//*[@name="ssid"]',
    # 选项已打开的时候
    # div下拉框已显示选项，此时不能再点击该项
    'encrypt_s': '//a[@id="B_security_method_Link"]',  # now,同时作 点击项
    'encrypt_a': '//a[@class="dropdown-item B_security_method"]',  # 加密方式all_option
    'channelWidth_s': '//a[@id="B_chanwid_Link"]',
    'channelWidth_a': '//a[@class="dropdown-item B_chanwid"]',
    'channelNumber_s': '//a[@id="B_chan_Link"]',
    'channelNumber_a': '//a[@class="dropdown-item B_chan" and not(@style="display: none;")]',
    'name': '/../../../th',  # 在加密方式、频宽、信道后面加，可get 名字
    'channel': '//a[@id="B_band_Link"]'
}


# HG3232AXT，该风格打开页面时间较长，需要等待时间
class HG3232AXT:
    def __init__(self, driver, bp):
        self.bp = bp
        self.onu_web = base_method(driver)

    def login(self, usr='admin', psw='admin123'):
        self.usr = usr
        self.psw = psw
        try:
            self.bp.clear_and_input('//input[contains(@name,"username")]', value=usr)
            self.bp.clear_and_input('//input[contains(@name,"password")]', value=psw)
            try:
                code = self.bp.execute_script("return show_num;")
                print2('code:', code)
                self.bp.clear_and_input('//input[@id="text"]', value=code)
            except Exception as e:
                print2("no code ，等待3秒后第二次判断%s" % str(e))
                time.sleep(3)
                try:
                    code = self.bp.execute_script("return show_num;")
                    print2('code2:', code)
                    self.bp.clear_and_input('//input[@id="text"]', value=code)
                except:
                    print2('no code')
            self.bp.click('//button[@id="Login_Button"]')
            time.sleep(0.5)
        except Exception as e:
            print2('login fail or already login,%s' % e.args[0])
            return False
        cont = ''
        try:
            cont = self.bp.get_text('//*[@class="MyAlert animated shadow fadeInDown"]')
        except:
            pass
        if 'error' in cont.lower() or 'wrong' in cont.lower():
            # 密码错误，账号错误，验证码错误
            print2(cont, usr, psw)
            return 2, cont
        print2('login success')
        time.sleep(1)
        try:
            tt = self.bp.get_cookies()
            print_txt('cookie', tt)
            if tt[-1].get('value', ''):
                with open('cookie.txt', 'w') as f:
                    f.write(tt[-1].get('value', ''))
        except:
            pass
        return True

    '''进入一级目录'''

    def _to_level1_directory(key):
        def wrapper(func):
            def run(self, t=0.5):
                try:
                    self.bp.find_element('//*[@key="%s"]/../../a[@aria-expanded="true"]' % key)
                except:
                    self.bp.click('//span[@key="%s"]' % key)
                    time.sleep(t)
                func(self)

            return run

        return wrapper

    @_to_level1_directory('LANG_NETWORK')
    def _to_Network(self, t=0.5):
        pass

    '''点击二级目录，进入onu内容页'''

    def to_wifi_24(self):
        self._to_Network()
        print2('进入 %s 目录' % self.bp.get_attribute('//*[@id="net_2g"]', name='text'))
        # self.bp.execute_script(
        #     'window.parent.frames["topFrame"].on_catolog(1);window.parent.frames["topFrame"].on_menu(10);')
        # self.bp.execute_script(
        #     'window.parent.frames["topFrame"].on_menu(10);')
        ele = self.bp.find_element('//*[@id="net_2g"]')
        self.bp.click_action_ele(ele)
        time.sleep(0.5)

    def to_wifi_5(self):
        self._to_Network()
        print2('进入 %s 目录' % self.bp.get_attribute('//*[@id="net_5g"]', name='text'))
        # self.bp.execute_script(
        #     'window.parent.frames["topFrame"].on_menu(8);')
        ele = self.bp.find_element('//*[@id="net_5g"]')
        self.bp.click_action_ele(ele)
        time.sleep(0.5)

    def to_wifi_adv(self, text):
        time.sleep(1)  # 不等待的话，偶尔会点不开network
        if text == '24':
            self.to_wifi_24()
        else:
            self.to_wifi_5()

    def logout_web(self):
        print2('logout web')
        self.bp.click('//*[@key="LANG_LOGOUT"]')
        self.bp.wait(2)

    def remove_logout(self):
        self.bp.execute_script('''$("#Logout_form").attr('id', 'byebye')''')
        time.sleep(1)

    def check_success(self, timeout=5):
        s = time.time()
        while time.time() - s < timeout:
            try:
                try:
                    cont = self.bp.get_text(
                        '//*[@class="MyAlert animated shadow fadeInDown"] | //*[@class="MyAlertText"]')
                    print2('11', cont)
                except:
                    pass
                self.bp.find_element('//*[@id="waiting_animation" and contains(@style,"display")]',
                                     display=False)
            except:
                try:
                    cont = self.bp.get_text('//*[@class="MyAlertText"]')
                    print2('110', cont)
                except:
                    pass
                self.bp.wait(2)
            else:
                try:
                    cont = self.bp.get_text(
                        '//*[@class="MyAlert animated shadow fadeInDown"] | //*[@class="MyAlertText"]')
                    print2('12', cont)
                except:
                    pass
                return True

    # 进入LAN目录后进行操作
    def get_ssid(self):
        print2('get onu ssid')
        self.to_wifi_adv('24')
        ssid24 = self.bp.get_cont(wlan_d['ssid'])
        try:
            self.to_wifi_adv('5')
            ssid5 = self.bp.get_cont(wlan_d['ssid'])
        except Exception as e:
            print2('没有5G wifi 目录', e)
            ssid5 = ''
        return ssid24, ssid5

    def get_encrypt(self, text='24', in_dir=True):
        '''返回当前加密方式以及全部加密方式'''
        if in_dir:
            self.to_wifi_adv(text)
        print2('get %sg %s' % (text, self.bp.get_text(wlan_d['encrypt_s'] + wlan_d['name'])))
        encrypt_now = self.bp.get_text(wlan_d['encrypt_s'])
        channel_l = self.bp.get_attributes(wlan_d['encrypt_a'], name='innerHTML')
        print2('now:', encrypt_now, 'all_option:', channel_l)
        return encrypt_now, channel_l

    def set_encrypt(self, encrypt, text='24'):
        self.to_wifi_adv(text)
        if text == '24':
            print2('set 2.4g wifi加密方式 %s' % encrypt)
        else:
            print2('set 5g wifi加密方式 %s' % encrypt)
        # self.bp.click(wlan_d['encrypt_s'])
        self.bp.click(wlan_d['encrypt_s'])
        self.bp.click(f'//*[text()="{encrypt}"]')
        if 'wpa' in encrypt.lower():
            try:
                eles = self.bp.find_elements(
                    '//*[@value="ciphersuite_t" and contains(@class,"btn-light")]')
                for ele in eles:
                    try:
                        self.bp.click_action_ele(ele)
                    except:
                        ele.click()
            except:
                pass
            try:
                eles = self.bp.find_elements(
                    '//*[@value="ciphersuite_a" and contains(@class,"btn-light")]')
                for ele in eles:
                    try:
                        self.bp.click_action_ele(ele)
                    except:
                        ele.click()
            except:
                pass
        if 'wpa2' in encrypt.lower():
            try:
                eles = self.bp.find_elements(
                    '//*[contains(@class,"WPA2_mode")]//*[@value="wpa2ciphersuite_a" and contains(@class,"btn-light")]')
                for ele in eles:
                    try:
                        self.bp.click_action_ele(ele)
                    except:
                        ele.click()
            except:
                pass
            try:
                eles = self.bp.find_elements(
                    '//*[contains(@class,"WPA2_mode")]//*[@value="wpa2ciphersuite_t" and contains(@class,"btn-light")]')
                for ele in eles:
                    try:
                        self.bp.click_action_ele(ele)
                    except:
                        ele.click()
            except:
                pass
        # if 'wpa3' in encrypt.lower():
        #     try:
        #         eles = self.bp.find_elements(
        #             '//*[@value="wpa3ciphersuite_a" and contains(@class,"btn-light")]')
        #         for ele in eles:
        #             try:
        #                 self.bp.click_action_ele(ele)
        #             except:
        #                 ele.click()
        #     except:
        #         pass

        self.bp.click('//*[@id="2G_SECURITY_CONFIG_SUBMIT" or @id="5G_SECURITY_CONFIG_SUBMIT"]')
        self.bp.alert_confirm(False)
        self.check_success()

    # 进入Advance，to_wifi_advance_24（4）目录后进行操作
    def get_channelWidth(self, text='24'):
        '''text:24或5,返回当前频宽以及全部频宽，2.4g和5g定位相同，目录不同'''
        self.to_wifi_adv(text)
        print2('get %s' % self.bp.get_text(wlan_d['channelWidth_s'] + wlan_d['name']))
        channelWidth_now = self.bp.get_text(wlan_d['channelWidth_s'])
        channelWidth_l = self.bp.get_attributes(wlan_d['channelWidth_a'], name='innerHTML')
        print2('now:', channelWidth_now, ', all_option:', channelWidth_l)
        return channelWidth_now, channelWidth_l

    def set_channelWidth(self, channelWidth, text='24', submit=True):
        self.to_wifi_adv(text)
        if submit:
            print2('set channelWidth %s' % channelWidth)
        else:
            print2('set channelWidth %s,no submit' % channelWidth)
        self.bp.click(wlan_d['channelWidth_s'])
        self.bp.click(f'//*[text()="{channelWidth}"]')
        if submit:
            self.bp.click('//*[@id="2G_BASIC_SUBMIT" or @id="5G_BASIC_SUBMIT"]')
            if not self.check_success():
                self.bp.click('//*[@id="2G_BASIC_SUBMIT" or @id="5G_BASIC_SUBMIT"]')
                self.check_success()

    def get_channelNumber(self, text='24', in_dir=True):
        '''返回当前信道以及全部信道选项，2.4g和5g定位相同，目录不同'''
        if in_dir:
            self.to_wifi_adv(text)
        print2('get %s' % self.bp.get_text(wlan_d['channelNumber_s'] + wlan_d['name']))
        channelNumber_now = self.bp.get_text(wlan_d['channelNumber_s'])
        channelNumber_l = self.bp.get_attributes(wlan_d['channelNumber_a'], name='innerHTML')
        print2('now:', channelNumber_now, ', all_option:', channelNumber_l)
        return channelNumber_now, channelNumber_l

    def set_channelNumber(self, channelNumber, text='24', in_dir=True, submit=True):
        if in_dir:
            self.to_wifi_adv(text)
        print2('set channelNumber %s' % channelNumber)
        self.bp.click(wlan_d['channelNumber_s'])
        self.bp.click(f'//*[text()="{channelNumber}"]')
        if submit:
            self.bp.click('//*[@id="2G_BASIC_SUBMIT" or @id="5G_BASIC_SUBMIT"]')
            if not self.check_success():
                self.bp.click('//*[@id="2G_BASIC_SUBMIT" or @id="5G_BASIC_SUBMIT"]')
                self.check_success()

    def get_ctlband(self, text='24', in_dir=True):
        '''返回当前信道以及全部信道选项，2.4g和5g定位相同，目录不同'''
        if in_dir:
            self.to_wifi_adv(text)
        print2('get %s' % self.bp.get_text('//*[@id="B_ctlband_Link"]' + wlan_d['name']))
        ctlband_now = self.bp.get_text('//*[@id="B_ctlband_Link"]')
        ctlband_l = self.bp.get_attributes('//*[@id="B_ctlband_Link"]/../div/a', name='innerHTML')
        print2('now:', ctlband_now, ', all_option:', ctlband_l)
        return ctlband_now, ctlband_l

    def set_ctlband(self,ctlband, text='24', in_dir=True, submit=True):
        if in_dir:
            self.to_wifi_adv(text)
        print2('set ctlband(上下控制边带) %s' % ctlband)
        self.bp.click('//*[@id="B_ctlband_Link"]')
        self.bp.click(f'//*[text()="{ctlband}"]')
        self.submit_adv_wifi(submit)

    def submit_adv_wifi(self,submit):
        if submit:
            print2('提交')
            self.bp.click('//*[@id="2G_BASIC_SUBMIT" or @id="5G_BASIC_SUBMIT"]')
            if not self.check_success():
                self.bp.click('//*[@id="2G_BASIC_SUBMIT" or @id="5G_BASIC_SUBMIT"]')
                self.check_success()
            return
        print2('不提交')


    def get_wifi_pro(self, text='24', in_dir=True):
        if in_dir:
            self.to_wifi_adv(text)
        print2('get %s' % self.bp.get_text(wlan_d['channel'] + wlan_d['name']))
        channel_now = self.bp.get_text(wlan_d['channel'])
        print2('now:', channel_now)
        return channel_now
