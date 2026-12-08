#coding=utf-8
import sys
import time
import platform
import pywifi
from pywifi import const
from wifi_xml import *
from mylib import *


class oper_wifi():
    def __init__(self):
        self.stop_tag = False

    def set_nic(self, nic_name=''):
        self.nic_name = nic_name
        wifi = pywifi.PyWiFi()
        self.iface = None
        s = time.time()
        while time.time() - s < 15:
            ifs = wifi.interfaces()
            print2('ifs', nic_name, ifs)
            for i in ifs:
                if i._raw_obj['name'] == nic_name:
                    self.iface = i
                    print2(f'获取{nic_name}网卡wifi信息成功')
                    return
                else:
                    time.sleep(1)
        if not self.iface:
            raise Exception(f'获取不到{nic_name}网卡wifi信息')



    @err_print
    def get_wifi_power(self, ssid, *args, **kwargs):
        connected = self.get_wifi_power_connected(ssid)
        if connected[0]:
            return connected[0], connected[1], connected[2]
        print2(f'{self.iface._raw_obj["name"]}扫描无线网络')
        self.iface.scan()  # 扫描无线网络
        scan_results = self.iface.scan_results()  # 获取扫描结果
        if kwargs.get('pr',''):
            print2('scan_results',[result.ssid for result in scan_results])

        for result in scan_results:  # 遍历扫描结果，输出无线网络的信号强度
            # print2(f'WiFi名称: {result.ssid}, 信号强度: {result.signal}， akm: {result.akm}')
            if result.ssid == ssid:
                print2(f'WiFi名称: {result.ssid}, 信号强度: {result.signal}， akm: {result.akm}')
                return True, result.signal, result.akm[0]
            if kwargs.get('inc',''):
                if ssid in result.ssid:
                    print2(f'找到了包含{result.ssid}')
                    print2(f'WiFi名称: {result.ssid}, 信号强度: {result.signal}')
                    return True, result.signal, result.akm[0]
        return False, ''  # 获取不到，可能信号太弱

    def get_wifi_power_connected(self, ssid, *args, **kwargs):
        """已连接到目标 SSID 时，用 wlanapi 取 RSSI，不触发扫描。"""
        from wifi_rssi_util import query_connected_rssi_dbm, ssid_matches
        current = self.get_wifi_conn_name()
        if not ssid_matches(current, ssid):
            return False, None, '', ''
        ok, rssi, source = query_connected_rssi_dbm(getattr(self, 'nic_name', '') or '')
        if not ok:
            return False, None, '', ''
        bssid = ''
        try:
            mac = self.get_wifi_mac()
            if mac and '未' not in str(mac) and '未找到' not in str(mac):
                bssid = mac
        except Exception:
            bssid = ''
        print2(f'已连接 {current}，wlanapi RSSI={rssi} dBm ({source})，跳过扫描')
        return True, rssi, '', bssid

    def get_wifi_power_with_retry(self, ssid, max_retries=5, retry_delay=1, *args, **kwargs):
        """优先无已连接 wlanapi；未连接或失败时才 pywifi 扫描。"""
        allow_scan = kwargs.get('allow_scan', True)
        connected = self.get_wifi_power_connected(ssid)
        if connected[0]:
            return connected
        if not allow_scan:
            print2(f'未连接 {ssid} 且禁止扫描，跳过功率获取')
            return False, None, ''
        for retry in range(max_retries):
            if self.stop_tag:
                return False
            print2(f'第{retry + 1}次尝试扫描无线网络...')

            try:
                print2(f'{self.iface._raw_obj["name"]}扫描无线网络')
                self.iface.scan()  # 扫描无线网络

                # 增加扫描等待时间
                time.sleep(2)  # 等待扫描完成

                scan_results = self.iface.scan_results()  # 获取扫描结果

                if kwargs.get('pr', ''):
                    print2('scan_results', [result.ssid for result in scan_results])

                for result in scan_results:  # 遍历扫描结果
                    if result.ssid == ssid:
                        print2(f'WiFi名称: {result.ssid}, 信号强度: {result.signal} dBm, mac: {result.bssid}, akm: {result.akm}')
                        return True, result.signal, result.akm[0] if result.akm else '',result.bssid

                    if kwargs.get('inc', ''):
                        if ssid in result.ssid:
                            print2(f'找到了包含{result.ssid}')
                            print2(f'WiFi名称: {result.ssid}, 信号强度: {result.signal} dBm，mac: {result.bssid},')
                            return True, result.signal, result.akm[0] if result.akm else '',result.bssid

                # 如果没找到，可能是扫描还没包含当前网络，等待后重试
                if retry < max_retries - 1:
                    print2(f'未找到{ssid}，等待{retry_delay}秒后重试...')
                    time.sleep(retry_delay)

            except Exception as e:
                print2(f'扫描出错: {e}')
                if retry < max_retries - 1:
                    time.sleep(retry_delay)

        print2(f'扫描{max_retries}次仍未找到{ssid}')
        return False, None, ''

    def delete_wifi_profile(self,ssid):
        print2('netsh wlan delete profile "%s"' % ssid)
        rs = send_cmd('netsh wlan delete profile "%s"' % ssid)  # 首次连接wifi时使用，防止旧的模板影响运行，导致远程超时错误
        return rs

    def connect_wifi_wpa3(self, xml_name, ssid, psw, interface):
        print2('xml_name:', xml_name)
        rs = wifi_cmd(xml_name, ssid, psw, interface)
        print2("'成功' in rs or 'success' in rs",'成功' in rs or 'success' in rs)
        if '成功' in rs or 'success' in rs:
            return True
        return False


    # def connect_wifi(self, ssid, psw, encry, *args, **kwargs):
    #     print2(f'尝试连接以下wifi')
    #     print2('ssid:', ssid, 'psw:', psw, 'encry:', encry)
    #     a = self.get_wifi_power_with_retry(ssid)
    #     print2('a',a)
    #     if not a[0]:
    #         print2('电脑检索不到%s, 连接失败' % ssid)
    #         return False, 'Connection failed'
    #     profile = pywifi.Profile()
    #     profile.ssid = ssid
    #     profile.auth = const.AUTH_ALG_OPEN
    #     if not psw or a[2] == 0:
    #         profile.akm.append(const.AKM_TYPE_NONE)
    #     else:
    #         if a[2] == 2:  #TKIP
    #             profile.cipher = const.CIPHER_TYPE_TKIP
    #         else:  #4 AES
    #             profile.cipher = const.CIPHER_TYPE_CCMP
    #         if 'wpa2' in encry.lower():
    #             print2('wpa2', a[2])
    #             profile.akm.append(const.AKM_TYPE_WPA2PSK)
    #         else:
    #             print2('wpa')
    #             profile.akm.append(const.AKM_TYPE_WPAPSK)
    #     profile.key = psw
    #     self.iface.remove_all_network_profiles()
    #     tmp_profile = self.iface.add_network_profile(profile)
    #     # print2(tmp_profile)
    #     self.iface.connect(tmp_profile)
    #     # time.sleep(5)
    import subprocess
    import platform

    def _set_wifi_auto_connect_system(self, ssid, auto_connect=True):
        """
        使用系统命令设置WiFi自动连接
        """
        system = platform.system()

        try:
            if system == "Windows":
                # Windows系统
                if auto_connect:
                    cmd = f'netsh wlan set profileparameter name="{ssid}" connectionmode=auto'
                else:
                    cmd = f'netsh wlan set profileparameter name="{ssid}" connectionmode=manual'

                # 修改这里：使用 stdout 和 stderr 参数替代 capture_output
                result = subprocess.run(cmd, shell=True,
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE,
                                         timeout=10)

                if result.returncode == 0:
                    print2(f"Windows: 成功设置 {ssid} 自动连接: {auto_connect}")
                    return True
                else:
                    print2(f"Windows: 设置失败: {result.stderr}")
                    return False

            elif system == "Darwin":  # macOS
                # 首先获取网络服务名称
                cmd_get_service = 'networksetup -listallnetworkservices'
                result = subprocess.run(cmd_get_service, shell=True,
                                        stdout=subprocess.PIPE,
                                        stderr=subprocess.PIPE,
                                        text=True, timeout=10)

                if result.returncode != 0:
                    print2(f"macOS: 获取网络服务失败: {result.stderr}")
                    return False

                if "Wi-Fi" in result.stdout or "AirPort" in result.stdout:
                    # 查找 Wi-Fi 服务名称
                    lines = result.stdout.split('\n')
                    service_name = None
                    for line in lines:
                        if "Wi-Fi" in line:
                            service_name = line.strip()
                            break
                        elif "AirPort" in line:
                            service_name = line.strip()
                            break

                    if not service_name:
                        print2("macOS: 未找到 Wi-Fi 或 AirPort 服务")
                        return False

                    if auto_connect:
                        # 添加到首选网络（macOS会自动尝试连接）
                        cmd = f'networksetup -addpreferredwirelessnetworkatindex {service_name} "{ssid}" 0 WPA2 "{psw}"'
                        # 注意：需要密码，这里假设你能获取到密码
                        # 如果没有密码，可能需要其他处理方式
                    else:
                        # 移除首选网络设置
                        cmd = f'networksetup -removepreferredwirelessnetwork {service_name} "{ssid}"'

                    result = subprocess.run(cmd, shell=True,
                                            stdout=subprocess.PIPE,
                                            stderr=subprocess.PIPE,
                                            text=True, timeout=10)

                    if result.returncode == 0:
                        print2(f"macOS: 成功设置 {ssid} 自动连接: {auto_connect}")
                        return True
                    else:
                        print2(f"macOS: 设置失败: {result.stderr}")
                        return False
                else:
                    print2("macOS: 系统中未找到 Wi-Fi 或 AirPort 服务")
                    return False

            elif system == "Linux":
                # Linux系统（假设使用NetworkManager）
                # 注意：这需要NetworkManager和nmcli
                try:
                    # 先检查nmcli是否存在
                    check_cmd = 'which nmcli'
                    check_result = subprocess.run(check_cmd, shell=True,
                                                  stdout=subprocess.PIPE,
                                                  stderr=subprocess.PIPE,
                                                  text=True)

                    if check_result.returncode != 0:
                        print2("Linux: nmcli 不存在，无法设置自动连接")
                        return False

                    if auto_connect:
                        cmd = f'nmcli connection modify "{ssid}" connection.autoconnect yes'
                    else:
                        cmd = f'nmcli connection modify "{ssid}" connection.autoconnect no'

                    result = subprocess.run(cmd, shell=True,
                                            stdout=subprocess.PIPE,
                                            stderr=subprocess.PIPE,
                                            text=True, timeout=10)

                    if result.returncode == 0:
                        print2(f"Linux: 成功设置 {ssid} 自动连接: {auto_connect}")
                        return True
                    else:
                        print2(f"Linux: 设置失败: {result.stderr}")
                        return False
                except Exception as e:
                    print2(f"Linux: 设置自动连接出错: {e}")
                    return False

        except subprocess.TimeoutExpired:
            print2(f"{system}: 命令执行超时")
            return False
        except Exception as e:
            print2(f"设置系统自动连接时出错: {e}")
            return False

        return False

    def connect_wifi(self, ssid, psw, encry, auto_connect=True, *args, **kwargs):
        print2(f'尝试连接以下wifi')
        print2('ssid:', ssid, 'psw:', psw, 'encry:', encry)
        a = self.get_wifi_power_with_retry(ssid)
        print2('a', a)
        if not a[0]:
            print2('电脑检索不到%s, 连接失败' % ssid)
            return False, 'Connection failed'

        profile = pywifi.Profile()
        profile.ssid = ssid
        profile.auth = const.AUTH_ALG_OPEN

        # 设置自动连接
        # 方式1：通过 profile.automatic 属性（某些版本支持）
        try:
            if hasattr(profile, 'automatic'):
                profile.automatic = auto_connect
        except:
            pass

        # 方式2：通过 profile.bssid 设置为空字符串，pywifi会自动连接信号最好的AP
        try:
            if hasattr(profile, 'bssid') and auto_connect:
                profile.bssid = ''  # 空字符串表示自动选择
        except:
            pass

        # 方式3：使用自动连接属性名称（如果上面不行，试试这个）
        try:
            if hasattr(profile, 'autoconnect'):
                profile.autoconnect = auto_connect
        except:
            pass

        if not psw or a[2] == 0:
            profile.akm.append(const.AKM_TYPE_NONE)
        else:
            if a[2] == 2:  # TKIP
                profile.cipher = const.CIPHER_TYPE_TKIP
            else:  # 4 AES
                profile.cipher = const.CIPHER_TYPE_CCMP
            if 'wpa2' in encry.lower():
                print2('wpa2', a[2])
                profile.akm.append(const.AKM_TYPE_WPA2PSK)
            else:
                print2('wpa')
                profile.akm.append(const.AKM_TYPE_WPAPSK)

        profile.key = psw

        self.iface.remove_all_network_profiles()
        tmp_profile = self.iface.add_network_profile(profile)

        # 打印配置文件信息，查看是否有自动连接属性
        # print2("Profile properties:", dir(profile))

        self._set_wifi_auto_connect_system(ssid)

        self.iface.connect(tmp_profile)

        # 还可以设置接口的自动连接属性
        try:
            if hasattr(self.iface, 'set_autoconnect'):
                self.iface.set_autoconnect(auto_connect)
        except:
            pass

        return True, 'Connection attempted'

    def disconn_wifi(self):
        self.iface.disconnect()

    def get_wifi_conn_status(self, ssid, timeout=30, interval=2):
        start = time.time()
        if not self.iface:
            return False, 'Connection failed'
        a = self.iface.status()
        while a != const.IFACE_CONNECTED and time.time() - start < timeout:
            if self.stop_tag:
                return False, 'Connection failed'
            a = self.iface.status()
            time.sleep(interval)
            print2('未连接，等待%s秒继续获取连接状态，已花费%2.f秒' % (interval, time.time() - start))
        # IFACE_DISCONNECTED = 0
        # IFACE_SCANNING = 1
        # IFACE_INACTIVE = 2
        # IFACE_CONNECTING = 3
        # IFACE_CONNECTED = 4
        if self.iface.status() == const.IFACE_CONNECTED:
            print2('%s Connection successful' % ssid)
            print2('检查时间:', time.time() - start)
            return True, 'Connection successful'
        else:
            print2('%s Connection failed, timeout=%ss' % (ssid, timeout))
            return False, 'Connection failed'

    def get_wifi_conn_name(self):
        # 获取当前连接的WiFi名
        if 'iface' in dir(self):
            if self.iface:
                if self.iface.status() == const.IFACE_CONNECTED:
                    profile = self.iface.network_profiles()[0]
                    connected_wifi_name = profile.ssid
                    print2(f"当前连接的WiFi: {connected_wifi_name}")
                    # return connected_wifi_name
                    return connected_wifi_name
                else:
                    print2("当前未连接WiFi")
                    return None
            else:
                print2("网卡未加载完成")
                return None
        else:
            print2("网卡未加载完成")
            return None

    def get_wifi_conn_mess(self):
        # 获取当前连接的WiFi名
        if self.iface.status() == const.IFACE_CONNECTED:
            profile = self.iface.network_profiles()[0]
            connected_wifi_name = profile.ssid
            for k in dir(profile):
                print2(k,eval(f"profile.{k}"))
            print2(f"当前连接的WiFi: {connected_wifi_name}")
            # return connected_wifi_name
            return connected_wifi_name
        else:
            print2("当前未连接WiFi")
            return None

    @err_print
    def get_wifi_power_mac(self, ssid, bssid):
        self.iface.scan()  # 扫描无线网络
        scan_results = self.iface.scan_results()  # 获取扫描结果
        for result in scan_results:  # 遍历扫描结果，输出无线网络的信号强度
            if result.ssid == ssid:
                print2('scan ',result.ssid, bssid, result.bssid, result)
                if result.bssid == bssid:
                    print2(f'WiFi名称: {result.ssid}, mac {result.bssid}, 信号强度: {result.signal}')
                    return True, result.signal, result.akm[0]
        return False, ''  # 获取不到，可能信号太弱

    def connect_wifi_mac(self, ssid, psw, bssid):
        print2('connect','ssid:', ssid, 'psw:', psw,'bssid',bssid)
        a=self.get_wifi_power_mac(ssid,bssid)
        if not a[0]:
            print2('电脑检索不到%s, 连接失败' % ssid)
            return False, 'Connection failed'
        profile = pywifi.Profile()
        profile.ssid = ssid
        # profile.bssid = bssid
        profile.bssid = '6e:68:a4:40:8e:f6:'
        profile.auth = const.AUTH_ALG_OPEN
        if not psw or a[2] == 0:
            profile.akm.append(const.AKM_TYPE_NONE)
        else:
            if a[2] == 2:  # TKIP
                profile.cipher = const.CIPHER_TYPE_TKIP
            else:  # 4 AES
                profile.cipher = const.CIPHER_TYPE_CCMP
            if 'wpa2' in encry.lower():
                print2('wpa2', a[2])
                profile.akm.append(const.AKM_TYPE_WPA2PSK)
            else:
                print2('wpa')
                profile.akm.append(const.AKM_TYPE_WPAPSK)
        profile.key = psw
        self.iface.remove_all_network_profiles()
        tmp_profile = self.iface.add_network_profile(profile)
        print2(tmp_profile)
        self.iface.connect(tmp_profile)
        # time.sleep(5)

    def get_wifi_mac(self):
        a, err = run_cmd_text('netsh wlan show interfaces')
        if err.strip():
            print2('netsh wlan show interfaces stderr', err)
        # print2(a)
        # rs = a.split('策略允许的 QoS 映射')
        rs = a.split('QoS Map Allowed by Policy')
        for v in rs:
            if 'Description' in v:
                tmp = re.findall('Description\\s*:(.*)', v)[0].strip()
                if tmp == self.nic_name:
                    if 'connected' in v:
                        return re.findall('BSSID\\s*:(.*)', v)[0].strip()
                    else:
                        return '未连接wifi'
        return 'netsh wlan show interfaces 未找到网卡描述'

if __name__ == '__main__':
#     '''(._@!~#$%^*()+:?).DD23ss'''
#     # s = time.time()
    o = oper_wifi()
    # name = 'lyx_robot_wifi55555555'
    # name = 'lyxxlyxxxxx5555'
    name = 'hg70515151515242424'
    # o.delete_wifi_profile(name)
    # o.set_nic('Intel(R) Dual Band Wireless-AC 3168')
    o.set_nic('Intel(R) Wi-Fi 6 AX201 160MHz')
    # print2(o.get_wifi_power(name))
    print2(o.get_wifi_power_with_retry(name))
    o.connect_wifi_wpa3(r'D:\svnyizhi\exeTool\wifi\robot_wifi\Tools\wpa3.xml','hg70515151515242424','12345678','WLAN 2')
    # o.disconn_wifi()
    # time.sleep(2)
#     a=['Open', 'WPA Pre-Shared Key', 'WPA2 Pre-Shared Key', 'WPA/WPA2 Pre-Shared Key', 'WPA3 SAE', 'WPA2/WPA3']
#     for i in range(10):
#         o.connect_wifi(name,'12345678','WPA2 Pre-Shared Key')
#         try:
#             rs = o.get_wifi_conn_status(name)
#             if rs[0]:
#                 break
#         except:
#             pass
#     print2(o.get_wifi_conn_mess())
    # print2(o.get_wifi_conn_name())
    #13216546-FFF-2.4
    #13216546-FFF-53.
    #dslfjlkffffangdf341564
    # '6e:68:a4:40:8c:ee:', '6e:68:a4:40:8e:7e:',
    # bssids=['6e:68:a4:40:8e:f6:']
    # name24 = ['FTTHlyxtesttest2.4']
    # for bssid in bssids:
    #     o.get_wifi_power_mac(name24[0],bssid)
    #     o.connect_wifi_mac(name24[0], '12345678',bssid)
    #     o.get_wifi_conn_status(name24[0])
    #     for i in range(20):
    #         print2(i)
    #         time.sleep(1)

    # for name in name24:
        # # name='fffg1211-3'
        # # print2(o.get_wifi_power(name))
        # if not o.get_wifi_power(name)[0]:
        #     print2(f'搜索不到ssid {name}')

#         y=o.get_wifi_conn_status(name)
#         # if y[0]:
#         #     for i in range(20):
#         #         print2(f'{i} {name} sleep 1')
#         #         time.sleep(1)
#         #     print2(time.time() - s)
#
#     '''0-9、a-z、A-Z、特殊字符（._/@!~#$%^*()+:?）。'''
# #._@!~ff1#$%^*()+:?DDsdf132sdg13s
