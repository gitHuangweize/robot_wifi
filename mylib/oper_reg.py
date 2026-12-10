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
    rr = decode_cmd_output(outs[0])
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
                    print2(decode_cmd_output(outs[0]))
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
    def get_nic_obj(self, NetEnabled=False, physical_only=True):
        '''IPEnabled=True。physical_only=False 时包含 USB 无线（常为 PhysicalAdapter=False）。'''
        pythoncom.CoInitialize()
        w = wmi.WMI()
        if NetEnabled:
            self._Nics = w.Win32_NetworkAdapter(PhysicalAdapter=True, NetEnabled=True)
        elif physical_only:
            # NetEnabled=True 时无线网卡常显示未 enable，故默认不按 NetEnabled 过滤
            self._Nics = w.Win32_NetworkAdapter(PhysicalAdapter=True)
        else:
            self._Nics = w.Win32_NetworkAdapter()
        self._NicConfigs = w.Win32_NetworkAdapterConfiguration()
        return self._Nics, self._NicConfigs

    def set_nic_desc(self, desc):
        self._desc = desc

    def get_nic_index(self):
        self.get_nic_depend_desc()
        self.nic_index = str(self.nic.Index).rjust(4, '0')
        return self.nic_index

    def get_nic_depend_desc(self):
        matched = None
        for nic in getattr(self, '_Nics', []) or []:
            if self._desc == nic.Description or self._desc == nic.Name:
                matched = nic
                break
        if matched is not None:
            self.nic = matched
            for nicConfig in self._NicConfigs:
                if self.nic.Index == nicConfig.Index:
                    self.nicConfig = nicConfig
                    return
        # USB 无线常不在 PhysicalAdapter 列表，退化为按配置描述匹配
        for nicConfig in getattr(self, '_NicConfigs', []) or []:
            desc = getattr(nicConfig, 'Description', None)
            if desc == self._desc:
                self.nicConfig = nicConfig
                for nic in getattr(self, '_Nics', []) or []:
                    if nic.Index == nicConfig.Index:
                        self.nic = nic
                        return
                return
        raise Exception('查找%s网卡失败' % self._desc)

    def get_nic_interface(self):
        '''获取网卡连接的名字'''
        a=self.nic.NetConnectionID
        print2('获取服务端网卡连接名',a)
        return a

    def get_sameSeg_ip(self, onu_ip):
        '''获取和onu_ip同网段的本机 IPv4；WMI 无结果时用 ipconfig 兜底。'''
        from nic_ip_util import same_segment_ip

        raw = getattr(getattr(self, 'nicConfig', None), 'IPAddress', None)
        print2('nicConfig.IPAddress', raw)
        hit = same_segment_ip(raw, onu_ip)
        if hit:
            print2('同网段IP(WMI)', hit, 'onu_ip', onu_ip)
            return hit
        addrs, all_addrs = self._ipconfig_ipv4_lists(getattr(self, '_desc', ''))
        print2('ipconfig.IPv4(匹配网卡)', addrs, '全部', all_addrs)
        hit = same_segment_ip(addrs, onu_ip) or same_segment_ip(all_addrs, onu_ip)
        if hit:
            print2('同网段IP(ipconfig)', hit, 'onu_ip', onu_ip)
            return hit
        return False

    def _ipconfig_ipv4_lists(self, desc):
        from nic_ip_util import find_ips_for_adapter, parse_ipconfig_ipv4_blocks

        try:
            child = subprocess.Popen(
                'ipconfig',
                shell=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                startupinfo=startupinfo,
            )
            out = decode_cmd_output(child.communicate(timeout=8)[0] or b'')
        except Exception as e:
            print2('ipconfig 读取失败', e)
            return [], []
        blocks = parse_ipconfig_ipv4_blocks(out)
        aliases = [desc]
        try:
            aliases.append(getattr(self.nic, 'NetConnectionID', '') or '')
        except Exception:
            pass
        found = []
        for name in aliases:
            found.extend(find_ips_for_adapter(blocks, name))
        uniq = []
        for ip in found:
            if ip not in uniq:
                uniq.append(ip)
        all_addrs = []
        for ips in blocks.values():
            for ip in ips or []:
                if ip not in all_addrs:
                    all_addrs.append(ip)
        return uniq, all_addrs

    def get_wireless_nic(self):
        '''获取无线网卡（含 USB；排除 Wintun/Direct 等虚拟适配器）'''
        from nic_name_util import is_wireless_nic_name

        d = {}
        for nic in self._Nics:
            name = nic.Name or nic.Description or ''
            if not is_wireless_nic_name(name):
                continue
            d[name] = nic.ConfigManagerErrorCode
        return d

    def merge_wireless_nic_names(self, extra_names=None):
        """把 pywifi 等来源的网卡名合并进无线列表。"""
        from nic_name_util import is_wireless_nic_name

        d = dict(self.get_wireless_nic() or {})
        for name in extra_names or []:
            name = str(name or '').strip()
            if name and is_wireless_nic_name(name) and name not in d:
                d[name] = -1
        return d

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
