# coding=utf-8
import copy
import os
import re
import time
from base_method import *
from report_excel import print2

'''hg32210,325ax'''
wlan_d = {
    'ssid': '//*[@id="B_ssid"]',
    # 选项已打开的时候
    # div下拉框已显示选项，此时不能再点击该项
    'encrypt_s': '//*[@id="B_security_method_Link"]',  # now,同时作 点击项
    'encrypt_a': '//*[@aria-labelledby="B_security_method_Link"]',  # 加密方式all_option
    'channelWidth_s': '//*[@id="B_chanwid_Link"]',
    'channelWidth_a': '//*[@aria-labelledby="B_chanwid_Link"]',
    'channelNumber_s': '//*[@id="B_chan_Link"]',
    'channelNumber_a': '//*[@aria-labelledby="B_chan_Link"]',
    'name': '/../../..//span',  # 在加密方式、频宽、信道后面加，可get 名字
    'channel': '//*[@id="B_band_Link"]'
}


# HG3221D/323dac_v2/2801rgwt_V3.1，该风格打开页面时间较长，需要等待时间
class HG3110AX:
    def __init__(self, driver, bp):
        self.bp = bp
        self.onu_web = base_method(driver)

    def login(self, usr='admin', psw='admin123'):
        psw_loc = '//input[@name="psd" or @name="password"]'
        try:
            self.bp.clear_and_input('//input[@id="login_username"]', value=usr)
            self.bp.clear_and_input(psw_loc, value=psw)
            try:
                code = self.bp.execute_script("return show_num;")
                print2('code:', code)
                self.bp.clear_and_input('//*[@id="text"]', value=code)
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
            cont = self.bp.get_text('//*[@class="MyAlert animated shadow-sm fadeInUp"]')
        except Exception as e:
            pass
        if 'error' in cont.lower() or 'wrong' in cont.lower():
            # 密码错误，账号错误，验证码错误
            print2(cont, 'username:', usr, 'password: ', psw)
            return 2, cont  # 登录失败
        print2('login success')
        time.sleep(0.5)
        return 1, cont  # 登录成功

    '''进入一级目录'''

    def _to_level1_directory(key):
        def wrapper(func):
            def run(self, t=0.5):
                loc = '//*[@key="%s"]' % key
                ele = self.bp.find_element(loc)
                print2("进入%s目录" % ele.get_attribute('innerHTML'))
                try:
                    a = self.bp.find_element('//*[@key="%s"]/../../a[not(@aria-expanded="true")]' % key)
                    a.click()
                    time.sleep(t)
                except:
                    pass
                # time.sleep(0.5)
                try:
                    a = self.bp.find_element('//*[@key="%s"]/../../a[not(@aria-expanded="true")]' % key)
                    print2('in dir fail, try again')
                    a.click()
                    time.sleep(t)
                    time.sleep(1)
                except:
                    pass
            return run
        return wrapper

    @_to_level1_directory('LANG_NETWORK')
    def _to_Network(self, t=0.5):
        pass

    # @_to_level1_directory('LANG_APPLICATION')
    # def _to_Application(self, t=0.5):
    #     pass
    #
    # @_to_level1_directory('LANG_STATUS')
    # def to_status(self, t=0.5):
    #     '''进入一级目录status'''
    #     pass
    #
    # @_to_level1_directory('LANG_MANAGEMENT')
    # def _to_management(self, t=0.5):
    #     '''进入管理页面,一级目录'''
    #     pass
    #
    # @_to_level1_directory('LANG_SECURITY')
    # def _to_security(self, t=0.5):
    #     '''进入管理页面,一级目录'''
    #     pass

    '''点击二级目录，进入onu内容页'''
    def _to_cont_directory(func0, text):
        def wrapper(func1):
            def run(self):
                func0(self)
                loc = '//*[@id="%s"]'%text
                ele = self.bp.find_element(loc)
                print2("进入%s目录" % ele.get_attribute('innerHTML'))
                try:
                    ele.click()
                    time.sleep(0.8)
                except:
                    print2('click directory fail, try again')
                    # self.bp.refresh()
                    func0(self)
                    ele = self.bp.find_element(loc)
                    ele.click()  # 在连续下发wan等操作下，onu web打开一级目录的速度有延迟，导致点击按钮失败，增加
                    # func1(self)
                    time.sleep(1)

            return run

        return wrapper

    @_to_cont_directory(_to_Network,'net_2g')
    def to_wifi_advance_24(self):
        pass

    @_to_cont_directory(_to_Network,'net_5g')
    def to_wifi_advance_5(self):
        pass

    def to_wifi_adv(self,text):
        if text=='24':
            try:
                self.to_wifi_advance_24()
            except:
                print2('3221D 2.4G')
                print2(
                    '进入 %s 目录' % self.bp.get_attribute('//*[@href="Network_2.4G.html" or text()="2.4G"]', name='text'))
                ele = self.bp.find_element('//*[@href="Network_2.4G.html" or text()="2.4G"]')
                self.bp.click_action_ele(ele)
                time.sleep(0.5)
        else:
            try:
                self.to_wifi_advance_5()
            except:
                print2('3221D 5G')
                print2('进入 %s 目录' % self.bp.get_attribute('//*[@href="Network_5G.html" or text()="5G"]', name='text'))
                ele = self.bp.find_element('//*[@href="Network_5G.html" or text()="5G"]')
                self.bp.click_action_ele(ele)
                time.sleep(0.5)

    def logout_web(self):
        self.bp.click('//*[@key="LANG_LOGOUT"]')

    '''功能部分'''
    def check_success(self):
        '''等待特效过去'''
        tag = False
        for i in range(15):
            try:
                self.bp.find_element('//*[@id="waiting_animation" and contains(@style,"display")]', display=False)
            except:
                tag = True  #出现了加载中的动画
                print2('提交，加载中...')
                time.sleep(2)
            else:
                try:
                    print2(self.bp.get_cont('//*[@class="MyAlert animated shadow-sm fadeInUp"]'))
                except:
                    pass
                return tag
        return tag


    '''wifi部分'''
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

    def get_encrypt(self, text='24',in_dir=True):
        '''返回当前加密方式以及全部加密方式'''
        if in_dir:
            self.to_wifi_adv(text)
        print2('get %sg %s' % (text, self.bp.get_attribute(wlan_d['encrypt_s'] + wlan_d['name'], name='innerHTML')))
        encrypt_now = self.bp.get_cont(wlan_d['encrypt_s'])
        channel_l = self.bp.get_attributes(wlan_d['encrypt_a']+'/a', name='innerHTML')
        print2('now:', encrypt_now, 'all_option:', channel_l)
        return encrypt_now, channel_l

    def set_encrypt(self, encrypt, text='24'):
        self.to_wifi_adv(text)
        if text=='24':
            print2('set 2.4g wifi加密方式 %s' % encrypt)
        else:
            print2('set 5g wifi加密方式 %s' % encrypt)
        self.bp.click(wlan_d['encrypt_s'])
        self.bp.click(wlan_d['encrypt_a'] + '/*[text()="%s"]' % encrypt)
        if 'wpa' in encrypt.lower() and 'wpa2' in encrypt[3:].lower():
            # 发现onu在wpa2+wpa3的时候，选择wpa+wpa2，默认的加密方式会变成未选中，导致提交失败
            try:
                ele = self.bp.find_element('//*[@value="ciphersuite_t" and @class="justhover"]')
                self.bp.click_ele(ele)  #wpa的tkip选项,wpa2的加密方式选项不选也能提交
                print2('设置wpa密码选项为TKIP')
            except:
                pass
        self.bp.click('//*[@id="2G_SECURITY_CONFIG_SUBMIT" or @id="5G_SECURITY_CONFIG_SUBMIT"]')
        if not self.check_success():
            self.bp.click('//*[@id="2G_SECURITY_CONFIG_SUBMIT" or @id="5G_SECURITY_CONFIG_SUBMIT"]')
            self.check_success()

    # 进入Advance，to_wifi_advance_24（4）目录后进行操作
    def get_channelWidth(self, text='24'):
        '''text:24或5,返回当前频宽以及全部频宽，2.4g和5g定位相同，目录不同'''
        self.to_wifi_adv(text)
        print2('get %s' % self.bp.get_attribute(wlan_d['channelWidth_s'] + wlan_d['name'], name='innerHTML'))
        channelWidth_now = self.bp.get_cont(wlan_d['channelWidth_s'])
        channelWidth_l = self.bp.get_attributes(wlan_d['channelWidth_a']+'/a[not(@style="display: none;")]', name='innerHTML')
        print2('now:', channelWidth_now, ', all_option:', channelWidth_l)
        return channelWidth_now, channelWidth_l

    def set_channelWidth(self, channelWidth, text='24',submit=True):
        self.to_wifi_adv(text)
        if submit:
            print2('set channelWidth %s' % channelWidth)
        else:
            print2('set channelWidth %s,no submit' % channelWidth)
        self.bp.click(wlan_d['channelWidth_s'])
        self.bp.click(wlan_d['channelWidth_a'] + '/*[text()="%s"]' % channelWidth)
        if submit:
            self.bp.click('//*[@id="5G_BASIC_SUBMIT" or @id="2G_BASIC_SUBMIT"]')
            if not self.check_success():
                self.bp.click('//*[@id="5G_BASIC_SUBMIT" or @id="2G_BASIC_SUBMIT"]')
                self.check_success()

    def get_channelNumber(self, text='24',in_dir=True):
        '''返回当前信道以及全部信道选项，2.4g和5g定位相同，目录不同'''
        if in_dir:
            self.to_wifi_adv(text)
        print2('get %s' % self.bp.get_attribute(wlan_d['channelNumber_s'] + wlan_d['name'], name='innerHTML'))
        channelNumber_now = self.bp.get_cont(wlan_d['channelNumber_s'])
        channelNumber_l = self.bp.get_attributes(wlan_d['channelNumber_a']+'/a[not(@style="display: none;")]', name='innerHTML')
        print2('now:', channelNumber_now,', all_option:', channelNumber_l)
        return channelNumber_now, channelNumber_l

    def set_channelNumber(self, channelNumber, text='24',in_dir=True, submit=True):
        if in_dir:
            self.to_wifi_adv(text)
        print2('set channelNumber %s' % channelNumber)
        self.bp.click(wlan_d['channelNumber_s'])
        self.bp.click(wlan_d['channelNumber_a'] + '/*[text()="%s"]' % channelNumber)
        time.sleep(0.5)
        self.bp.click('//*[@id="5G_BASIC_SUBMIT" or @id="2G_BASIC_SUBMIT"]')
        if not self.check_success():
            self.bp.click('//*[@id="5G_BASIC_SUBMIT" or @id="2G_BASIC_SUBMIT"]')
            self.check_success()

    def get_wifi_pro(self,text='24',in_dir=True):
        if in_dir:
            self.to_wifi_adv(text)
        print2('get %s' % self.bp.get_attribute(wlan_d['channel'] + wlan_d['name'], name='innerHTML'))
        channel_now = self.bp.get_cont(wlan_d['channel'])
        print2('now:', channel_now)
        return channel_now