# coding=utf-8
from base_method import *
from tcp_remote.report_excel import *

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
class Globe_HG3221D:
    def __init__(self, driver, bp):
        self.bp = bp
        self.onu_web = base_method(driver)

    def login(self, usr='admin', psw='admin123'):
        self.usr = usr
        self.psw = psw
        try:
            self.bp.clear_and_input('//input[contains(@name,"username")]', value=usr)
            self.bp.clear_and_input('//input[@name="psd"] | //input[contains(@name,"pass")]', value=psw)
            try:
                code = self.bp.execute_script("return show_num;")
                print2('code:', code)
                self.bp.clear_and_input('//input[contains(@name,"username")]/../../../div/input', value=code)
            except:
                print2('未发现验证码')
            self.bp.click('//button[@id="Login_Button"]')
            time.sleep(0.2)
        except Exception as e:
            print2('login fail or already login,%s' % e.args[0])
            return 1
        cont = ''
        try:
            cont = self.bp.get_text('//*[@class="MyAlert animated shadow fadeInDown"] | //*[@class="MyAlert animated fadeInUp"]')
        except:
            pass
        if 'error' in cont.lower() or 'wrong' in cont.lower():
            # 密码错误，账号错误，验证码错误
            print2(cont, usr, psw)
            return 2, cont, usr, psw
        # time.sleep(1)
        # try:
        #     tt = self.bp.get_cookies()
        #     print2('cookie',tt)
        #     if tt[-1].get('value',''):
        #         with open('cookie.txt','w') as f:
        #             f.write(tt[-1].get('value',''))
        # except:
        #     pass
        return 0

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

    @_to_level1_directory('WI-FI Settings')
    def _to_Network(self, t=0.5):
        pass


    def to_wifi_basic(self):
        self._to_Network()
        self.bp.click('//a[@key="Basic"]')

    def to_wifi_adv(self):
        self._to_Network()
        self.bp.click('//a[@key="Advanced"]')
        time.sleep(0.5)

    def to_basic_adv(self,text="24"):
        self.to_wifi_basic()
        if text=="5":
            print2('进入 %sg basic_adv 目录' % text)
            if len(self.bp.find_elements('//*[@name="5_ssid"]/../../../*[3]/div[contains(@class,"-inactive")]')) > 0:
                self.bp.click('//*[@name="5_ssid"]/../../../*[3]/*[text()="Advanced Settings"]')
        else:
            print2('进入 %sg basic_adv 目录' % text)
            if len(self.bp.find_elements('//*[@name="2_ssid"]/../../../*[3]/div[contains(@class,"-inactive")]')) > 0:
                self.bp.click('//*[@name="2_ssid"]/../../../*[3]/*[text()="Advanced Settings"]')

    '''点击二级目录，进入onu内容页'''

    def to_wifi_24(self):
        self._to_Network()
        print2('进入 %s 目录'%self.bp.get_attribute('//*[@href="Network_2.4G.html" or text()="2.4G"]',name='text'))
        # self.bp.execute_script(
        #     'window.parent.frames["topFrame"].on_catolog(1);window.parent.frames["topFrame"].on_menu(10);')
        # self.bp.execute_script(
        #     'window.parent.frames["topFrame"].on_menu(10);')
        ele = self.bp.find_element('//*[@href="Network_2.4G.html" or text()="2.4G"]')
        self.bp.click_action_ele(ele)
        time.sleep(0.5)

    def to_wifi_5(self):
        self._to_Network()
        print2('进入 %s 目录' % self.bp.get_attribute('//*[@href="Network_5G.html" or text()="5G"]',name='text'))
        # self.bp.execute_script(
        #     'window.parent.frames["topFrame"].on_menu(8);')
        ele = self.bp.find_element('//*[@href="Network_5G.html" or text()="5G"]')
        self.bp.click_action_ele(ele)
        time.sleep(0.5)


    def remove_logout(self):
        self.bp.execute_script('''$("#Logout_form").attr('id', 'byebye')''')
        time.sleep(1)


    def check_success(self,timeout=5):
        s = time.time()
        while time.time() - s < timeout:
            try:
                try:
                    cont = self.bp.get_text('//*[contains(@class, "MyAlert animated")]')
                    print2('11',cont)
                except Exception as e:
                    time.sleep(0.5)
                    cont = self.bp.get_text('//*[contains(@class, "MyAlert animated")]')
                    print2('12', cont)
                self.bp.find_element('//*[@id="waiting_animation" and contains(@style,"display")]',
                                     display=False)
            except Exception as e:
                self.bp.wait(2)
            else:
                try:
                    cont = self.bp.get_text('//*[contains(@class, "MyAlert animated")]')
                    print2('12',cont)
                except:
                    pass
                return True


    # 进入LAN目录后进行操作
    def get_ssid(self):
        print2('get onu ssid')
        self.to_wifi_basic()
        ssid24 = self.bp.get_cont('//*[@name="2_ssid"]')
        # try:
        ssid5 = self.bp.get_cont('//*[@name="5_ssid"]')
        print2("ssid24",ssid24,"ssid5",ssid5)
        # except Exception as e:
        #     print2('没有5G wifi 目录',e)
        #     ssid5 = ''
        return ssid24, ssid5

    def get_encrypt(self, text='24', in_dir=True):
        '''返回当前加密方式以及全部加密方式'''
        if in_dir:
            self.to_basic_adv(text)
        if text=='24':
            s = '2_ssid'
        else:
            s = '5_ssid'
        tmp = f'//*[@name="{s}"]/../../../*[3]/div[1]//*[text()="Authentication"]'
        print2('get %sg %s' % (text, self.bp.get_attribute(tmp, name='innerHTML')))
        self.bp.js_slide(f'{tmp}/../div/div[1]/*')
        encrypt_now = self.bp.get_attribute(f'{tmp}/../div/div[1]/*', name='innerHTML')
        channel_l = self.bp.get_attributes(f'{tmp}/..//div[2]//div[@class="option selected"]', name='innerHTML')
        print2('now:', encrypt_now, 'all_option:', channel_l)
        # self.bp.screenshot_img(f"get {text}g encrypt")
        return encrypt_now, channel_l

    def set_encrypt(self, encrypt, text='24'):
        self.to_basic_adv(text)
        if text == '24':
            print2('set 2.4g wifi加密方式 %s' % encrypt)
            s = '2_ssid'
        else:
            print2('set 5g wifi加密方式 %s' % encrypt)
            s = '5_ssid'
        tmp = f'//*[@name="{s}"]/../../../*[3]/div[1]//*[text()="Authentication"]'
        if text=="24":
            self.bp.js_slide(f'//*[@name="2_ssid"]/../../../*[3]/*[text()="Advanced Settings"]')
        else:
            self.bp.js_slide(f'//*[@name="5_ssid"]/../../../*[3]/*[text()="Advanced Settings"]')
        self.bp.click_action(f'{tmp}/../div/div')

        time.sleep(0.2)
        for i in range(10):
            try:
                self.bp.click(f'{tmp}/..//div[2]//div[text()="{encrypt}"]')
            except:
                if i == 9:
                    raise
                print2(f"点击信道{encrypt}失败，继续尝试")
                self.bp.click_action(f'{tmp}/../div/div')
                time.sleep(0.2)
            else:
                break

        time.sleep(0.5)
        self.bp.click('//*[@id="wifi_25G_submit"]')
        self.bp.alert_confirm(False)
        self.check_success()

    def return_adv(self,text):
        if text=='24':
            return '2_4Adv'
        else:
            return  '5_Adv'

    # 进入Advance，to_basic_advance_24（4）目录后进行操作
    def get_channelWidth(self, text='24'):
        '''text:24或5,返回当前频宽以及全部频宽，2.4g和5g定位相同，目录不同'''
        self.to_wifi_adv()
        tmp = f'//*[@name="{self.return_adv(text)}"]//*[text()="Channel Width"]'
        print2('get %sg %s' % (text, self.bp.get_attribute(tmp, name='innerHTML')))
        channelWidth_now = self.bp.get_attribute(f'{tmp}/../div/div[1]/*', name='innerHTML')
        channelWidth_l = self.bp.get_attributes(f'{tmp}/..//div/div[2]//div[contains(@class,"option selected")]', name='innerHTML')
        print2('now:', channelWidth_now, ', all_option:', channelWidth_l)
        # if text == '24':
        #     self.bp.js_slide(f'//*[@name="2_4Adv"]')
        # else:
        #     self.bp.js_slide(f'{tmp}/../div/div[1]/*')
        # self.bp.screenshot_img(f"get {text}g channelWidth")
        return channelWidth_now, channelWidth_l

    def set_channelWidth(self, channelWidth, text='24', submit=True):
        self.to_wifi_adv()
        if submit:
            print2('set %s channelWidth %s' % (text,channelWidth))
        else:
            print2('set %s channelWidth %s,no submit' % (text,channelWidth))

        tmp = f'//*[@name="{self.return_adv(text)}"]//*[text()="Channel Width"]'
        if text=='24':
            self.bp.js_slide(f'//*[@name="2_4Adv"]')
        else:
            self.bp.js_slide(f'//*[@name="5_Adv"]')
            # self.bp.js_slide(f'{tmp}/../div/div[1]/*')
        self.bp.click(f'{tmp}/../div/div[1]/*')
        time.sleep(0.2)
        for i in range(10):
            try:
                self.bp.click(f'{tmp}/..//div/div[2]//*[text()="{channelWidth}"]')
            except:
                if i == 9:
                    raise
                print2(f"点击频宽{channelWidth}失败，继续尝试")
                self.bp.click(f'{tmp}/../div/div[1]/*')
                time.sleep(0.2)
            else:
                break
        if submit:
            time.sleep(0.5)
            self.bp.click('//*[@id="wlanAdv_submit"]')
            if not self.check_success():
                try:
                    self.bp.click('//*[@id="wlanAdv_submit"]')
                except:
                    pass
                self.check_success()

    def get_channelNumber(self, text='24', in_dir=True):
        '''返回当前信道以及全部信道选项，2.4g和5g定位相同，目录不同'''
        if in_dir:
            self.to_wifi_adv()

        tmp = f'//*[@name="{self.return_adv(text)}"]//*[text()="Channel Number"]'
        print2('get %sg %s' % (text, self.bp.get_attribute(tmp, name='innerHTML')))
        channelNumber_now = self.bp.get_attribute(f'{tmp}/../div/div[1]/*', name='innerHTML')
        channelNumber_l = self.bp.get_attributes(f'{tmp}/..//div/div[2]//div[contains(@class,"option selected")]',
                                                name='innerHTML')
        print2('now:', channelNumber_now, ', all_option:', channelNumber_l)
        # if text == '24':
        #     self.bp.js_slide(f'//*[@name="2_4Adv"]')
        # else:
        #     self.bp.js_slide(f'{tmp}/../div/div[1]/*')
        # self.bp.screenshot_img(f"get {text}g channelNumber")
        return channelNumber_now, channelNumber_l

    def set_channelNumber(self, channelNumber, text='24', in_dir=True, submit=True):
        if in_dir:
            self.to_wifi_adv()
        print2(f'set channelNumber {text} {channelNumber}')
        tmp = f'//*[@name="{self.return_adv(text)}"]//*[text()="Channel Number"]'
        if text=='24':
            self.bp.js_slide(f'//*[@name="2_4Adv"]')
        else:
            self.bp.js_slide(f'//*[@name="5_Adv"]')
        self.bp.click(f'{tmp}/../div/div[1]/*')
        time.sleep(0.2)
        for i in range(10):
            try:
                self.bp.click(f'{tmp}/..//div/div[2]//*[text()="{channelNumber}"]')
            except:
                if i == 9:
                    raise
                print2(f"点击信道{channelNumber}失败，继续尝试")
                self.bp.click(f'{tmp}/../div/div[1]/*')
                time.sleep(0.2)
            else:
                break

        # self.bp.click(wlan_d['channelNumber_s'])
        # self.bp.click(f'//*[text()="{channelNumber}"]')
        time.sleep(0.5)
        self.bp.click('//*[@id="wlanAdv_submit"]')
        if not self.check_success():
            try:
                self.bp.click('//*[@id="wlanAdv_submit"]')
            except:
                pass
            self.check_success()

    def get_wifi_pro(self, text='24', in_dir=True):
        if in_dir:
            self.to_wifi_adv()
        tmp = f'//*[@name="{self.return_adv(text)}"]//*[text()="Band"]'
        # f'//*[@name="5_Adv"]//*[text()="Band"]'
        print2('get %s' % self.bp.get_text(f'{tmp}'))
        channel_now = self.bp.get_text(f'{tmp}/../div/div[1]/*')
        print2('now:', channel_now)
        return channel_now


    def check_login_statu(self):
        try:
            self.logout_ele = self.bp.find_element('//*[@id="Logout_button"]')
        except:
            return False
        else:
            return True

    def logout_web(self):
        print2('logout web')
        # if 'logout_ele' in dir(self):
        #     self.bp.click_action_ele(self.logout_ele)
        # else:
        try:
            self.bp.click('//*[@id="Logout_button"]/*')
        except:
            print2('找不到logout按钮')



    def get_mac12(self):
        return self.bp.get_text('//*[@id="pon-mac-address"]')