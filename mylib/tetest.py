#coding=utf-8
import pywifi
from pywifi import const
import time

index = 0
index_max = 20


class GlWifi:
    def __init__(self, ifname=None):
        self.profile = pywifi.Profile()
        self.wifi = pywifi.PyWiFi()
        interface = self.wifi.interfaces()
        self.max_retry = 10  # 设置最大重连次数
        self.retry_index = 0
        try:
            self.iface = interface[0]  # 默认使用第一张无线网卡
        except:
            print2("无线网卡读取失败，请检查无线网卡")
            self.iface = None
        for i in self.wifi.interfaces():  # 如果用户指定无线网卡，尝试使用用户指定的网卡
            if i.name() == ifname:
                self.iface = i
        try:  # 网卡可能不存在，通过name测试
            self.iface.name()
        except:
            print2("The network adapter could not be found")

    # 获取无线网卡
    def get_interface(self):
        try:
            ifaces = self.wifi.interfaces()[0]  # 获取第一个无线网卡
        except:
            print2("未发现无线网卡")
            return False
        if ifaces.status() in [const.IFACE_CONNECTED, const.IFACE_CONNECTING]:
            print2("无线网卡%s已连接" % ifaces.name())
            return ifaces.name()
        else:
            print2("无线网卡%s未连接" % ifaces.name())
            return False

    # 通过ssid查找周围WIFI，可能会有同名SSID的问题
    def FindSsid(self, ssid: str):
        try:
            self.iface.scan()
        except:
            return None
        time.sleep(2)
        result = self.iface.scan_results()
        for i in result:
            if i.ssid == ssid:
                APconf = i
                return APconf
        return None

    # 通过bssid查找周围WIFI，可以有效避免同名SSID的问题
    def FindBssid(self, bssid: str):
        if not bssid.endswith(":"):  # bssid字符串以冒号结尾，如果没有，则补齐
            bssid = bssid + ":"
        try:
            self.iface.scan()
            time.sleep(5)
        except:
            return None
        time.sleep(2)
        result = self.iface.scan_results()
        print2([i.bssid for i in result])
        for i in result:
            if i.bssid.lower() == bssid.lower():
                APconf = i
                return APconf
        return None

    # 添加一个WiFi配置，cipher和key无法通过扫描得到，需手动填入
    # cipher 支持的值请参考https://github.com/awkman/pywifi/blob/master/pywifi/const.py
    def AddProfile(self, profile, cipher, key):
        try:
            self.profile.id = profile.id
            self.profile.auth = profile.auth[0]
            self.profile.akm = profile.akm
            self.profile.cipher = cipher
            self.profile.ssid = profile.ssid
            self.profile.bssid = profile.bssid
            print2('self.profile.bssid',self.profile.bssid)
            self.profile.key = key
            self.iface.add_network_profile(self.profile)
            return True
        except:
            return False

    # 连接
    # @timeout(40)
    def Connect(self, ssid, pwd):
        global index_max, index
        try:
            self.DisConnect()
            time.sleep(1)
        except:
            pass

        ip_list = self.IfaceNeedDHCP()
        pro = self.FindBssid(ssid)

        # print2("FindBssid ok",pro.__dict__)
        self.AddProfile(pro, const.CIPHER_TYPE_CCMP, pwd)
        print2("setting profile is ok!")
        try:
            print2("连接中..")
            self.iface.connect(self.profile)
            # 40次循环
            for i in range(40):
                if self.iface.status() == const.IFACE_CONNECTED:
                    break
                else:
                    print2("等待连接中", self.iface.status())
                    time.sleep(0.5)
                    continue
            else:
                print2("connect failed")
                return False

            if self.iface.status() == const.IFACE_CONNECTED:
                print2("connect sucess")
                for i in range(10):
                    ip_list_now = self.IfaceNeedDHCP()
                    print2('所有的IP》》》', ip_list_now)
                    wifi_ip = list(set(ip_list_now).difference(set(ip_list)))
                    print2(wifi_ip)
                    print2('读取网卡的IP的结果是', wifi_ip)
                    # if len(ip_list_now[0])==0: # 针对 为空是 [[]] 情况
                    if len(wifi_ip) == 0:  # 针对 为空是 [[]] 情况
                        print2("IP未读取，重新读取中...%s/%s" % (i + 1, 10))
                        time.sleep(1)
                    elif wifi_ip[0][:3] != "192":
                        print2("IP读取失败，重新读取中...%s/%s" % (i + 1, 10), [wifi_ip[0][:3], "192"])
                        time.sleep(1)
                    else:
                        break
                else:
                    print2("wifi的IP读取失败")
                    # ip_list_now=[]
                    wifi_ip = []

                print2(wifi_ip)
                return wifi_ip
            else:
                print2("connect failed")
                return False

        except Exception as e:
            print2("连接报错", e)
            if index < index_max:
                index += 1
                print2("重连中...当前重连次数是:%s" % index)
                time.sleep(0.5)
                self.__init__()  # 重新初始化
                result = self.Connect(ssid, pwd)

                if result != False:
                    return result
            else:
                print2("wifi重连超时")
                index = 0
                return False

    # 断开连接
    def DisConnect(self):
        try:
            self.iface.disconnect()
            return True
        except:
            return False

    # 清除所有缓存
    def RemoveAllProfile(self):
        try:
            self.iface.remove_all_network_profiles()
            return True
        except:
            return False

    # 获取状态
    def Status(self):
        try:
            return self.iface.status()
        except:
            return const.IFACE_INACTIVE

    # 读取所有网卡的 IP地址？？？
    def IfaceNeedDHCP(self):
        import pythoncom, wmi
        pythoncom.CoInitialize()

        nic = wmi.WMI()
        ip_list_before = []
        for interface in nic.Win32_NetworkAdapterConfiguration(IPEnabled=1):
            # tmpdict = {}
            # tmpdict["Description"] = interface.Description   # 网络适配器描述
            # tmpdict["IPAddress"] = interface.IPAddress[0]    # IP地址
            # tmpdict = interface.DNSServerSearchOrder
            # print2("*"*100)
            # print2(tmpdict)
            # tmpdict["IPSubnet"] = interface.IPSubnet[0]      # 子网掩码
            # tmpdict["MAC"] = interface.MACAddress             # 物理mac
            # tmpdict['MTU'] = interface.MTU
            try:
                ip_list_before.append(interface.IPAddress[0])
            except:
                continue
        return ip_list_before

    def get_all_mac(self):
        import pythoncom, wmi
        pythoncom.CoInitialize()
        nic = wmi.WMI()
        tmpdict = {}
        for interface in nic.Win32_NetworkAdapterConfiguration(IPEnabled=1):
            # tmpdict["Description"] = interface.Description   # 网络适配器描述
            tmpdict[interface.MACAddress] = interface.IPAddress[0]  # IP地址
            # tmpdict["IPSubnet"] = interface.IPSubnet[0]      # 子网掩码
            # tmpdict["MAC"] = interface.MACAddress             # 物理mac
            # tmpdict['MTU'] = interface.MTU
        return tmpdict


if __name__ == '__main__':
    app = GlWifi()
    res = app.Connect('6e:68:a4:40:8c:ee:', '12345678')
    print2(res)
