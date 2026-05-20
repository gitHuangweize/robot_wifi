# coding=utf-8
import re
from base_method import *
from tcp_remote.report_excel import *
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from Crypto.Random import get_random_bytes

from my_requests import my_requests

req = my_requests()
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
    'channel': '//a[@id="B_band_Link"]',
    'submit': '//*[text()="Submit"] | //*[text()=" Submit"]',
    'auth_mode': '//*[text()="Authentication Mode"]/../../../../div',
    'auth_mode_span': '//*[text()="Authentication Mode"]/../../../../div//span'
}


def encrypted_pwd(pwd):
    key = ""
    for char in pwd:
        char_code = ord(char)
        if char_code < 16:
            key += "0" + format(char_code, 'x')
        else:
            key += format(char_code, 'x')

    if len(key) > 64:
        key = key[:64]
    else:
        key += "0" * (64 - len(key))

    # 确保生成的密钥是有效的十六进制字符串
    # print2("Generated key:", key)
    try:
        key_bytes = bytes.fromhex(key)
    except ValueError as e:
        print2("Error converting key to bytes:", e)
        return None

    return en_func(pwd, key_bytes)


def encrypt_info(pwd, crypto_aes_g_key):
    # 确保传入的密钥是有效的十六进制字符串
    print2("Provided key:", crypto_aes_g_key)
    try:
        key_bytes = bytes.fromhex(crypto_aes_g_key)
    except ValueError as e:
        print2("Error converting key to bytes:", e)
        return None
    return en_func(pwd, key_bytes)


def en_func(pwd, key):
    iv_rand = get_random_bytes(16)
    cipher = AES.new(key, AES.MODE_CBC, iv_rand)
    encrypted_pwd = cipher.encrypt(pad(pwd.encode(), AES.block_size))
    iv_encrypted_pwd = iv_rand.hex() + encrypted_pwd.hex()
    return iv_encrypted_pwd


# HG3232AXT，该风格打开页面时间较长，需要等待时间
class HG5013:
    def __init__(self, driver, bp):
        self.bp = bp
        self.onu_web = base_method(driver)
        self.url = ''
        self.Wireless1_tag = False
        self.driver = driver
        self.ac_h = False  # 标记是ac_h onu
        self.ac_h_5013 = False  ##标记是ac_h后端，5013前端onu
        self.r3610 = False
        self.check_3610_tag = 0
        self.aria_hidden_tag = False  # 需要通过样式去获取下拉框的内容

    def login(self, usr='admin', psw='admin123'):
        self.usr = usr
        self.psw = psw
        url = self.bp.get_current_url()
        print2('url', url)
        url_http = f'http://{self.url}'
        url_https = f'https://{self.url}'
        if 'https' in url:
            print2('3610 路由器, 使用https')
            rs = req.get0(f'{url_https}/boafrm/getASPdata/FMask')
            print2(rs.text)
            rs = req.post0(f'{url_https}/boafrm/admin/formUserLogin', data={'username': 'admin',
                                                                            'password': 'admin123',
                                                                            'csrfMask': rs.text})
            print2(rs)
            self.driver.refresh()
            for i in range(5):
                time.sleep(1)
                print2(self.driver.current_url)
                if '/user' in self.driver.current_url:
                    print2('已登录')
                    self.bp.click('//*[text()="Config Panel"] | //*[text()="Advanced Mode"]')
                    break
            if '/user' not in self.driver.current_url and '/admin/status' not in self.driver.current_url:
                # 密码错误，账号错误，验证码错误
                raise Exception('登录失败，请检查账号密码', usr, psw)

            self.r3610 = True
        else:

            try:
                js_str = """
              fetch("http://%s/boaform/web_login_exe.cgi", {
              method: "POST",
              headers: {
                Accept: "application/json, text/plain, */*",
                "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,es;q=0.7,pt;q=0.6,zh-HK;q=0.5",
                Connection: "keep-alive",
                "Content-Type": "application/x-www-form-urlencoded",
                Origin: "http://%s",
                Referer: "http://%s/login",
                "User-Agent":
                  "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
              },
              body: "web_login_name=%s&web_login_password=%s"
            })
              .then(response =>
                fetch("http://%s/boaform/web_login_exe.cgi", {
                  method: "POST",
                  headers: {
                    Accept: "application/json, text/plain, */*",
                    "Accept-Language":
                      "zh-CN,zh;q=0.9,en;q=0.8,es;q=0.7,pt;q=0.6,zh-HK;q=0.5",
                    Connection: "keep-alive",
                    "Content-Type": "application/x-www-form-urlencoded",
                    Origin: "http://%s",
                    Referer: "http://%s/login",
                    "User-Agent":
                      "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36"
                  },
                  body: "web_login_name=%s&web_login_password=%s"
                })
                  .then(response => console.log(response.text()))
                  .then(data => console.log("Response:", data))
                  .catch(error => console.error("Error:", error))
              )
              .then(data => console.log("Response:", data))
              .catch(error => console.error("Error:", error));


            """ % (self.url, self.url, self.url, usr, encrypted_pwd(psw), self.url, self.url, self.url, usr, psw)
                self.bp.execute_script(js_str)
                time.sleep(0.5)
                print2('http://' + self.url)
                self.bp.get('http://' + self.url)
                try:
                    rs = req.post0(f'{url_http}/cgi-bin/luci/',
                                   data={'luci_username': self.usr, "luci_password": self.psw})
                    # print2(rs.text)
                    self.cookie = re.findall(f'"sessionid":"(.*?)"', rs.text)[0]
                    print2('登录成功，sysauth_http/sysauth为', self.cookie)
                    self.token = re.findall(f'"token":"(.*?)"', rs.text)[0]
                    print2('登录成功，token为', self.token)
                    self.driver.add_cookie({'name': 'sysauth_http', 'value': self.cookie})
                    self.driver.add_cookie({'name': 'sysauth', 'value': self.cookie})
                    self.driver.refresh()
                    for i in range(5):
                        time.sleep(1)
                        print2(self.driver.current_url)
                        if 'dashboard/dashboard' in self.driver.current_url:
                            print2('已登录')
                            self.bp.click('//*[text()="Config Panel"] | //*[text()="Advanced Mode"]')
                            break
                    if 'dashboard/dashboard' not in self.driver.current_url:
                        # 密码错误，账号错误，验证码错误
                        raise Exception('登录失败，请检查账号密码', usr, psw)
                except Exception as e:
                    print2('不是ac-h', e)
                else:
                    self.ac_h = True
                    print2('ac-h界面')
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
            print2('cookie', tt)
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
                if isinstance(key, str):
                    try:
                        self.bp.find_element('//li[@aria-expanded="true"]//*[text()="%s"]' % key)
                    except:
                        print2(f'点击{key}')
                        self.bp.click('//span[text()="%s"]' % key)
                else:
                    time.sleep(1)
                    try:
                        self.bp.find_element(
                            f'//li[@aria-expanded="true"]//*[text()="{key[0]}"] | //li[@aria-expanded="true"]//*[text()="{key[1]}"]')
                    except:
                        print2(f'点击{key}')
                        self.bp.click(f'//span[text()="{key[0]}"] | //span[text()="{key[1]}"] ')

                    time.sleep(t)
                func(self)

            return run

        return wrapper

    @_to_level1_directory('Network')
    def _to_Network(self, t=0.5):
        pass

    @_to_level1_directory(['Wireless', 'Wireless Settings'])
    def _to_Wireless(self, t=0.5):
        pass

    def _to_Wireless1(self, t=0.5):
        # 新款的5013有基础模式和高级模式，进入高级模式才是之前的页面
        self.bp.click('//*[text()="Advanced Mode"]')
        time.sleep(0.5)

    '''点击二级目录，进入onu内容页'''

    def to_wifi_24(self):
        try:
            self._to_Wireless1()
        except:
            pass
        self._to_Wireless()
        print2('进入 %s 目录' % self.bp.get_attribute('//span[text()="2.4G"] | //span[text()="2.4G Config"]',
                                                      name='innerHTML'))
        try:
            self.bp.click('//span[text()="2.4G"] | //span[text()="2.4G Config"]')
        except:
            time.sleep(1.5)
            self.bp.click('//span[text()="2.4G"] | //span[text()="2.4G Config"]')
        time.sleep(0.5)

    def to_wifi_5(self):
        try:
            self._to_Wireless1()
        except:
            pass
        self._to_Wireless()
        print2('进入 %s 目录' % self.bp.get_attribute('//span[text()="5G"] | //span[text()="5G Config"]',
                                                      name='innerHTML'))
        try:
            ele = self.bp.find_element('//span[text()="5G"] | //span[text()="5G Config"]')
            self.bp.click_action_ele(ele)
        except:
            time.sleep(1.5)
            ele = self.bp.find_element('//span[text()="5G"] | //span[text()="5G Config"]')
            try:
                self.bp.click_action_ele(ele)
            except:
                time.sleep(1.5)
                print2('第三次进入wifi5')
                self.bp.click('//span[text()="5G"] | //span[text()="5G Config"]')

        time.sleep(0.5)

    def to_wifi(self, text):
        time.sleep(1)  # 不等待的话，偶尔会点不开network
        if text == '24':
            self.to_wifi_24()
        else:
            self.to_wifi_5()

    def to_wifi_adv(self, text):
        time.sleep(1)  # 不等待的话，偶尔会点不开network
        if text == '24':
            self.to_wifi_24()
            try:
                self.bp.click('//*[contains(text(),"2.4G Advanced")]')
            except:
                time.sleep(0.5)
                self.bp.click('//*[contains(text(),"2.4G Advanced")]')
        else:
            self.to_wifi_5()
            try:
                self.bp.click('//*[contains(text(),"5G Advanced")]')
            except:
                time.sleep(0.5)
                self.bp.click('//*[contains(text(),"5G Advanced")]')
        time.sleep(1)

    def logout_web(self):
        print2('logout web')
        self.bp.click('//*[@key="LANG_LOGOUT"]')
        self.bp.wait(2)

    def remove_logout(self):
        self.bp.execute_script('''$("#Logout_form").attr('id', 'byebye')''')
        time.sleep(1)

    def check_success(self, timeout=10):
        s = time.time()
        while time.time() - s < timeout:
            try:
                try:
                    cont = self.bp.get_attribute('//*[@role="alert"]/p', name="innerHTML")
                    print2('11', cont)
                except:
                    print2('未发现应用成功提示')
                    cont = self.bp.get_attribute('//*[@role="alert"]/p', name="innerHTML")
                    print2('12', cont)
            except:
                self.bp.wait(1)
            else:
                return True

    # 进入LAN目录后进行操作
    def get_ssid(self):
        print2('get onu ssid')
        self.to_wifi('24')
        ssid24 = self.bp.get_cont(
            '//*[text()="WiFi Name"]/../../../..//input | //*[text()="WLAN Name"]/../../../..//input | //*[text()="Guest WLAN Name"]/../../../..//input')
        print2(f'ssid24 {ssid24}')
        try:
            self.to_wifi('5')
            ssid5 = self.bp.get_cont(
                '//*[text()="WiFi Name"]/../../../..//input | //*[text()="WLAN Name"]/../../../..//input | //*[text()="Guest WLAN Name"]/../../../..//input')
            print2(f'ssid5 {ssid5}')
        except Exception as e:
            print2('没有5G wifi 目录', e)
            ssid5 = ''
        return ssid24, ssid5

    def check_3610(self):
        if not self.r3610 and self.check_3610_tag < 2:
            for i in range(3):
                self.bp.refresh()
                time.sleep(1)
                print2('urlttt', self.driver.current_url)
                if '/user' in self.driver.current_url:
                    print2('3610 已登录')
                    self.r3610 = True
                    self.bp.click('//*[text()="Config Panel"] | //*[text()="Advanced Mode"]')
                    break
                if 'https' in self.driver.current_url:
                    print2('3610路由器')
                    self.r3610 = True
                    break

            print2('self.r3610', self.r3610)
        self.check_3610_tag += 1

    def get_encrypt(self, text='24', in_dir=True):
        '''返回当前加密方式以及全部加密方式'''
        if in_dir:
            self.to_wifi(text)
        print2('get %sg %s' % (text, "Authentication Mode"))
        self.check_3610()

        if self.r3610 and text != '24':
            encrypt_now = self.bp.get_attributes(wlan_d['auth_mode'], name='innerHTML')
            print2('encrypt_now1', encrypt_now)
            if len(encrypt_now) == 0:
                print2('获取加密方式失败，等待1秒重新获取')
                time.sleep(1)
                encrypt_now = self.bp.get_attributes(wlan_d['auth_mode_span'], name='innerHTML')
                print2('encrypt_now2', encrypt_now)

            encrypt_now = encrypt_now[-1]
        else:
            encrypt_now = self.bp.get_text(wlan_d['auth_mode'])
        if encrypt_now == '':
            if text != '24':
                encrypt_now = self.bp.get_attributes(wlan_d['auth_mode_span'], name='innerHTML')
                print2('encrypt_now', encrypt_now)
                if len(encrypt_now) == 0:
                    print2('获取加密方式失败，等待1秒重新获取')
                    time.sleep(1)
                    encrypt_now = self.bp.get_attributes(wlan_d['auth_mode_span'], name='innerHTML')
                    print2('encrypt_now', encrypt_now)
                encrypt_now = encrypt_now[-1]
        print2('encrypt_now', encrypt_now)

        if self.ac_h and not self.ac_h_5013:
            try:
                channel_l = self.bp.get_attributes(
                    '//span[text()="None"]/../..//li[@role="option" and not(contains(@style,"display: none"))]/span',
                    name='innerHTML')
            except:
                self.ac_h_5013 = True
                print2('是ac_h_5013')
                channel_l = self.bp.get_attributes(
                    '//span[text()="Open"]/../..//li[@role="option" and not(contains(@style,"display: none"))]/span',
                    name='innerHTML')  # 通过open定位其他选项
        else:
            channel_l = self.bp.get_attributes(
                '//span[text()="Open"]/../..//li[@role="option" and not(contains(@style,"display: none"))]/span | //span[text()="None"]/../..//li[@role="option" and not(contains(@style,"display: none"))]/span',
                name='innerHTML')  # 通过open定位其他选项
        print2('now:', encrypt_now, 'all_option:', channel_l)
        return encrypt_now, channel_l

    def set_encrypt(self, encrypt, text='24'):
        self.to_wifi(text)
        if text == '24':
            print2('set 2.4g wifi加密方式 %s' % encrypt)
        else:
            print2('set 5g wifi加密方式 %s' % encrypt)
        print2('self.r3610', self.r3610)
        if self.r3610 and text != '24':
            eles = self.bp.find_elements('//*[text()="Authentication Mode"]/../../../../div')
            # print2('eles', len(eles),eles)
            if len(eles) == 0:
                time.sleep(1)
                eles = self.bp.find_elements('//*[text()="Authentication Mode"]/../../../../div')
                # print2('eles1111', len(eles),eles)
            self.bp.click_action_ele(eles[-1])
        else:
            self.bp.click('//*[text()="Authentication Mode"]/../../../../div')
        time.sleep(1)
        print2(f'点击//*[text()="{encrypt}"]')
        self.bp.click(f'//*[text()="{encrypt}"]')
        if not self.r3610:
            if 'wpa' in encrypt.lower():
                encrypt_mode = self.bp.get_attributes('//*[text()="Encryption Mode"]/../../../../div//span',
                                                      name='innerHTML')
                print2('set aaaencrypt_mode', encrypt_mode, type(encrypt_mode), encrypt_mode == ['Select'])
                if encrypt_mode == ['Select']:
                    time.sleep(1)
                    l1 = ['TKIP/CCMP (AES)', 'CCMP', 'CCMP (AES)', 'TKIP']
                    eles = self.bp.find_elements('//*[text()="Encryption Mode"]/../../../../div')
                    self.bp.click_action_ele(eles[-1])
                    time.sleep(1)
                    tmp1 = ' | '.join([f'//*[text()="{v}"]' for v in l1])
                    self.bp.click(tmp1)
                else:
                    try:
                        if self.r3610 and text != '24':
                            eles = self.bp.find_elements('//*[text()="Authentication Mode"]/../../../../div')
                            self.bp.click_action_ele(eles[-1])
                        else:
                            self.bp.click(
                                '//*[text()="Authentication Mode"]/../../../../div')
                        self.bp.click(f'//*[text()="{encrypt_mode[-1]}"]')
                    except:
                        print2(f'Encryption Mode{encrypt_mode[-1]}失败')

        # if self.ac_h or self.r3610:
        wifi_psw = [self.psw24 if text == '24' else self.psw5][0]
        print2(f'{text}g输入密码', wifi_psw)
        time.sleep(0.5)
        try:
            if self.r3610:
                eles = self.bp.find_elements('//*[@type="password"]')
                eles[-1].clear()
                eles[-1].send_keys(wifi_psw)
            else:
                self.bp.clear_and_input('//*[@type="password"]', value=wifi_psw)
        except Exception as e:
            print2(f'输入wifi密码失败{e}')

        self.bp.click(wlan_d['submit'])
        self.check_success()
        if self.r3610:
            self.bp.refresh()

    # 进入Advance，to_wifiance_24（4）目录后进行操作
    def get_channelWidth(self, text='24'):
        '''text:24或5,返回当前频宽以及全部频宽，2.4g和5g定位相同，目录不同'''
        self.to_wifi_adv(text)
        print2(f'get {text}g channelWidth(Band Width)')
        self.check_3610()
        if self.ac_h and not self.ac_h_5013:
            try:
                channelWidth_now = self.bp.get_text(
                    '//*[text()="Band Width"]/../../../../div//label[contains(@class,"is-active")]')
                channelWidth_l = self.bp.get_attributes('//*[text()="Band Width"]/../../../../div//span',
                                                        name='innerHTML')
            except:  # 5013也出这个版本了，api变，网页不变
                self.ac_h_5013 = True
                print2('是ac_h_5013')
                channelWidth_now = self.bp.get_text('//*[text()="Band Width"]/../../../../div')
                channelWidth_l = self.bp.get_attributes(
                    '//span[contains(text(),"MHz")]/../..//li[@role="option" and not(contains(@style,"display: none"))]/span',
                    name='innerHTML')
        else:
            if self.r3610:
                try:
                    channelWidth_now = self.bp.get_text('//*[text()="Band Width"]/../../../../div//span')
                except:
                    time.sleep(0.5)
                    channelWidth_now = self.bp.get_text('//*[text()="Band Width"]/../../../../div//span')
            else:
                channelWidth_now = self.bp.get_text('//*[text()="Band Width"]/../../../../div')
            if not self.aria_hidden_tag:
                channelWidth_l = self.bp.get_attributes(
                    '//span[contains(text(),"MHz")]/../..//li[@role="option" and not(contains(@style,"display: none"))]/span',
                    name='innerHTML')

            if self.aria_hidden_tag:
                self.bp.click('//*[text()="Band Width"]/../../../../div')
                channelWidth_l = self.bp.get_attributes(
                    '//*[@aria-hidden="false"]//li/span',
                    name='innerHTML')

        print2('now:', channelWidth_now, ', all_option:', channelWidth_l)
        return channelWidth_now, channelWidth_l

    def set_channelWidth(self, channelWidth, text='24', submit=True):
        self.to_wifi_adv(text)
        if submit:
            print2('set channelWidth(Band Width) %s' % channelWidth)
        else:
            print2('set channelWidth(Band Width) %s,no submit' % channelWidth)
        self.bp.click('//*[text()="Band Width"]/../../../../div')
        time.sleep(1)
        if not self.aria_hidden_tag:
            try:
                self.bp.click(f'//*[text()="{channelWidth}"]')
            except:
                self.bp.click(f'//*[@aria-hidden="false"]//*[text()="{channelWidth}"]')
                self.aria_hidden_tag = True
        else:

            self.bp.click(f'//*[@aria-hidden="false"]//*[text()="{channelWidth}"]')

        if submit:
            self.bp.click(wlan_d['submit'])
            self.check_success()

    def get_channelNumber(self, text='24', in_dir=True):
        '''返回当前信道以及全部信道选项，2.4g和5g定位相同，目录不同'''
        if in_dir:
            self.to_wifi_adv(text)
        print2(f'get {text}g channelNumber(Channel)')
        self.check_3610()
        if self.r3610:
            try:
                channelNumber_now = self.bp.get_text('//*[text()="Channel"]/../../../../div//span')
            except:
                time.sleep(1)
                channelNumber_now = self.bp.get_text('//*[text()="Channel"]/../../../../div//span')
        else:
            channelNumber_now = self.bp.get_text('//*[text()="Channel"]/../../../../div')
        if not self.aria_hidden_tag:
            channelNumber_l = self.bp.get_attributes(
                '//span[text()="Auto"]/../..//li[@role="option" and not(contains(@style,"display: none"))]/span | //span[text()="Auto(DFS)"]/../..//li[@role="option" and not(contains(@style,"display: none"))]/span',
                name='innerHTML')
            for v in channelNumber_l:
                if 'ps' in v:
                    self.aria_hidden_tag = True
                    print2('self.aria_hidden_tag', self.aria_hidden_tag)
                    break
        if self.aria_hidden_tag:
            self.bp.click('//*[text()="Channel"]/../../../../div')
            time.sleep(1)
            channelNumber_l = self.bp.get_attributes(
                '//*[@aria-hidden="false"]//li/span',
                name='innerHTML')

        print2('now:', channelNumber_now, ', all_option:', channelNumber_l)
        return channelNumber_now, channelNumber_l

    def set_channelNumber(self, channelNumber, text='24', in_dir=True, submit=True):
        if in_dir:
            self.to_wifi_adv(text)
        if submit:
            print2('set channelNumber(Channel) %s' % channelNumber)
        else:
            print2('set channelNumber(Channel) %s,no submit' % channelNumber)
        self.bp.click('//*[text()="Channel"]/../../../../div')
        time.sleep(1)
        if not self.aria_hidden_tag:
            try:
                self.bp.click(f'//*[text()="{channelNumber}"]')
            except:
                self.bp.click(f'//*[@aria-hidden="false"]//*[text()="{channelNumber}"]')
                self.aria_hidden_tag = True
        else:
            self.bp.click(f'//*[@aria-hidden="false"]//*[text()="{channelNumber}"]')
        if submit:
            self.bp.click(wlan_d['submit'])
            self.check_success()

    def get_wifi_pro(self, text='24', in_dir=True):
        if in_dir:
            self.to_wifi_adv(text)
        print2(f'get {text} wifi_pro(RF Mode)')
        channel_now = self.bp.get_text(
            '//*[text()="RF Mode"]/../../../../div | //*[text()="WLAN Mode"]/../../../../div')
        print2('now:', channel_now)
        return channel_now

