import ctypes, wmi
import winreg
import pythoncom
from wifi_xml import *


def is_admin():
    try:
        return ctypes.windll.shell32.IsUserAnAdmin()
    except:
        return False


def check_admin(func):
    def wrap(*args, **kwargs):
        if not is_admin():
            print2('Access denied. Please run the program as administrator')
            # raise Exception('Access denied. Please run the program as administrator')
        return func(*args, **kwargs)

    return wrap


def delete_process(port):
    '''删除进程'''
    cmd = 'netstat -aon | findstr "[^0-9]%s[^0-9]"' % port
    child = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE,startupinfo=startupinfo)
    outs = child.communicate()
    rr = outs[0].decode('gbk')
    print2(rr, len(rr))
    if len(rr) > 0:
        rr = rr.split('\n')
        del rr[-1]
        for out in rr:
            print2('%s进程数:' % port, out)
            if len(rr) > 0:
                pid = out.split()[-1]
                child = subprocess.Popen('taskkill /f /pid %s' % pid, shell=True, stdout=subprocess.PIPE,startupinfo=startupinfo)
                try:
                    outs = child.communicate(timeout=5)
                    print2(outs[0].decode('gbk'))
                    return True
                except:
                    print2('fail', time.time())
                    return False
    else:
        print2('未发现端口%s进程' % port)
        return False


nic_path = r"SYSTEM\ControlSet001\Control\Class\{4d36e972-e325-11ce-bfc1-08002be10318}"  # 网卡路径


class oper_reg():
    # def __init__(self):
    #     self.get_nic_obj()
    def get_nic_obj(self,NetEnabled=False):
        '''IPEnabled=True'''
        pythoncom.CoInitialize()
        w = wmi.WMI()
        if NetEnabled:
            self._Nics = w.Win32_NetworkAdapter(PhysicalAdapter=True,NetEnabled=True)
        else:
            self._Nics = w.Win32_NetworkAdapter(PhysicalAdapter=True) # NetEnabled=True，无线网卡没有enable是正常的
        self._NicConfigs = w.Win32_NetworkAdapterConfiguration()  # IPEnabled=IPEnabled
        # for nic in self._Nics:
        #     print2('nic',nic)
        # for nic in self._NicConfigs:
        #     print2('_NicConfigs',nic)
        # if "_desc" in dir(self):
        #     self.get_nic_depend_desc()
        return self._Nics, self._NicConfigs

    def set_nic_desc(self, desc):
        self._desc = desc

    def get_nic_index(self):
        self.get_nic_depend_desc()
        self.nic_index = str(self.nic.Index).rjust(4, '0')
        return self.nic_index

    def get_nic_depend_desc(self):
        for nic in self._Nics:
            if self._desc == nic.Description or self._desc == nic.Name:
                self.nic = nic
                # print2('nic',nic)
        for nicConfig in self._NicConfigs:
            # print2('wireless nicIndex',self.nic.Index, nicConfig.Index)
            if self.nic.Index == nicConfig.Index: #根据nic的Name得到索引
            # if self._desc == nicConfig.Description:
                # print2('nicConfig.Descriptionfdsf123',nicConfig.Description)
                # print2('nicConfig.Descriptionfdsf123', nicConfig.IPEnabled)
                self.nicConfig = nicConfig
                # print2('nicconfig433',self.nicConfig)
                return
        raise Exception('查找%s网卡失败' % self._desc)

    def get_nic_interface(self):
        '''获取网卡连接的名字'''
        a=self.nic.NetConnectionID
        print2('获取服务端网卡连接名',a)
        return a

    def get_sameSeg_ip(self, onu_ip):
        '''获取和onu_ip同网段的ip，注意，没有连接上wifi或者没接设备的时候，是没有ip的'''
        # print2('nicConfig',self.nicConfig)
        print2('nicConfig.IPAddress',self.nicConfig.IPAddress)
        for ip in self.nicConfig.IPAddress:
            num = 0
            print2('ip', ip, 'onu_ip', onu_ip)
            try:
                for i in range(3):
                    if ip.split('.')[i] == onu_ip.split('.')[i]:
                        num += 1
            except:
                # print2('%s 网卡找不到和%s同网段的ip，请检查网卡是否正确' % (self._desc, onu_ip))
                return False
            if num == 3:
                return ip
        return False

    def get_wireless_nic(self):
        '''获取无线网卡'''
        d = {}
        for nic in self._Nics:
            a = nic.Name.lower()
            if nic.PhysicalAdapter and ('wireless' in a or 'wi' in a or 'fi' in a or 'wlan' in a):
                # print2(nic)
                d[nic.Name] = nic.ConfigManagerErrorCode  # 返回key是描述，值为网卡对象的值
        return d  # 返回{'desc': statu,'desc1': statu1}

    def get_nic(self, IPEnabled=True):
        '''获取网卡配置里面的网卡，区分有ip和没有ip'''
        l = []
        for nicConfig in self._NicConfigs:
            if IPEnabled and nicConfig.IPEnabled:
                l.append(nicConfig.Description)  # 返回key是描述，值为网卡对象的值
        return l  # 返回已连接的网卡['desc','desc1']

    @check_admin
    def connect_regedit_nic(self):
        '''连接注册表'''
        self.access_registry = winreg.ConnectRegistry(None, winreg.HKEY_LOCAL_MACHINE)

    def get_nic_access_key(self, name=''):
        '''返回网卡access_key，用以修改参数'''
        add = ''
        if name:  # 获取值的所有参数
            add = r'\Ndi\Params\%s\enum' % name
        return winreg.OpenKey(self.access_registry, nic_path + r"\%s" % self.nic_index + add,
                              access=winreg.KEY_ALL_ACCESS)

    def set_register_data(self, access_key, name, data_type, value):
        '''winreg.REG_DWORD'''
        value = str(value) if data_type == winreg.REG_SZ else value
        winreg.SetValueEx(access_key, name, None, data_type, value)
        print2('set %s %s' % (name, value))

    def get_Ndi_Params_enum(self, access_key):
        '''获取name的所有key和值'''
        count = winreg.QueryInfoKey(access_key)
        l = []
        for i in range(count[1]):
            l.append(winreg.EnumValue(access_key, i))  # ('0', '已禁用', 1),(赋值，值的作用，类型)
        return l

    def check_nic_status(self, Enable=True):
        '''Enable为True时，检查网卡是否已启用。False时，检查网卡是否已禁用。'''
        num = 6
        for j in range(num):
            self.get_nic_obj()  # 必须刷新网卡才能获取网卡新的状态
            self.get_nic_depend_desc()
            if Enable and self.nic.ConfigManagerErrorCode == 0:  # 0是正常启用
                print2('网卡已启用')
                break
            elif not Enable and self.nic.ConfigManagerErrorCode == 22:  # 22是已禁用的意思
                print2('网卡已禁用')
                break
            else:
                time.sleep(0.5)
            if j == num - 1:
                t = '启用' if Enable else '禁用'
                raise Exception('%s网卡失败' % t)

    def get_ConfigManagerErrorCode(self):
        return self.nic.ConfigManagerErrorCode

    def disable_nic(self):
        self.nic.Disable()
        time.sleep(1)
        # self.check_nic_status(False)

    def enable_nic(self):
        self.nic.Enable()
        time.sleep(1)
        # self.check_nic_status(True)

    def close(self, key):
        '''关闭注册表操作key'''
        winreg.CloseKey(key)

    def close_registry(self):
        winreg.CloseKey(self.access_registry)

    def SetIP(self, ip, mask=['255.255.255.0']):
        print2('ip', [ip])
        returnValue = self.nicConfig.EnableStatic(IPAddress=[ip], SubnetMask=mask)
        if returnValue[0] == 0:
            print2('设置静态IP %s成功' % ip)
        elif returnValue[0] == 1:
            print2('设置静态IP %s成功' % ip)
        else:
            print2('returnValue[0]', returnValue[0])
            print2('ERROR: IP设置发生错误')
            return False
        return True

    def get_cur_Bandwidth(self):
        if self.nic.Speed:
            p = '%.1f' % (int(self.nic.Speed) / 1000000)  #刷新nic
            print2('当前网卡协商速率: %s Mbps' % p)
            return float(p)
        print2('当前网卡协商速率: 0 Mbps')
        return 0


# if __name__ == '__main__':
#
#     a = oper_reg()
#     a.get_nic_obj()
    # print2(uuid.UUID(int=uuid.getnode()).hex)
#     print2(uuid.getnode())
#     print2(uuid.UUID('7C:50:79:36:95:D9').replace(':',''))
#     a.set_nic_desc('Intel(R) Dual Band Wireless-AC 3168')
#     a.get_nic_depend_desc()
#     print2(a.get_nic_interface())
    # print2(a.get_cur_Bandwidth())
# #     print2(a.get_wireless_nic())
# #     a.get_nic_index()
#     a.get_nic_depend_desc()
#
#     print(a.get_sameSeg_ip('192.168.1.1'))
#     # a.connect_regedit_nic()
    # access_key = a.get_nic_access_key('IEEE11nMode')  #获取所有值
    # print2(a.get_Ndi_Params_enum(access_key))
    # access_key = a.get_nic_access_key('WirelessMode')  # 获取所有值
    # print2(a.get_Ndi_Params_enum(access_key))
#     access_key = a.get_nic_access_key()
#     print2(a.get_Ndi_Params_enum(access_key))
#     a.set_register_data(access_key, 'IEEE11nMode', winreg.REG_SZ, '1')
#     a.set_register_data(access_key, 'WirelessMode', winreg.REG_SZ, '1')
#     a.disable_nic()
#     a.enable_nic()
#     a.close(access_key)
#     a.close_registry()
#     a = oper_reg()
#     b,c=a.get_nic_obj()
#     print2(len(c))
#     for i in c:
#         print2(i)
