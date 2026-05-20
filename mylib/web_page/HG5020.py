# coding=utf-8
import copy
import os
import re
import time
from base_method import *
from tcp_remote.report_excel import *

'''hg5020/hg5033'''
wlan_d = {
    '2.4g_ssid': '//*[@name="ssid1" or @name="ssid_0" or @name="ssid"]',
    '5g_ssid': '//*[@name="ssid0" or @name="ssid_1" or @name="ssid"]',
    # 选项已打开的时候
    # div下拉框已显示选项，此时不能再点击该项
    'encrypt_s24': '//*[(@id="method1_Link" or @id="B_security_method_0_Link") or @id="B_security_method_Link"]',  # now,同时作 点击项
    'encrypt_a24': '//*[@aria-labelledby="method1_Link" or @aria-labelledby="B_security_method_0_Link" or @aria-labelledby="B_security_method_Link"]',  # 加密方式all_option
    'encrypt_s5': '//*[(@id="method0_Link" or @id="B_security_method_1_Link") or @id="B_security_method_Link"]',  # now,同时作 点击项
    'encrypt_a5': '//*[@aria-labelledby="method0_Link" or @aria-labelledby="B_security_method_1_Link" or @aria-labelledby="B_security_method_Link"]',  # 加密方式all_option
    'channelWidth_s': '//*[@id="B_chanwid_Link"]',
    'channelWidth_a': '//*[@aria-labelledby="B_chanwid_Link"]',
    'channelNumber_s': '//*[@id="B_chan_Link"]',
    'channelNumber_a': '//*[@aria-labelledby="B_chan_Link"]',
    'name': '/../../../th/div',  # 在加密方式、频宽、信道后面加，可get 名字
    'channel': '//*[@id="B_band_Link"]',
    '5063_C_ssid_X': '//*[@class="layui-layer-setwin"]/.' #关闭ssid窗口的按钮
}


# HG3221D/323dac_v2/2801rgwt_V3.1，该风格打开页面时间较长，需要等待时间
class HG5020:
    def __init__(self, driver, bp):
        self.bp = bp
        self.onu_web = base_method(driver)
        self.HG5063_C = 0  # 0-5033 1-飞碟形路由器1版 2-飞碟形路由器2版

    def _login(self, usr='admin', psw='admin123'):
        psw_loc = '//input[@name="psd" or @name="password"] | //input[contains(@name,"pass")] | //input[contains(@name,"psd")]'
        try:
            self.bp.clear_and_input(psw_loc, value=psw)
            try:
                code = self.bp.execute_script("return show_num;")
                print2('code:', code)
                self.bp.clear_and_input('//*[@id="captcha"]/input', value=code)
            except:
                print2('no code')
            self.bp.click('//button[@id="Login_Button"]')
            time.sleep(0.1)
        except Exception as e:
            if psw_loc in str(e):
                print2('already login')
            else:
                print2('login mess', e)
            return 3, ''  #已登录
        cont = ''
        try:
            cont = self.bp.get_text('//*[@class="swal-modal"]')
        except Exception as e:
            pass
        if 'error' in cont.lower() or 'wrong' in cont.lower():
            # 密码错误，账号错误，验证码错误
            print2(cont, 'username:', usr, 'password: ', psw)
            return 2, cont  # 登录失败
        print2('login success')
        time.sleep(0.5)
        return 1, cont  # 登录成功

    def login(self, usr='admin', psw='admin123'):
        rs = self._login(usr,psw)
        try:
            self.check_feidie_type()
        except:
            print2('检查5063-C失败')
        return rs

    '''进入一级目录'''

    def _to_directory(key,func0=''):
        def wrapper(func):
            def run(self):
                if func0:
                    func0(self)
                loc = '//*[@key="%s"]' % key
                ele = self.bp.find_element(loc)
                print2("进入%s目录" % ele.get_attribute('innerHTML'))  # 点击之后再get 会报错
                ele.click()
                time.sleep(0.5)
                func(self)
            return run
        return wrapper

    @_to_directory('LANG_TTitle_LAN')
    def to_LAN(self):
        pass

    @_to_directory('LANG_TTitle_ADVANCE')
    def to_Advance(self):
        pass

    '''点击二级目录，进入onu内容页'''

    @_to_directory('2.4g Wlan Setting',to_Advance)
    def to_wifi_advance_24(self):
        pass

    @_to_directory('5g Wlan Setting',to_Advance)
    def to_wifi_advance_5(self):
        pass

    def logout_web(self):
        self.bp.click('//*[@id="Logout_button"]')

    '''功能部分'''

    def check_success(self,timeout=3):
        if self.HG5063_C!=0:
            self.feidie_check_success(timeout=15)
        else:
            self.check_success0(timeout)

    def check_success0(self,timeout):
        s = time.time()
        while time.time()-s < timeout:
            try:
                cont = self.bp.get_attribute('//*[@class="MyAlert animated shadow-sm fadeInUp"]', name='innerHTML')
                if cont:
                    if 'succ' in cont.lower():
                        print2(cont.replace('\U000f012c ',''))  #\U000f012c 是对钩的图案
                        return True
            except:
                pass
        print2('未发现提交成功提示',time.time()-s)
        return False

    def feidie_check_success(self,timeout):
        kk=False
        s = time.time()
        while time.time() - s < timeout:
            try:
                try:
                    cont = self.bp.get_text('//*[contains(@class, "MyAlert animated")]')
                    print2('11', cont)
                except Exception as e:
                    time.sleep(0.5)
                    cont = self.bp.get_text('//*[contains(@class, "MyAlert animated")]')
                    print2('12',cont.replace('\U000f012c ',''))  #\U000f012c 是对钩的图案
                    kk = True
                self.bp.find_element('//*[@id="waiting_animation" and contains(@style,"display")]',
                                     display=False)
            except Exception as e:
                self.bp.wait(2)
            else:
                try:
                    cont = self.bp.get_text('//*[contains(@class, "MyAlert animated")]')
                    if not kk:
                        print2('13',cont.replace('\U000f012c ',''))  #\U000f012c 是对钩的图案
                except:
                    pass
                return True

    '''wifi部分'''
    # 进入LAN目录后进行操作
    def get_ssid(self):
        self.to_LAN()
        print2('get onu ssid')
        eles = self.bp.find_elements('//*[@name="Static_Wlan_Select"]')
        try:
            eles[0].click()
            print2('HG5063-C 2.4G')
            if not self.HG5063_C:
                self.HG5063_C = 1  #飞碟形路由器1版
            time.sleep(1)
        except:
            pass
        ssid24 = self.bp.get_cont(wlan_d['2.4g_ssid'])
        print2(f"2.4G wifi ssid is {ssid24}")
        try:
            if self.HG5063_C!=0:
                self.bp.click(wlan_d['5063_C_ssid_X'])
                time.sleep(0.5)
                eles[1].click()
                print2('HG5063-C 5G')
                time.sleep(1)
            ssid5 = self.bp.get_cont(wlan_d['5g_ssid'])
            print2(f"5G wifi ssid is {ssid5}")
            if self.HG5063_C!=0:
                self.bp.click(wlan_d['5063_C_ssid_X'])
        except Exception as e:
            print2('没有5G wifi 目录', e)
            ssid5 = ''

        return ssid24, ssid5

    def check_feidie_type(self):
        self.to_LAN()
        print2('check router type')
        eles = self.bp.find_elements('//*[@name="Static_Wlan_Select"]')
        try:
            eles[0].click()
            print2('HG5063-C 1')
            self.HG5063_C = 1  # 飞碟形路由器1版
            self.close_feidie_ssid()
            time.sleep(1)
        except:
            print2('not HG5063-C')
            self.HG5063_C = 0

    def open_feidie_ssid(self,text='24'):
        self.to_LAN()
        print2('self.HG5063_C',self.HG5063_C)
        if self.HG5063_C!=0:
            eles = self.bp.find_elements('//*[@name="Static_Wlan_Select"]')
            if text == '24':
                eles[0].click()
            else:
                eles[1].click()
            time.sleep(1)

    def close_feidie_ssid(self):
        if self.HG5063_C!=0:
            try:
                self.bp.click(wlan_d['5063_C_ssid_X'])
            except:
                print2('关闭ssid窗口失败，可能正在在加载中')

    def to_wifi_adv_setting(self,text):
        if self.HG5063_C!=0:
            self.to_LAN()
            self.bp.click('//*[@key="Wlan Radio Setting"]')
            time.sleep(1)
            if text!='24':
                print2('进入5G wifi adv')
                self.bp.click('//*[@id="B_radio1"]')
                time.sleep(0.5)
        else:
            self.to_wifi_adv(text)

    def get_encrypt(self, text='24',in_dir=True):
        '''返回当前加密方式以及全部加密方式'''
        if in_dir:
            self.to_LAN()
        if text=='24':
            self.open_feidie_ssid(text)
            print2('get 2.4g %s' % self.bp.get_attribute(wlan_d['encrypt_s24'] + wlan_d['name'], name='innerHTML'))
            encrypt_now = self.bp.get_cont(wlan_d['encrypt_s24'])
            channel_l = self.bp.get_attributes(wlan_d['encrypt_a24'] + '/a', name='innerHTML')
            print2('now:', encrypt_now, 'all_option:', channel_l)
            self.close_feidie_ssid()
            return encrypt_now, channel_l
        else:
            self.open_feidie_ssid(text)
            print2('get 5g %s' % self.bp.get_attribute(wlan_d['encrypt_s5'] + wlan_d['name'], name='innerHTML'))
            encrypt_now = self.bp.get_cont(wlan_d['encrypt_s5'])
            channel_l = self.bp.get_attributes(wlan_d['encrypt_a5'] + '/a', name='innerHTML')
            print2('now:', encrypt_now, 'all_option:', channel_l)
            self.close_feidie_ssid()
            return encrypt_now, channel_l

    def set_encrypt(self, encrypt, text='24'):
        if text == '24':
            print2('set 2.4g wifi加密方式 %s' % encrypt)
            self.open_feidie_ssid(text)
            self.bp.click(wlan_d['encrypt_s24'])
            self.bp.click(wlan_d['encrypt_a24'] + '/*[text()="%s"]' % encrypt)
            self.bp.click('//*[@id="BASIC_SUBMIT" or @id="updateWlan"]')
            self.close_feidie_ssid()
        else:
            print2('set 5g wifi加密方式 %s' % encrypt)
            self.open_feidie_ssid(text)
            self.bp.click(wlan_d['encrypt_s5'])
            self.bp.click(wlan_d['encrypt_a5'] + '/*[text()="%s"]' % encrypt)
            self.bp.click('//*[@id="BASIC_SUBMIT" or @id="updateWlan"]')
            self.close_feidie_ssid()
        return self.check_success()

    def to_wifi_adv(self,text):
        if text=='24':
            self.to_wifi_advance_24()
        else:
            self.to_wifi_advance_5()

    # 进入Advance，to_wifi_advance_24（4）目录后进行操作
    def get_channelWidth(self, text='24'):
        '''text:24或5,返回当前频宽以及全部频宽，2.4g和5g定位相同，目录不同'''
        self.to_wifi_adv_setting(text)
        print2('get %s' % self.bp.get_attribute(wlan_d['channelWidth_s'] + wlan_d['name'], name='innerHTML'))
        channelWidth_now = self.bp.get_cont(wlan_d['channelWidth_s'])
        channelWidth_l = self.bp.get_attributes(wlan_d['channelWidth_a']+'/a', name='innerHTML')
        print2('now:', channelWidth_now, ', all_option:', channelWidth_l)
        return channelWidth_now, channelWidth_l

    def set_channelWidth(self, channelWidth, text='24',submit=True):
        self.to_wifi_adv_setting(text)
        if submit:
            print2('set channelWidth %s' % channelWidth)
        else:
            print2('set channelWidth %s,no submit' % channelWidth)
        self.bp.click(wlan_d['channelWidth_s'])
        self.bp.click(wlan_d['channelWidth_a'] + '/*[text()="%s"]' % channelWidth)
        if submit:
            self.bp.click('//*[@id="2G_BASIC_SUBMIT" or @id="5G_BASIC_SUBMIT_Table" or @id="RADIO_CFG_SUBMIT"]/*')
            return self.check_success()

    def get_channelNumber(self, text='24',in_dir=True):
        '''返回当前信道以及全部信道选项，2.4g和5g定位相同，目录不同'''
        if in_dir:
            self.to_wifi_adv_setting(text)
        print2('get %s' % self.bp.get_attribute(wlan_d['channelNumber_s'] + wlan_d['name'], name='innerHTML'))
        channelNumber_now = self.bp.get_cont(wlan_d['channelNumber_s'])
        channelNumber_l = self.bp.get_attributes(wlan_d['channelNumber_a']+'/a[not(@style="display: none;")]', name='innerHTML')
        print2('now:', channelNumber_now,', all_option:', channelNumber_l)
        return channelNumber_now, channelNumber_l

    def set_channelNumber(self, channelNumber, text='24',in_dir=True, submit=True):
        if in_dir:
            self.to_wifi_adv_setting(text)
        print2('set channelNumber %s' % channelNumber)
        self.bp.click(wlan_d['channelNumber_s'])
        self.bp.click(wlan_d['channelNumber_a'] + '/*[text()="%s"]' % channelNumber)
        self.bp.click('//*[@id="2G_BASIC_SUBMIT" or @id="5G_BASIC_SUBMIT_Table" or @id="RADIO_CFG_SUBMIT"]/*')
        return self.check_success()

    def get_wifi_pro(self,text='24',in_dir=True):
        if in_dir:
            self.to_wifi_adv_setting(text)
        print2('get %s' % self.bp.get_attribute(wlan_d['channel'] + wlan_d['name'], name='innerHTML'))
        channel_now = self.bp.get_cont(wlan_d['channel'])
        print2('now:', channel_now)
        return channel_now