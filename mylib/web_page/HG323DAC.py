# coding=utf-8
import copy
import os
import re
import time
import sys
from base_method import *
from tcp_remote.report_excel import *

'''该模板适用于323dac/2801rgw2.2类型的页面'''

wan_dic = {'wan_name': '//select[@id="lkname"]',
           'mode': '//select[@id="lkmode"]',
           'ip_version': '//*[@id="IpProtocolType"]',
           'conn_mode': '//input[@id="ipmode" and @value="%s"]',  # 0是dhcp,1是static,2是pppoe,/../.././th是文本
           'static_ipv6': '//input[@id="IPMode" and @value="3"]',   #ipv6时静态是这个定位
           'enable_nat': '//*[@name="napt"]',
           'enable_vlan': '//*[@name="vlan"]',  # checkbox
           'vlan_id': '//*[@name="vid" and not(@disabled)]',
           'vlan_cos': '//select[@name="vprio" and not(@disabled)]',
           'mtu': '//*[@name="mtu"]',
           'manaul_dns': '//*[@name="dnsMode" and @checked]',  #checkbox
           'username': '//*[@name="pppUsername"]',  # _ipv4_pppoe
           'password': '//*[@name="pppPassword"]',
           'service_name': '//*[@name="pppServiceName"]',
           'ppp_type': '//*[@name="pppCtype"]',
           'ip_address': '//*[@name="ipAddr"]',  # _ipv4_static
           'subnet_mask': '//*[@name="netMask"]',
           'default_gateway': '//*[@name="remoteIpAddr"]',
           'primary_dns': '//*[@name="v4dns1" and not(@disabled)]',
           'standby_dns': '//*[@name="v4dns2" and not(@disabled)]',
           'service_mode': '//*[@id="applicationtype"]',
           'disable_lan_dhcp': '//*[@name="disableLanDhcp"]',  # checkbox
           # 'bridge_igmp': '//*[@name="enableBridgeIgmp"]',  # 323dac独有
           'bind_port': [
               '//table[@id="tbbind" and not(contains(@style, "display: none"))]//*[@name="chkpt" and @type="checkbox"]'],
           ##ipv6地址
           'global_ipv6_mode': '//*[@name="AddrMode"]',
           'ipv6_ip_address': '//*[@id="Ipv6Addr"]',
           'ipv6_prefix_length': '//*[@id="Ipv6PrefixLen"]',
           'ipv6_default_gateway': '//*[@id="Ipv6Gateway"]',
           'dhcp_enabled_prefix_proxy': '//*[@name="iapd"]',   #checkbox
           # 323dac独有
           'manaul_dnsv6': '//*[@name="dnsv6Mode" and @checked]',
           'primary_dnsv6': '//*[@name="Ipv6Dns1"]',
           'standby_dnsv6': '//*[@name="Ipv6Dns2"]',
           'wan_num': '//select[@id="lkname"]//option'}

# //*[not(contains(@style, "display: none"))]  #不隐藏

dhcpServer_dic = {
    'lan_ip_address': '//*[@name="uIp"]',
    'lan_subnet_mask': '//*[@name="uMask"]',
    'dhcp_server': '//*[@name="uDhcpType" and @value="%s"]',  # 启用选项，没选到就是没启用
    'lease_time': '//*[@name="ulTime"]',
    'beginning_ip': '//*[@name="dhcpRangeStart"]',
    'ending_ip': '//*[@name="dhcpRangeEnd"]',
    'dns_mode': '//*[@name="ipv4landnsmode"]',
    'master_dns': '//*[@name="Ipv4Dns1"]',
    'slave_dns': '//*[@name="Ipv4Dns2"]',
    'gateway': ''  # 没有显示，不测
}

voip_basic_dic = {
    'proxy_primary_addr': '//*[@name="proxy0_addr"]',
    'proxy_primary_port': '//*[@name="proxy0_port"]',
    'proxy_standby_addr': '//*[@name="proxy1_addr"]',
    'proxy_standby_port': '//*[@name="proxy1_port"]',
    'primary_addr': '//*[@name="register_addr"]',
    'primary_port': '//*[@name="register_port"]',
    'standby_addr': '//*[@name="backupreg_addr"]',
    'standby_port': '//*[@name="backupreg_port"]',
    'outbound_proxy_addr': '//*[@name="proxy0_obAddr"]',
    'outbound_proxy_port': '//*[@name="proxy0_obPort"]',
    'register_interval': '//*[@name="proxy0_reg_expire"]',
    'account_active': '//*[@name="port%s_account_enable"]',  # 1是pots1,2是pots2，
    'user_num': '//*[@name="port%s_login_id"]',  # 同上，num和account和左边的名字是相反的
    'user_account': '//*[@name="port%s_number"]',  # 同上
    'user_pw': '//*[@name="port%s_password"]',  # 同上
    'pots_num': '//*[contains(@name,"account_enable")]'  # 通过这个定位到多少个元素来判断有多少个pots数量
}

voip_advance_dic = {
    'sip_local_port': '//*[@name="sipPort"]',
    'heartbeat_switch': '//select[@name="HeartbeatMode"]',  # epon才有，on为开启，off为关闭
    'heartbeat_cycle': '//*[@name="HeartbeatCycle"]',
    'vad': '//*[@name="useVad"]',
    'echo_cancel': '//*[@name="echo_cancellation"]',
    'input_gain': '//*[@name="recv_gain_l1"]',
    'output_gain': '//*[@name="send_gain_l1"]',
    'dtmf_mode': '//select[@name="dtmfMode"]',
}

device_info_dic = {
    'software_version': '//*[contains(text(), "Firmware") or contains(text(), "软件")]/../td',
    'hardware_version': '//*[contains(text(), "Hardware") or contains(text(), "硬件")]/../td'
}

firewall_dic = {
    'firewall_level': '//select[@name="filterLevel"]',
    # 'attcak_pro': ''
}

wlan_d = {
    'ssid': '//*[@name="ssid"]',
    # 选项已打开的时候
    # div下拉框已显示选项，此时不能再点击该项
    'encrypt_s': '//select[@id="security_method"]',  # now,同时作 点击项
    'encrypt_a': '//select[@id="security_method"]/option',  # 加密方式all_option
    'channelWidth_s': '//*[@name="chanwid"]',
    'channelWidth_a': '//*[@name="chanwid"]/option',
    'channelNumber_s': '//*[@name="chan"]',
    'channelNumber_a': '//*[@name="chan"]/option',
    'name': '/../../th',  # 在加密方式、频宽、信道后面加，可get 名字
    'channel': '//*[@name="band"]'
}

class HG323DAC:
    def __init__(self, driver, bp):
        self.bp = bp
        self.onu_web = base_method(driver)


    def login(self, usr='admin', psw='admin123'):
        try:
            self.bp.clear_and_input( '//*[@name="username1"]', value=usr)
            self.bp.clear_and_input( '//*[@name="psd1"]', value=psw)
            try:
                code = self.bp.get_attribute( '//input[@id="check_code"]', name='value')
                print2('code:', code)
                self.bp.clear_and_input( '//input[@name="verification_code"]', value=code)
            except:
                print2('no code')
            self.bp.click( '//input[@onclick="on_submit();"]')
            time.sleep(0.5)
        except Exception as e:
            print2('login fail or already login,%s' % e.args[0])
            return 3,''
        cont = ''
        try:
            cont = self.bp.get_text('//h4')
        except:
            pass
        if 'error' in cont.lower():
            # 密码错误，账号错误，验证码错误
            print2(cont, usr, psw)
            return 2,cont
        print2('login success')
        return 1,cont

    '''一级目录'''

    def _to_level1_directory(key):
        def wrapper(func):
            def run(self, t=0.5):
                self.onu_web.in_topFrame()
                print2('进入 %s 目录' % self.bp.get_cont('//a[@onclick="on_catolog(%s);"]/*' % key))
                self.bp.click( '//a[@onclick="on_catolog(%s);"]' % key)
                time.sleep(t)
            return run
        return wrapper

    @_to_level1_directory(1)
    def _to_Network(self, t=0.5):
        pass

    # @_to_level1_directory(3)
    # def _to_Application(self, t=0.5):
    #     pass
    #
    # @_to_level1_directory(0)
    # def to_status(self):
    #     pass
    #
    # @_to_level1_directory(4)
    # def to_management(self):
    #     pass
    #
    # @_to_level1_directory(2)
    # def _to_Security(self):
    #     pass

    '''二级目录'''

    def _to_level_directory(func0, level=2):
        def wrapper(func1):
            def run(self):
                func0(self)
                if level == 2:  # 点击二级目录
                    self.onu_web.in_topFrame()  # 一级目录下面那行目录
                else:  # 点击三级目录
                    self.onu_web.in_leftFrame()  # 左边那行目录
                func1(self)
                time.sleep(0.5)
                self.onu_web.in_mainFrame()

            return run

        return wrapper

    @_to_level_directory(_to_Network)
    def to_wan(self):
        '''进入wan配置页面'''
        self.bp.click( '//a//span[contains(text(),"Internet")]')

    @_to_level_directory(_to_Network)
    def to_lan(self):
        self.bp.click( '//*[@text()="LAN" or @onclick="on_menu(6);"]')

    # @_to_level_directory(_to_Application)
    # def to_voip_setting(self):
    #     self.bp.click( '//a[@onclick="on_menu(8);"]')
    #
    # @_to_level_directory(to_status)
    # def to_device_info(self):
    #     self.bp.click( '//a[@onclick="on_menu(2);"]')
    #
    # @_to_level_directory(_to_Security)
    # def to_firewall(self):
    #     self.bp.click( '//a[@onclick="on_menu(4);"]')
    #
    # @_to_level_directory(_to_Security)
    # def to_IP_Port_Filtering(self):
    #     self.bp.click( '//a[@onclick="on_menu(8);"]')

    '''三级目录'''

    # @_to_level_directory(to_voip_setting, 3)
    # def to_voip_basic(self):
    #     self.bp.click( '//a[@href="app_voip.asp"]')

    # @_to_level_directory(to_voip_setting, 3)
    # def to_voip_advance(self):
    #     self.bp.click( '//a[@href="app_voip2.asp"]')
    #
    # @_to_level_directory(to_IP_Port_Filtering, 3)
    def to_common_filtering(self):
        self.bp.click( '//a[@href="rmtacc.asp"]')

    def to_wifi_advance_24(self):
        self._to_Network()
        self.onu_web.in_topFrame()
        print2('进入 %s 目录'%self.bp.get_attribute('//*[text()="2.4G"]',name='innerHTML'))
        # self.bp.execute_script(
        #     'window.parent.frames["topFrame"].on_catolog(1);window.parent.frames["topFrame"].on_menu(10);')
        # self.bp.execute_script(
        #     'window.parent.frames["topFrame"].on_menu(10);')
        ele = self.bp.find_element('//*[text()="2.4G"]/..')
        self.bp.click_action_ele(ele)
        self.onu_web.in_mainFrame()
        time.sleep(0.5)

    def to_wifi_advance_5(self):
        self._to_Network()
        self.onu_web.in_topFrame()
        print2('进入 %s 目录' % self.bp.get_attribute('//*[text()="5G"]',name='innerHTML'))
        # self.bp.execute_script(
        #     'window.parent.frames["topFrame"].on_menu(8);')
        ele = self.bp.find_element('//*[text()="5G"]/..')
        self.bp.click_action_ele(ele)
        self.onu_web.in_mainFrame()
        time.sleep(0.5)

    def to_wifi_adv(self, text):
        if text == '24':
            self.to_wifi_advance_24()
        else:
            self.to_wifi_advance_5()
    '''具体方法'''

    def get_24g_wifi_channel(self):
        channel = self.bp.execute_script("return window.parent.frames['mainFrame'].wlanSetup.chan.value")
        print2(channel)
        if str(channel) == '0':
            return 'auto'
        if int(channel) == 20:
            print2('c auto')
            return 'auto'
        return channel

    def get_5g_wifi_channel(self):
        # 跟2.4g一样的方法
        c = self.get_24g_wifi_channel()
        if int(c) == 20:
            print2('c auto')
            return 'auto'
        else:
            return c

    def get_5g_wifi_is_open(self):
        self.to_wifi_advance_5()
        tmp = self.bp.execute_script('return window.parent.frames["mainFrame"].wlanSetup.wlanDisabled.value')
        print2(tmp, 'disable value')
        if 'OFF' in tmp:
            return True
        else:
            return False

    def get_24g_wifi_protocol(self):
        # 需加载jq后运行
        # tmp = self.bp.execute_script('''return $('[name="band"').val()''')
        # print2(tmp)
        tmp = self.bp.execute_script(
            "return window.parent.frames['mainFrame'].wlanSetup.band.options[window.parent.frames['mainFrame'].wlanSetup.band.selectedIndex].text;")
        tmp = re.findall(r'[(](.*)[)]', tmp)[0].replace('+', '').lower()
        print2(tmp)
        return tmp

    def get_24g_wifi_name(self):
        name = self.bp.execute_script("return window.parent.frames['mainFrame'].wlanSetup.ssid.value")
        print2(name)
        return name

    def get_24g_wifi_password(self, mode=2):
        # 跳转密码页面
        if mode == 2:
            self.bp.execute_script(
                "window.parent.frames['mainFrame'].location = 'boaform/formWlanRedirect?redirect-url=/wlwpa.asp&wlan_idx=1'")

            time.sleep(1)
            # 返回密码
            psw = self.bp.execute_script('return window.parent.frames["mainFrame"].formEncrypt.pskValue.value')
            print2(psw)
            self.to_wifi_advance_24()
        else:
            self.bp.execute_script(
                "window.parent.frames['mainFrame'].location = 'boaform/formWlanRedirect?redirect-url=/wlwpa.asp&wlan_idx=0'")

            time.sleep(1)
            # 返回密码
            psw = self.bp.execute_script('return window.parent.frames["mainFrame"].formEncrypt.pskValue.value')
            print2(psw)
            self.to_wifi_advance_5()
        time.sleep(0.5)
        return psw

    def get_24g_wifi_is_open(self):
        self.to_wifi_advance_24()
        tmp = self.bp.execute_script('return window.parent.frames["mainFrame"].wlanSetup.wlanDisabled.value')
        print2(tmp, 'disable value')
        if 'OFF' in tmp:
            return True
        else:
            return False

    def get_24g_wifi_is_hide(self):
        tmp = self.bp.execute_script('return window.parent.frames["mainFrame"].wlanSetup.wlHide.value')
        print2(tmp, 'hide value')
        if 'OFF' in tmp:
            return False
        else:
            return True

    def get_24g_wifi_area(self):
        self.bp.switch_in_iframe0('mainFrame')
        tmp = re.sub(r'(.*) ', '', self.bp.get_select_text( '//tr[@id="wifi_regdomain_demo"]/td/select')).lower()
        print2('area ' + tmp)
        return tmp

    def get_24g_wifi_power(self):
        self.bp.switch_in_iframe0('mainFrame')
        rs = self.bp.get_select_text( '//select[@name="txpower"]')
        return re.sub(r'[^0-9]', '', rs)

    def get_24g_wifi_width(self):
        width = self.bp.execute_script(
            "return window.parent.frames['mainFrame'].wlanSetup.chanwid.options[window.parent.frames['mainFrame'].wlanSetup.chanwid.value].text")
        print2(width, 'width')
        return width.replace('MHz', '')

    '''wifi部分'''

    def check_success(self,timeout=5):
        s = time.time()
        while time.time() - s < timeout:
            try:
                cont = self.bp.get_cont('//blockquote/h4')
                print2(cont)
                self.bp.click('//blockquote//*[@type="button"]')
                return True
            except:
                time.sleep(0.1)

    # 进入LAN目录后进行操作
    def get_ssid(self):
        print2('get onu ssid')
        self.to_wifi_adv('24')
        ssid24 = self.bp.get_cont(wlan_d['ssid'])
        try:
            self.to_wifi_adv('5')
            ssid5 = self.bp.get_cont(wlan_d['ssid'])
        except Exception as e:
            print2('没有5G wifi 目录',e)
            ssid5 = ''
        return ssid24, ssid5

    def get_encrypt(self, text='24', in_dir=True):
        '''返回当前加密方式以及全部加密方式'''
        if in_dir:
            self.to_wifi_adv(text)
        self.onu_web.in_leftFrame()
        self.bp.click('//*[contains(@href,"wlwpa.asp&wlan_idx")] | //*[text()="WLAN Security"]')  #进入安全设置
        self.onu_web.in_mainFrame()
        print2('get %sg %s' % (text, self.bp.get_attribute(wlan_d['encrypt_s'] + wlan_d['name'], name='innerHTML')))
        encrypt_now = self.bp.get_select_text(wlan_d['encrypt_s'])
        channel_l = self.bp.get_attributes(wlan_d['encrypt_a'], name='innerHTML')
        print2('now:', encrypt_now, 'all_option:', channel_l)
        return encrypt_now, channel_l

    def set_encrypt(self, encrypt, text='24'):
        self.to_wifi_adv(text)
        self.onu_web.in_leftFrame()
        self.bp.click('//*[contains(@href,"wlwpa.asp&wlan_idx")] | //*[text()="WLAN Security"]')  # 进入安全设置
        self.onu_web.in_mainFrame()
        if text == '24':
            print2('set 2.4g wifi加密方式 %s' % encrypt)
        else:
            print2('set 5g wifi加密方式 %s' % encrypt)
        # self.bp.click(wlan_d['encrypt_s'])
        self.bp.select_by_text(wlan_d['encrypt_s'],text=encrypt)
        if 'wpa' in encrypt.lower():
            try:
                ele = self.bp.find_element('//*[@name="ciphersuite_t"]')
                if not ele.is_selected():
                    self.bp.click_action_ele(ele)
            except:
                pass
        self.bp.click('//*[@name="save"]')
        self.bp.alert_confirm(False)
        self.check_success()

    # 进入Advance，to_wifi_advance_24（4）目录后进行操作
    def get_channelWidth(self, text='24'):
        '''text:24或5,返回当前频宽以及全部频宽，2.4g和5g定位相同，目录不同'''
        self.to_wifi_adv(text)
        print2('get %s' % self.bp.get_attribute(wlan_d['channelWidth_s'] + wlan_d['name'], name='innerHTML'))
        channelWidth_now = self.bp.get_select_text(wlan_d['channelWidth_s'])
        channelWidth_l = self.bp.get_attributes(wlan_d['channelWidth_a'],name='innerHTML')
        print2('now:', channelWidth_now, ', all_option:', channelWidth_l)
        return channelWidth_now, channelWidth_l

    def set_channelWidth(self, channelWidth, text='24', submit=True):
        self.to_wifi_adv(text)
        if submit:
            print2('set channelWidth %s' % channelWidth)
        else:
            print2('set channelWidth %s,no submit' % channelWidth)
        self.bp.select_by_text(wlan_d['channelWidth_s'],text=channelWidth)
        if submit:
            self.bp.click('//*[@name="save"]')
            if not self.check_success():
                self.bp.click('//*[@name="save"]')
                self.check_success()

    def get_channelNumber(self, text='24', in_dir=True):
        '''返回当前信道以及全部信道选项，2.4g和5g定位相同，目录不同'''
        if in_dir:
            self.to_wifi_adv(text)
        print2('get %s' % self.bp.get_attribute(wlan_d['channelNumber_s'] + wlan_d['name'], name='innerHTML'))
        channelNumber_now = self.bp.get_select_text(wlan_d['channelNumber_s'])
        channelNumber_l = self.bp.get_attributes(wlan_d['channelNumber_a'],name='innerHTML')
        print2('now:', channelNumber_now, ', all_option:', channelNumber_l)
        return channelNumber_now, channelNumber_l

    def set_channelNumber(self, channelNumber, text='24', in_dir=True, submit=True):
        if in_dir:
            self.to_wifi_adv(text)
        print2('set channelNumber %s' % channelNumber)
        self.bp.select_by_text(wlan_d['channelNumber_s'],text=channelNumber)
        self.bp.click('//*[@name="save"]')
        if not self.check_success():
            self.bp.click('//*[@name="save"]')
            self.check_success()

    def get_wifi_pro(self, text='24', in_dir=True):
        if in_dir:
            self.to_wifi_adv(text)
        print2('get %s' % self.bp.get_attribute(wlan_d['channel'] + wlan_d['name'], name='innerHTML'))
        channel_now = self.bp.get_select_text(wlan_d['channel'])
        print2('now:', channel_now)
        return channel_now

    def get_wanInfo(self):
        self.to_status()
        self.bp.click( '//a[@onclick="on_menu(4);"]')
        self.onu_web.in_mainFrame()
        try:
            state = self.bp.get_text( '//*[@id="lstrc"]/tbody/tr[2]')
        except:
            err_path = self.bp.screenshot_img()
            raise Exception('查询不到wan信息，截图路径:%s' % err_path)
        return state

    def get_voipInfo(self):
        self.to_status()
        cont = self.bp.get_text( '//a[@onclick="on_menu(8);"]')
        if 'voip' in cont.lower() or '语音' in cont.lower():  # 适应v2801rgw2.2，没有语音目录的情况
            self.bp.click( '//a[@onclick="on_menu(8);"]')  # 点击语音信息二级目录
            self.onu_web.in_mainFrame()
            state = self.bp.get_text( '//tbody')
            return state
        else:
            raise Exception('当前onu web的status目录下不存在VoipInfo目录。')

    def get_soft_ver(self):
        self.to_status()
        self.onu_web.in_mainFrame()
        ver = self.bp.get_text( '//blockquote/div[2]//tr[4]/td')
        return ver

    def upgrade_onu(self, filename):
        print2(u"升级文件名：" + filename)
        is_voip_exist = self.check_voip_exist()
        self.to_management()
        self.bp.click( '//a[@onclick="on_menu(4);"]')  # 进入设备管理二级目录
        self.onu_web.in_leftFrame()
        # 进入升級文件三级目录
        cont = self.bp.get_text( '//table[@id="lstmenu"]//tr[3]//a')
        if 'upgrade' in cont.lower() or '升级' in cont.lower():
            print2('dac upgrade')
            self.bp.click( '//table[@id="lstmenu"]//tr[3]//a')
        else:
            print2('2801rgw upgrade')
            self.bp.click( '//table[@id="lstmenu"]//tr[2]//a')  # 2801中性的设备管理下目录比dac少一个
        self.onu_web.in_mainFrame()
        self.bp.input( '//input[@type="file"]', filename)
        self.bp.click( '//*[@class="link_bg"]')  # 确认按钮
        # 提示：确认升级
        cont = self.bp.alert_confirm()  # 323dac\323dacv2
        statu = self._check_upload_status(filename, cont)
        if statu:
            self.bp.wait(20)
            for i in range(20):
                rs = self._check_upload_status(filename, is_voip_exist=is_voip_exist)
                if rs:
                    print2('正常升级中')
                    if i < 4:
                        self.bp.wait(20)  # 100s内，20秒查看一次
                    else:
                        self.bp.wait(5)  # 100-175s内，5秒查看一次
                else:
                    if i == 0:
                        print2('sleep 30s')
                        time.sleep(30)
                    else:
                        print2('sleep 10s')
                        time.sleep(10)
                    return False
        else:
            print2('sleep 10s')
            time.sleep(10)
            return False

    def _check_upload_status(self, filename='', cont='', is_voip_exist=None):
        '''检查升级过程中中页面是否提示升级失败信息'''
        if 'really' in cont or '确' in cont:  # 确认升级信息
            return True
        elif 'invalid' in cont:  # 上传文件时显示无效文件，后缀名不对的时候会显示
            return False
        self.onu_web.in_mainFrame()
        try:
            cont = self.bp.get_text( '//blockquote/h4')
            if 'fail' in cont.lower():  # 后缀名正确，上传后检查到文件错误
                err_path = self.bp.screenshot_img()
                print2('fail%s(%s),截图路径:%s' % (cont, filename, err_path))
                return False
        except:
            pass
        try:
            self.bp.find_element( '//form[@name="frm"]')
            try:
                print2(self.bp.get_text( '//blockquote//h4'), '%ss' % self.bp.execute_script("return h;"))
                if int(self.bp.execute_script("return h;")) > 0:
                    return True  # 正常升级中
                else:
                    return False  # 时间到，返回False
            except:
                err_path = self.bp.screenshot_img()
                if is_voip_exist is True:  # dac因为有升级限制，显示incorrect file，升级失败
                    print2('incorrect file(%s),截图路径:%s' % (filename, err_path))
                    return False
                if is_voip_exist is False:  # 2801rgw中升级文件上传成功，升级中会显示这项
                    return True
        except:
            # 显示连接已重置或找不到文件，出现在文件类型正常，但是文件属于其他onu型号的情况
            try:
                err_path = self.bp.screenshot_img()
                self.bp.find_element( '//*[@id="sub-frame-error"]')
                print2('lost connection(%s),截图路径:%s' % (filename, err_path))
                return False
            except:  # 升级成功后不显示失去连接页面，直接显示登录页面
                err_path = self.bp.screenshot_img()
                print2('(%s),截图路径:%s' % (filename, err_path))

    def modify_user_pw(self, old_pw, new_pw, username='admin'):
        print2('old_password:', old_pw, 'new_password:', new_pw)
        self.to_management()
        # self.bp.click( '//a[@onclick="on_menu(2);"]')  # 进入用户管理页面
        time.sleep(0.5)
        self.onu_web.in_mainFrame()
        try:
            self.bp.clear_and_input( '//input[@name="oldPasswd"]', old_pw)
        except:
            self.to_management()  # 有时候运行会进不到用户管理里面，再点一次
            time.sleep(0.5)
            self.bp.clear_and_input( '//input[@name="oldPasswd"]', old_pw)
        self.bp.clear_and_input( '//input[@name="newPasswd"]', new_pw)
        self.bp.clear_and_input( '//input[@name="affirmPasswd"]', new_pw)
        time.sleep(0.5)
        try:
            self.bp.click( '//*[@class="link_bg"]')
        except:
            self.bp.click( '//input[@onclick="on_submit();"]')
        status = self._check_pw_modify(old_pw, new_pw)
        if status is False:
            print2('modify password Fail.')
            return False
        else:
            print2('modify password Success.new password is %s' % new_pw)
        re_login = self.login(username, new_pw)
        print2(re_login)
        if re_login is True:
            print2('修改密码可用新密码%s正常登录' % new_pw)
            return True
        else:
            raise Exception('The password modification is not effective')

    def _check_pw_modify(self, old_pw, new_pw):
        self.bp.check_alert()
        try:
            cont = self.bp.get_text( '//blockquote/h4')
        except:
            pass
        else:
            raise Exception(cont, old_pw, '->', new_pw)  # 原密码输入错误或者原密码和预期修改成功的密码，直接报错，因为用户给的是错误的密码
        try:
            self.bp.find_element( '//*[@name="username1"]')
            return True
        except:
            return False

    def clean_wan(self):
        self.to_wan()
        self.onu_web.in_mainFrame()
        wan_num = len(self.bp.find_elements( wan_dic['wan_num']))
        print2(u'当前wan连接数为:', str(wan_num - 1))
        for i in range(wan_num):
            if len(self.bp.find_elements( wan_dic['wan_num'])) == 1:
                print2(u'wan已清空')
                break
            else:
                print2(u'删除wan')
                try:
                    self.bp.click( '//*[@id="form"]/div[5]/input[2]')  # 在dac中，默认显示当前的连接
                except:
                    self.bp.click( '//input[contains(@onclick,"rm")]')
                print2('sleep 10s')
                time.sleep(10)
        wan_num = len(self.bp.find_elements( wan_dic['wan_num']))
        if wan_num != 1:
            print2(u'删除wan失败，仍有%s条' % (wan_num - 1))

    def config_voip_setting(self, ip='192.168.6.250', vo_num='11111111', port='5060', vo_num2='22222222'):
        self._to_Application()
        cont = self.bp.get_text( '//a[@onclick="on_menu(8);"]')
        if 'voip' in cont.lower() or '语音' in cont.lower():  # 适应v2801rgw2.2，没有语音目录的情况
            self.bp.click( '//a[@onclick="on_menu(8);"]')  # 进入voip二级页面，voip基础设置
            time.sleep(0.5)
            self.onu_web.in_mainFrame()
            self.bp.select_by_index( '//select[@name="servertype"]', '1')  # dac中0是IMS SIP，1是Soft Switch SIP
            self.bp.clear_and_input( '//input[@name="register_addr"]', ip)  # 主SIP注册地址
            self.bp.clear_and_input( '//input[@name="register_port"]', port)
            self.bp.clear_and_input( '//input[@name="backupreg_addr"]', ip)  # 备用SIP注册地址
            self.bp.clear_and_input( '//input[@name="backupreg_port"]', port)
            self.bp.clear_and_input( '//input[@name="proxy0_addr"]', ip)  # 首选 SIP 代理，代理地址
            self.bp.clear_and_input( '//input[@name="proxy0_port"]', port)
            self.bp.clear_and_input( '//input[@name="proxy0_obAddr"]', ip)  # 外发 代理 地址
            self.bp.clear_and_input( '//input[@name="proxy0_obPort"]', port)
            self.bp.clear_and_input( '//input[@name="proxy0_domain_name"]', ip)  # SIP 域名SIP Domain:
            self.bp.clear_and_input( '//input[@name="proxy1_addr"]', ip)  # 备用 SIP 代理,代理地址:
            self.bp.clear_and_input( '//input[@name="proxy1_port"]', port)
            try:
                self.bp.find_element( '//input[@name="port1_account_enable" and @checked]')
            except:
                ele = self.bp.find_element( '//input[@name="port1_account_enable"]')
                self.bp.click_action_ele(ele)  # 允许用户使用账号
            self.bp.clear_and_input( '//input[@name="port1_number"]', vo_num)
            self.bp.clear_and_input( '//input[@name="port1_login_id"]', vo_num)
            self.bp.clear_and_input( '//input[@name="port1_password"]', vo_num)
            self.bp.click( '//*[@onclick="on_submit()"]')
            time.sleep(2)
        else:
            raise Exception('当前onu web的Application目录下不存在Voip目录。')

    def create_voip_wan(self, vlan=0, v_mode='v4'):
        # 在voip基础配置和获取voip状态中加了v2801的报错信息了，这里暂时不加
        self._wan_route(v_mode, 'voip')
        try:
            self.bp.click( '//input[@id="ipmode" and @value="0"]')  # dhcp获取ip
        except:
            raise Exception('choose dhcp wan Fail')
        self._wan_apply(vlan, service_mode='VOIP')

    def create_pppoe_wan(self, usr, psw, vlan=0, v_mode='v4'):
        self._wan_route(v_mode, 'pppoe')
        try:
            self.bp.click( '//input[@id="ipmode" and @value="2"]')  # pppoe获取ip
        except:
            raise Exception('choose pppoe wan Fail')
        self.bp.input(name, 'pppUsername', usr)
        self.bp.input(name, 'pppPassword', psw)
        self._wan_apply(vlan)

    def create_static_wan(self, ip, gw, vlan=0, mask='255.255.255.0', v_mode='v4'):
        self._wan_route(v_mode, 'static')
        try:
            self.bp.click( '//input[@id="ipmode" and @value="1"]')  # 选择static模式
        except:
            raise Exception('choose static wan Fail')
        self.bp.clear_and_input(name, 'ipAddr', ip)
        self.bp.clear_and_input(
                                '//input[contains(@name,"mask") or contains(@name, "Mask") or contains(@id, "mask") or contains(@id,"Mask")]',
                                mask)
        self.bp.clear_and_input(name, 'remoteIpAddr', gw)
        self.bp.clear_and_input(name, 'v4dns1', '8.8.8.8')
        self.bp.clear_and_input(name, 'v4dns2', '114.114.114.114')
        if '6' in v_mode:
            try:
                self.bp.select_by_value( '//select[@id="AddrMode"]', '2')
            except:
                print2('select addmode fail')
                pass
            # self.bp.select_by_text( '//*[@id="IpProtocolType"]', 'IPv4/IPv6')
            try:
                self.bp.clear_and_input(name, 'Ipv6Addr', '81::2')
                self.bp.clear_and_input(name, 'Ipv6PrefixLen', '64')
                self.bp.clear_and_input(name, 'Ipv6Gateway', '81::1')
            except Exception as e:
                raise Exception(u'手动输入ipv6地址失败%s' % e)
        self._wan_apply(vlan)

    def create_dhcp_wan(self, vlan=0, v_mode='v4'):
        self._wan_route(v_mode, 'dhcp')
        self.bp.click( '//input[@id="ipmode" and @value="0"]')  # dhcp获取ip
        self._wan_apply(vlan)

    def create_bridge_wan(self, vlan=0, v_mode='v4'):
        self._wan_route(v_mode, 'bridge', 'Bridge')
        eles = self.bp.find_elements( '//*[@id="tbbind"]//tr[2]/td/input[@name="chkpt"]')
        if len(eles) == 0:
            eles = self.bp.find_elements( '//td[contains(text(),"_")]/input[@type="checkbox" and @name="chkpt"]')
        for ele in eles:
            if not ele.is_selected():
                self.bp.click_action_ele(ele)
        self._wan_apply(vlan, service_mode='Other')

    def _wan_route(self, v_mode, cont='', mode='Route'):
        '''选择新增连接，路由模式，ip模式'''
        self.to_wan()
        self.onu_web.in_mainFrame()
        try:
            self.bp.select_by_value( '//select[@id="lkname"]', 'new')  # 选择新增wan连接
        except:
            raise Exception(cont + ' ' + v_mode + '点击wan连接，选择新增wan连接失败')
        self.bp.select_by_text( '//select[@id="lkmode"]', mode)
        if '6' not in v_mode:
            self.bp.select_by_value( '//*[@id="IpProtocolType"]', '1')
        else:
            self.bp.select_by_value( '//*[@id="IpProtocolType"]', '3')  # 选择ipv4/ipv6

    def _wan_apply(self, vlan, service_mode='INTERNET'):
        '''选择允许vlan，输入vlan，选择internet模式，提交并验证提交成功'''
        if vlan != '0':
            try:
                self.bp.find_element( '//input[@name="vid" and @disabled]')  # 如果已经点了允许vlan就不用再点
            except:
                pass
            else:
                self.bp.wait(0.1)
                self.bp.click( '//*[@name="vlan"]')
            self.bp.clear_and_input( '//input[@name="vid"]', vlan)
        self.bp.select_by_text( '//*[@id="applicationtype"]', service_mode)
        self.bp.click( '//input[contains(@onclick,"sv") and @type="button"]')  # 确认按钮
        try:
            for i in range(10):
                wan_name = self.bp.get_text(id, 'lkname')
                if service_mode[:2].lower() in wan_name.lower():
                    print2(u'已创建连接%s' % wan_name)
                    break
                else:
                    self.bp.wait(1)
        except:
            cont = self.bp.get_text( '//h4')  # 已经存在同样的wan连接会报错
            raise Exception(cont, service_mode)

    def modify_telnet_lan(self):
        '''防火墙设置为低，允许lan口telnet'''
        self._to_Security()
        try:
            self.bp.click( '//a[@onclick="on_menu(4);"]')  # 防火墙设置为低
            self.onu_web.in_mainFrame()
            self.bp.select_by_value( '//select[@name="filterLevel"]', '0')
            self.bp.click( '//input[@name="apply"]')
            self.onu_web.in_topFrame()
            self.bp.click( '//a[@onclick="on_menu(8);"]')  # 进入修改端口控制页面，允许telnet lan
            self.onu_web.in_leftFrame()
            self.bp.click( '//a[@href="rmtacc.asp"]/span')
            self.onu_web.in_mainFrame()
            if not self.bp.get_checkbox_status( '//input[@name="l_telnet"]'):
                self.bp.click( '//input[@name="l_telnet"]')
                self.bp.click( '//input[@name="set"]')
            print2(u'修改防火墙为低，允许onu lan侧telnet')
        except Exception as e:
            err_path = self.bp.screenshot_img()
            print2(e)
            raise Exception('%s,截图路径:%s' % ('修改onu lan侧telnet失败', err_path))

    def check_voip_exist(self):
        # 判断有没有voip功能，因为dac和rw升级成功的页面显示不同，用来判断
        self.to_status()
        cont = self.bp.get_text( '//a[@onclick="on_menu(8);"]')
        if 'voip' in cont.lower() or '语音' in cont.lower():  # 适应v2801rgw2.2，没有语音目录的情况
            return True  # dac
        else:
            return False  # v2801rgw2.2

    def get_onu_wan_num(self):
        self.to_wan()
        self.onu_web.in_mainFrame()
        wan_num = len(self.bp.find_elements( wan_dic['wan_num']))
        return wan_num - 1

    def get_onu_wan_type(self):
        num = self.get_onu_wan_num()
        l1 = []
        if num > 0:
            for i in range(num):
                self.bp.select_by_value( '//select[@id="lkname"]', str(i))  # 选择wan连接
                if self.bp.get_select_text( '//select[@id="lkmode"]') == 'Bridge':
                    l1.append('bridge')
                else:
                    if self.bp.get_checkbox_status( '//input[@id="ipmode" and @value="0"]'):  # dhcp获取ip
                        l1.append('dhcp')
                    elif self.bp.get_checkbox_status( '//input[@id="ipmode" and @value="2"]'):  # pppoe获取ip
                        l1.append('pppoe')
                    elif self.bp.get_checkbox_status( '//input[@id="ipmode" and @value="1"]'):  # 选择static模式
                        l1.append('static')
        print2('wan连接数量为', num)
        return l1

    # ------------------------------------------------------------------------------------------------------------------------------------------------------####
    def _set_loc_dic(self, loc_dic):
        '''输入定位表达式的字典'''
        self.loc_dic = loc_dic

    def _get_cont_l(self, key_list, loc_dic='', add_sym=''):
        if loc_dic == '':
            loc_dic = self.loc_dic
        dic = {}
        for key in key_list:
            # print2('ddfdsffa2g1a32g1', key)
            try:
                dic[key] = self.bp.get_select_text( add_sym + loc_dic[key]).strip().lower()
                # print2('3656', key, dic[key])
            except:
                try:
                    if key in ['username', 'password', 'service_name']:
                        # print2('key',key,add_sym + loc_dic[key])
                        dic[key] = self.bp.get_text( add_sym + loc_dic[key]).strip()
                        print2(dic[key])
                    else:
                        dic[key] = self.bp.get_text( add_sym + loc_dic[key]).strip().lower()
                        # print2('2356', key, dic[key])
                    if dic[key] == '':
                        dic[key] = self.bp.get_attribute( add_sym + loc_dic[key], 'value')
                        # print2('123456', key,dic[key])
                except Exception as e:
                    # print2(e)
                    pass
        return dic

    def _get_checkbox_l(self, key_list, loc_dic='', add_sym=''):
        if loc_dic == '':
            loc_dic = self.loc_dic
        dic = {}
        for k in key_list:
            try:
                if self.bp.get_checkbox_status( add_sym + loc_dic[k]):
                    dic[k] = '1'
                else:
                    dic[k] = '0'
            except Exception as e:
                # print2(e)
                pass
        return dic

    def get_wan_all_mess(self, allow0=False, **kwargs):
        '''allow0为True时，允许读出为空。olt_mode=gpon/epon时，判断ssid1/ssid5相反'''
        import copy
        self._set_loc_dic(wan_dic)
        num = self.get_onu_wan_num()
        print2('onu有%s条wan' % num)
        if not allow0:
            if num <= 0:
                for i in range(10):  # 有很大概率第一次读不出来
                    print2('get_wan_all_mess num 0 ,try again')
                    num = self.get_onu_wan_num()
                    time.sleep(1)
                    if num > 0:
                        print2('wan条数有++++', num)
                        break
                if num <= 0:
                    raise Exception('下发wan后，olt回显wan条数不为0，但onu显示wan条数为0，请检查')
        l = []
        d = {}
        self.add_sym = '//table[not(contains(@style, "display: none"))]'
        if num > 0:
            for i in range(num):
                dic1 = copy.copy(d)   #记录获取到的值
                self.bp.click(id, 'lkname')  # 点击wan输入框
                self.bp.click( '//*[@id="lkname"]//option[@value="%s"]' % i)  # 选择wan连接
                if self.bp.get_checkbox_status( wan_dic['conn_mode'] % 0):
                    dic1['conn_mode'] = 'dhcp'
                elif self.bp.get_checkbox_status( wan_dic['conn_mode'] % 2):
                    dic1['conn_mode'] = 'pppoe'
                elif self.bp.get_checkbox_status( wan_dic['conn_mode'] % 1):
                    dic1['conn_mode'] = 'static'
                elif self.bp.get_checkbox_status( wan_dic('static_ipv6')):   #ipv6时是这个定位
                    dic1['conn_mode'] = 'static'
                else:
                    raise Exception('onu web获取wan连接模式(dhcp/pppoe/static)失败')
                l1 = ['wan_name', 'mode', 'ip_version', 'enable_nat', 'enable_vlan', 'vlan_id',
                      'vlan_cos', 'mtu', 'manaul_dns', 'username', 'password', 'service_name', 'ppp_type',
                      'ip_address',
                      'subnet_mask', 'default_gateway', 'primary_dns', 'standby_dns', 'service_mode',
                      'disable_lan_dhcp', 'global_ipv6_mode', 'ipv6_ip_address', 'ipv6_prefix_length',
                      'ipv6_default_gateway', 'manaul_dnsv6', 'primary_dnsv6',
                      'standby_dnsv6']  # enable_vlan\manaul_dns在里面是为了占位，bind_port是列表，会报错，不放在里面。
                dic1.update(self._get_cont_l(l1, add_sym=self.add_sym))
                l2 = ['enable_vlan', 'manaul_dns','dhcp_enabled_prefix_proxy']
                # if dic1['service_mode'] == 'internet' and 'ipv4' in dic1['ip_version']:
                if 'enable_nat' in dic1:
                    l2.append('enable_nat')
                dic1.update(self._get_checkbox_l(l2, add_sym=self.add_sym))
                if 'manaul_dns' in dic1:  # 因为下发的时候是根据olt上的来判定的，和onu上的相反，这里获取的时候需要做一下处理
                    if dic1['manaul_dns'] == '1':
                        dic1['manaul_dns'] = '0'
                    elif dic1['manaul_dns'] == '0':
                        dic1['manaul_dns'] = '1'
                if 'manaul_dnsv6' in dic1:
                    if dic1['manaul_dnsv6'] == '1':
                        dic1['manaul_dnsv6'] = '0'
                    elif dic1['manaul_dnsv6'] == '0':
                        dic1['manaul_dnsv6'] = '1'
                # print2('bind_port123123', self.bp.find_elements( wan_dic['bind_port'][0]))
                if len(self.bp.find_elements( wan_dic['bind_port'][0])) > 0:  # 判断是否有端口
                    lan = '//table[@id="tbbind" and not(contains(@style, "display: none"))]/*/tr[2]/td/input'
                    ssid1 = '//table[@id="tbbind" and not(contains(@style, "display: none"))]/*/tr[3]/td/input'
                    ssid5 = '//table[@id="tbbind" and not(contains(@style, "display: none"))]/*/tr[4]/td/input'
                    lan_eles = self.bp.find_elements( lan)
                    # print2('lan_eles', lan_eles)
                    t_l = []
                    for j in range(len(lan_eles)):  # 加选中的lan口
                        if lan_eles[j].is_selected():
                            t_l.append('lan%s' % (j + 1))
                    if self.bp.checkbox_0_1( ssid1) == '1':
                        # 因为在私有测试中，gpon/epon下发ssid1/2.4G-1(即下发值同为ssid1)时，
                        # onu web上对应的值分别为ssid-5g/ssid5-2.4G，所以需要判断是gpon还是epon，
                        # epon时返回值ssid5和ssid1要互换
                        a = 'ssid5' if kwargs.get('olt_mode','') == 'epon' else 'ssid1'
                        t_l.append(a)
                    if self.bp.checkbox_0_1( ssid5) == '1':
                        a = 'ssid1' if kwargs.get('olt_mode','') == 'epon' else 'ssid5'
                        t_l.append(a)
                    if kwargs.get('olt_mode','') == 'epon' and 'ssid1' in t_l and 'ssid5' in t_l:
                        a1 = t_l.index('ssid5')
                        a2 = t_l.index('ssid1')
                        b = t_l[a1];t_l[a1] = t_l[a2];t_l[a2] = b
                    # print2('dic1.get(bind_port', dic1.get('bind_port', ''))
                    if t_l == []:
                        dic1['bind_port'] = ['']  # 没有选中也要返回结果
                    else:
                        dic1['bind_port'] = t_l
                else:
                    dic1['bind_port'] = ['']
                l.append(dic1)
        self.onu_web.check_wan_data(l, mode=__class__.__name__)
        return l

    def get_dhcp_server(self):
        self.to_lan()
        self._set_loc_dic(dhcpServer_dic)
        dic = self._get_cont_l(['lan_ip_address', 'lan_subnet_mask'])
        dic['dhcp_server'] = self.bp.checkbox_0_1( dhcpServer_dic['dhcp_server'] % 1)
        if dic['dhcp_server'] == '1':
            dic.update(self._get_cont_l(['beginning_ip', 'ending_ip', 'lease_time']))
            self.bp.select_by_text( dhcpServer_dic['dns_mode'], 'Static')
            dic.update(self._get_cont_l(['master_dns', 'slave_dns']))
            # 'gateway' #抓包获取
            dic['lease_time'] = rep_dhcpValue_dic.get(dic['lease_time'], dic['lease_time'])
        self.onu_web.check_dhcp_server(dic, mode=__class__.__name__)
        return dic

    def logout_web(self):
        self.onu_web.in_topFrame()
        self.bp.click( '//*[@value="Logout"]')
        print2('退出onu web登录状态')

    def getSip(self):
        self.to_voip_basic()
        self._set_loc_dic(voip_basic_dic)
        no_get = ['account_active', 'user_num', 'user_account', 'user_pw', 'heartbeat_switch', 'heartbeat_cycle',
                  'heartbeat_count']
        dic = self._get_cont_l([k for k in voip_basic_dic.keys() if k not in no_get])
        self.to_voip_advance()
        a_l = ['sip_local_port', 'heartbeat_switch', 'heartbeat_cycle']  # 'heartbeat_count'
        dic.update(self._get_cont_l(a_l, voip_advance_dic))
        dic['heartbeat_switch'] = rep_sipValue_dic.get(dic['heartbeat_switch'], dic['heartbeat_switch'])
        self.onu_web.check_sip(dic, mode=__class__.__name__)
        return dic

    def getPots(self, pots_num=''):
        '''这里获取的值是根据olt的pots目录来分的'''
        self.to_voip_basic()
        if pots_num == '':
            pots_num = len(self.bp.find_elements( voip_basic_dic['pots_num']))
            if pots_num == 0:
                raise Exception('通过voip_basic_page页面获取pots数量为0。')
        dic0 = {}
        for i in range(1, int(pots_num) + 1):
            i = str(i)
            dic1 = {}
            add_l = ['user_num', 'user_account', 'user_pw']
            # print2(voip_basic_dic['account_active'] % i)
            print2(self.bp.get_checkbox_status( voip_basic_dic['account_active'] % i))
            if self.bp.get_checkbox_status( voip_basic_dic['account_active'] % i):
                dic1['account_active' + i] = '1'
            else:
                dic1['account_active' + i] = '0'
            for j in range(len(add_l)):
                dic1[add_l[j] + i] = voip_basic_dic[add_l[j]] % i
                add_l[j] = add_l[j] + i
            # if dic1['account_active' + i] == '1':
            print2('dic1.keys()', dic1.keys())
            dic1.update(self._get_cont_l(add_l, dic1))
            dic2 = copy.copy(dic1)
            dic0.update(dic2)
        self.onu_web.check_pots(dic0, mode=__class__.__name__,pots_num=pots_num)
        return dic0

    def getPots_advance(self):
        self.to_voip_advance()
        dic = self._get_cont_l(['input_gain', 'output_gain', 'dtmf_mode'], voip_advance_dic)
        dic['vad'] = self.bp.checkbox_0_1( voip_advance_dic['vad'])
        dic['echo_cancel'] = self.bp.checkbox_0_1( voip_advance_dic['echo_cancel'])
        d = {'inband': 'transparent', 'sip info': 'outband', }
        dic['dtmf_mode'] = d.get(dic['dtmf_mode'], dic['dtmf_mode'])
        self.onu_web.check_pots_adv(dic, mode=__class__.__name__)
        return dic

    def getOnuVer(self):
        '''返回列表，索引一是软件版本号，索引二是硬件版本号'''
        soft = self.get_soft_ver().lower().strip()
        print2(u'onu_web软件版本号：' + soft)
        hard = self.bp.get_text( device_info_dic['hardware_version']).lower().strip()
        print2(u'onu_web硬件版本号：' + hard)
        return [soft, hard]

    def getFirewall(self):
        self.to_firewall()
        dic = {}
        dic['firewall_level'] = self.bp.get_select_text( firewall_dic['firewall_level']).lower()
        rep = {'高': 'high', '低': 'low'}
        dic['firewall_level'] = rep.get(dic['firewall_level'], dic['firewall_level'])
        # dic['attcak_pro'] = self.bp.checkbox_0_1( firewall_dic['attcak_pro'])
        return dic

    def _getLoginPrivilege(self):
        self.to_common_filtering()
        page_l = ['telnet', 'ftp', 'http', 'https', 'ssh', 'tftp', 'ping']
        dic = {}
        for a in page_l:
            try:
                a1 = a
                if a == 'http':
                    a1 = 'web'
                elif a == 'ping':
                    a1 = 'icmp'
                dic['lan_' + a] = self.bp.checkbox_0_1(name, 'l_' + a1)
                dic['wan_' + a] = self.bp.checkbox_0_1(name, 'w_' + a1)
                dic[a + '_port'] = self.bp.get_cont(name, "w_%s_port" % a1)
                dic[a + '_remote_host'] = self.bp.get_cont(name, "w_%s_ip" % a1)
            except Exception as e:
                # print2(e)
                pass
        return dic

    def getLoginPrivilege(self):
        dic = self._getLoginPrivilege()
        if len(dic) == 0:
            print2('获取onu acl规则失败，重复一次')
            return self._getLoginPrivilege()
        return dic

    def remove_logout(self):
        pass


# if __name__ == '__main__':
#     from selenium import webdriver
#     from base_page import base_page
#     from selenium.common.exceptions import UnexpectedAlertPresentException
#     options = webdriver.ChromeOptions()
#     options.add_argument('lang=en_US')
#     # options.add_argument('--headless')  # 后台运行
#     options.add_argument('--ignore-certificate-errors')  # 忽略证书告警
#     options.add_argument('--disable-dev-shm-usage')
#     # # 下面四行供调试时使用
    # path = r'D:\auto_chrome1'
    # options.add_argument("--remote-debugging-port=9223")
    # options.add_argument(r"--user-data-dir={}".format(path))

    # options.add_experimental_option("debuggerAddress", "127.0.0.1:9223")
    # print2('ddf')
    # DRIVER_PATH = r'..\..\chromedriver.exe'
    # driver = webdriver.Chrome(executable_path=DRIVER_PATH, options=options)
    # print2('d11df')
    # bp = base_page(driver)
    # onu_web = base_method(driver)
    # tt=HG32xDAC(driver,bp)
    # tt.login('admin','admin123')
    # tt.set_encrypt('WPA2 Mixed','5')
    # tt.set_channelWidth('20MHz','5')
    # tt.set_channelNumber('4')
    # print2(tt.get_wifi_pro('5'))

