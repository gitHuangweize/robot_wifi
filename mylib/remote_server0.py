import re
import sys
import time
import traceback

import pywifi
import threading
from pywifi import const
from tcp_remote.tcp_ser import *
from oper_reg import oper_reg
from oper_wifi import oper_wifi
from tcp_remote.report_excel import *
from myiperf import myiperf
from mythread import *


class ReturnMeta(type):
    """元类：自动给所有没有返回值的方法添加返回值"""

    def __new__(cls, name, bases, attrs):
        # 遍历所有属性
        for attr_name, attr_value in attrs.items():
            # 检查是否是方法且没有返回值
            if callable(attr_value) and not attr_name.startswith('__'):
                # 包装方法
                attrs[attr_name] = cls.add_return(attr_value)
        return super().__new__(cls, name, bases, attrs)

    @staticmethod
    def add_return(func):
        def wrapper(*args, **kwargs):
            try:
                result = func(*args, **kwargs)
                if result is None:
                    tmp= {"success": True, "method": func.__name__,"rs":''}
                    tmp1 = f'{len(str(tmp))}'.center(10, '+')
                    return tmp1,{"success": True, "method": func.__name__,"rs":''}
                print2('result',type(result),result)
                tmp = {"success": True, "method": func.__name__, "rs": result}
                tmp1 = f'{len(str(tmp))}'.center(10, '+')
                return tmp1,{"success": True, "method": func.__name__,"rs":result}
            except:
                print2(f'{func}运行失败了{traceback.format_exc()}')
                tmp = {"success": True, "method": func.__name__, "rs": traceback.format_exc()}
                tmp1 = f'{len(str(tmp))}'.center(10, '+')
                return tmp1,{"success": False, "method": func.__name__,"rs":traceback.format_exc()}
        return wrapper


class oper_server(metaclass=ReturnMeta):
    def __init__(self, file):
        self.data_d = {}
        self.server_log = file
        self.reg = oper_reg()
        self.wi = oper_wifi()
        self.ipe = myiperf()

    def _log_s(func):
        def wrapper(self, *args, **kwargs):
            self.client_log = sys.stdout
            sys.stdout = self.server_log  # 服务端打印，在输出前改
            func(self, *args, **kwargs)

        return wrapper

    def add_data(self, *args, **kwargs):
        '''获取wifi名字和密码'''
        # 接收到ssid，密码，wifi协议后，
        # 1、修改wifi网卡协议，
        # 2、获取wifi功率（功率需持续获取）并返回给客户端
        # 3、连接wifi成功后返回客户端信息
        # 4、开启iperf服务器
        for arg in args:
            if isinstance(arg, dict):
                self.data_d.update(arg)
                if 'iperf_port' in arg.keys():
                    self.ipe.set_iperf_port(arg['iperf_port'])
        self.data_d.update(kwargs)
        print2('服务器变量: %s' % self.data_d)
        self.client_log = sys.stdout
        if 'iperf_port' in kwargs.keys():
            self.ipe.set_iperf_port(kwargs['iperf_port'])
        # sys.stdout = self.server_log  # 服务端打印，在输出前改
        # print2('self.data_ddf', self.data_d)
        # sys.stdout = self.client_log  # 客户端打印
        # print('self.data_ddf', self.data_d, file=self.client_log)

    def get_data(self, *args, **kwargs):
        '''发送数据给客户端'''
        # 0、获取wifi协议，返回客户端
        return self.data_d

    def connect_reg(self, *args, **kwargs):
        print2('远程服务器变量字典', self.data_d, args, kwargs)
        self.reg.get_nic_obj()
        desc = self.data_d['nic_name_server']
        self.reg.set_nic_desc(desc)
        self.reg.get_nic_index()
        self.reg.get_nic_depend_desc()
        if 'interface_server' not in self.data_d:
            self.data_d['interface_server'] = self.reg.get_nic_interface()
        self.reg.connect_regedit_nic()
        t = '已更新服务端网卡信息'
        print2(t)
        return

    def get_nic_depend_desc(self, *args, **kwargs):
        self.reg.get_nic_depend_desc()

    def get_wireless_mode(self, *args, **kwargs):
        d = {}
        # access_key = self.reg.get_nic_access_key('IEEE11nMode')  # 获取所有值
        access_key = self.reg.get_nic_access_key('WifiProtocol_5g')  # 获取所有值

        # print2(self.reg.get_Ndi_Params_enum(access_key))
        d['IEEE11nMode'] = self.reg.get_Ndi_Params_enum(access_key)
        # access_key = self.reg.get_nic_access_key('WirelessMode')  # 获取所有值
        access_key = self.reg.get_nic_access_key('WifiProtocol_2g')  # 获取所有值
        d['WirelessMode'] = self.reg.get_Ndi_Params_enum(access_key)
        self.reg.close(access_key)
        # self.reg.close_registry()
        return d

    def set_wifi_pro(self, *args, **kwargs):
        '''设置wifi协议,传入格式'WirelessMode', ('34', '6. 双频带 802.11a/b/g', 1)
                      或  'IEEE11nMode', ('3', '802.11ax', 1)'''
        # print2('jjjj', args[0], args[1][2], args[1][0])
        access_key = self.reg.get_nic_access_key()
        self.reg.set_register_data(access_key, args[0], args[1][2], args[1][0])
        print2('set %s %s' % (args[0], args[1][1]))
        # self.reg.set_register_data(access_key, 'IEEE11nMode', kwargs['IEEE11nMode'][2], kwargs['IEEE11nMode'][0])  #1是REG_SZ类型
        # print2('set IEEE11nMode %s' % kwargs['IEEE11nMode'][1])
        # self.reg.set_register_data(access_key, 'WirelessMode', kwargs['WirelessMode'][2], kwargs['WirelessMode'][0])
        # print2('set WirelessMode %s' % kwargs['IEEE11nMode'][1])
        self.reg.close(access_key)
        # self.reg.close_registry()
        return True

    def close_registry(self, *args, **kwargs):
        self.reg.close_registry()

    def set_wifi_pro_max(self, *args, **kwargs):
        '''设置无线模式为最大限度'''
        all_wireless_mode = args[0]
        print2('远程服务器网卡的无线模式有', all_wireless_mode)
        a = str(max(int(v[0]) for v in all_wireless_mode['WirelessMode']))  # 获取值最大的
        a = [v for v in all_wireless_mode['WirelessMode'] if v[0] == a][0]
        print2('hdf', a)
        print2('设置802.11a/b/g 无线模式为%s' % a[1])
        self.set_wifi_pro('WirelessMode', a)
        b = str(max(int(v[0]) for v in all_wireless_mode['IEEE11nMode']))  # 获取值最大的
        b = [v for v in all_wireless_mode['IEEE11nMode'] if v[0] == b][0]
        # 34是双频带 802.11a/b/g
        print2('设置802.11n/ac 无线模式为%s' % b[1])
        self.set_wifi_pro('IEEE11nMode', b)
        return {'IEEE11nMode': b[1], 'WirelessMode': a[1]}  # 返回修改结果

    def get_nic_curr_data(self):
        '''获取网卡当前数据'''
        access_key = self.reg.get_nic_access_key()
        cur = self.reg.get_Ndi_Params_enum(access_key)
        d = {}
        for i in cur:
            if i[0] == 'WirelessMode':
                d['WirelessMode'] = i
            elif i[0] == 'IEEE11nMode':
                d['IEEE11nMode'] = i
            if len(d) == 2:
                break
        return d  # {'WirelessMode': ['WirelessMode', '34', 1], 'IEEE11nMode': 同上}

    def close_registry(self, *args, **kwargs):
        self.reg.close_registry()

    def restart_nic(self, *args, **kwargs):
        print2('重启%s网卡...' % self.data_d['nic_name_server'])
        self.reg.disable_nic()
        self.reg.enable_nic()

    def disable_nic(self):
        print2('关闭%s网卡...' % self.data_d['nic_name_server'])
        self.reg.disable_nic()

    def check_nic_status(self, statu, *args, **kwargs):
        'False检查禁用，True检查启用'
        self.reg.check_nic_status(statu)

    def enable_nic(self):
        print2('开启%s网卡...' % self.data_d['nic_name_server'])
        self.reg.enable_nic()

    def get_ConfigManagerErrorCode(self):
        return self.reg.get_ConfigManagerErrorCode()

    @err_print
    def set_static_ip(self):
        # 只会在开启服务端的时候运行一次
        self.reg.set_nic_desc(self.data_d['nic_name_server'])
        # self.reg.get_nic_index()
        g = re.findall('(.*)\.(.*)\.(.*)\.(.*)', self.data_d['onu_ip'])[0]
        ip = '.'.join([g[0], g[1], g[2], str(33)])
        rs = self.reg.SetIP(ip)
        return rs, ip
        # self.data_d['iperf_port']

    def set_nic(self):
        self.wi.set_nic(self.data_d['nic_name_server'])

    def delete_wifi_profile(self, key):
        self.wi.delete_wifi_profile(self.data_d[key])

    def get_wifi_power(self, key, *args, **kwargs):
        '''key：ssid24、ssid5'''
        print2('get_wifi_powerelf.data_d', self.data_d, key)
        return self.wi.get_wifi_power(self.data_d[key])

    def connect_wifi(self, key, encry, *args, **kwargs):
        '''key：ssid24、ssid5'''
        # ssid = self.data_d['ssid24'] if key == 'ssid24' else self.data_d['ssid5']
        psw = self.data_d['psw24'] if key == 'ssid24' else self.data_d['psw5']
        self.wi.connect_wifi(self.data_d[key], psw, encry)  # 注意，如果连接不上，远程会直接报错

    def connect_wifi_wpa3(self, key, xml_name, *args, **kwargs):
        print2('server_data:', self.data_d)
        # ssid = self.data_d['ssid24'] if key == 'ssid24' else self.data_d['ssid5']
        psw = self.data_d['psw24'] if key == 'ssid24' else self.data_d['psw5']
        self.wi.connect_wifi_wpa3(self.data_d['server_path'] + '\\' + xml_name, self.data_d[key], psw,
                                  self.data_d['interface_server'])

    def get_wifi_conn_status(self, key, *args, **kwargs):
        # ssid = self.data_d['ssid24'] if key == 'ssid24' else self.data_d['ssid5']
        timeout = kwargs.get('timeout')
        if args:
            timeout = args[0]
        if timeout is None:
            return self.wi.get_wifi_conn_status(self.data_d[key])
        return self.wi.get_wifi_conn_status(self.data_d[key], timeout=timeout)

    def get_sameSeg_ip(self, ip, *args, **kwargs):
        return self.reg.get_sameSeg_ip(ip)  # 返回服务端连接onu的lan口ip

    def iperf_run_server(self, ip, text='', *args, **kwargs):
        self.iperf_s_th = threading.Thread(target=self.ipe.run_server, args=(ip, text), daemon=True)
        self.iperf_s_th.start()
        print2('iperf服务端已开启监听')

    # 客户端服务端反过来
    def iperf_run_client(self, bind_ip, server_ip, text='', *args, **kwargs):
        self.iperf_c_th = threading.Thread(target=self.ipe.run_client, args=(bind_ip, server_ip, text), daemon=True)
        self.iperf_c_th.start()

    def iperf_delete_s_process(self, *args, **kwargs):
        self.ipe.delete_process_window()  # 关闭iperf服务器进程

    def get_iperf_s_rs(self, *args, **kwargs):
        rs = self.ipe.get_rs()
        # print2(rs)
        return rs

    def get_iperf_s_rs1(self, *args, **kwargs):
        a='''
        result <class 'str'> Tools\iperf3.exe -s -B 192.168.1.26 -p 5005 -1 
-----------------------------------------------------------
Server listening on 5005
-----------------------------------------------------------
Accepted connection from 192.168.1.33, port 54771
[  5] local 192.168.1.26 port 5005 connected to 192.168.1.33 port 54773
[  7] local 192.168.1.26 port 5005 connected to 192.168.1.33 port 54775
[  9] local 192.168.1.26 port 5005 connected to 192.168.1.33 port 54776
[ 11] local 192.168.1.26 port 5005 connected to 192.168.1.33 port 54777
[ 13] local 192.168.1.26 port 5005 connected to 192.168.1.33 port 54778
[ 15] local 192.168.1.26 port 5005 connected to 192.168.1.33 port 54779
[ 17] local 192.168.1.26 port 5005 connected to 192.168.1.33 port 54780
[ 19] local 192.168.1.26 port 5005 connected to 192.168.1.33 port 54781
[ 21] local 192.168.1.26 port 5005 connected to 192.168.1.33 port 54782
[ 23] local 192.168.1.26 port 5005 connected to 192.168.1.33 port 54783
[ ID] Interval           Transfer     Bandwidth
[  5]   0.00-1.00   sec  2.33 MBytes  19.5 Mbits/sec                  
[  7]   0.00-1.00   sec  2.38 MBytes  19.9 Mbits/sec                  
[  9]   0.00-1.00   sec  2.33 MBytes  19.5 Mbits/sec                  
[ 11]   0.00-1.00   sec  2.38 MBytes  19.9 Mbits/sec                  
[ 13]   0.00-1.00   sec  2.33 MBytes  19.5 Mbits/sec                  
[ 15]   0.00-1.00   sec  2.33 MBytes  19.5 Mbits/sec                  
[ 17]   0.00-1.00   sec  2.12 MBytes  17.8 Mbits/sec                  
[ 19]   0.00-1.00   sec  2.08 MBytes  17.5 Mbits/sec                  
[ 21]   0.00-1.00   sec  2.12 MBytes  17.8 Mbits/sec                  
[ 23]   0.00-1.00   sec  2.12 MBytes  17.8 Mbits/sec                  
[SUM]   0.00-1.00   sec  22.5 MBytes   189 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]   1.00-2.00   sec  2.80 MBytes  23.5 Mbits/sec                  
[  7]   1.00-2.00   sec  2.83 MBytes  23.7 Mbits/sec                  
[  9]   1.00-2.00   sec  2.80 MBytes  23.5 Mbits/sec                  
[ 11]   1.00-2.00   sec  2.83 MBytes  23.7 Mbits/sec                  
[ 13]   1.00-2.00   sec  2.79 MBytes  23.4 Mbits/sec                  
[ 15]   1.00-2.00   sec  2.75 MBytes  23.1 Mbits/sec                  
[ 17]   1.00-2.00   sec  2.64 MBytes  22.2 Mbits/sec                  
[ 19]   1.00-2.00   sec  2.86 MBytes  24.0 Mbits/sec                  
[ 21]   1.00-2.00   sec  2.83 MBytes  23.7 Mbits/sec                  
[ 23]   1.00-2.00   sec  2.83 MBytes  23.7 Mbits/sec                  
[SUM]   1.00-2.00   sec  27.9 MBytes   234 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]   2.00-3.00   sec  2.28 MBytes  19.1 Mbits/sec                  
[  7]   2.00-3.00   sec  3.00 MBytes  25.2 Mbits/sec                  
[  9]   2.00-3.00   sec  2.58 MBytes  21.7 Mbits/sec                  
[ 11]   2.00-3.00   sec  2.88 MBytes  24.1 Mbits/sec                  
[ 13]   2.00-3.00   sec  2.83 MBytes  23.8 Mbits/sec                  
[ 15]   2.00-3.00   sec  2.34 MBytes  19.6 Mbits/sec                  
[ 17]   2.00-3.00   sec  1.95 MBytes  16.4 Mbits/sec                  
[ 19]   2.00-3.00   sec  2.93 MBytes  24.6 Mbits/sec                  
[ 21]   2.00-3.00   sec  2.74 MBytes  23.0 Mbits/sec                  
[ 23]   2.00-3.00   sec  2.67 MBytes  22.4 Mbits/sec                  
[SUM]   2.00-3.00   sec  26.2 MBytes   220 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]   3.00-4.00   sec  2.33 MBytes  19.5 Mbits/sec                  
[  7]   3.00-4.00   sec  4.80 MBytes  40.2 Mbits/sec                  
[  9]   3.00-4.00   sec  2.66 MBytes  22.3 Mbits/sec                  
[ 11]   3.00-4.00   sec  3.83 MBytes  32.1 Mbits/sec                  
[ 13]   3.00-4.00   sec  3.24 MBytes  27.1 Mbits/sec                  
[ 15]   3.00-4.00   sec  2.06 MBytes  17.3 Mbits/sec                  
[ 17]   3.00-4.00   sec  2.92 MBytes  24.5 Mbits/sec                  
[ 19]   3.00-4.00   sec  2.93 MBytes  24.5 Mbits/sec                  
[ 21]   3.00-4.00   sec  3.04 MBytes  25.5 Mbits/sec                  
[ 23]   3.00-4.00   sec  2.73 MBytes  22.9 Mbits/sec                  
[SUM]   3.00-4.00   sec  30.5 MBytes   256 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]   4.00-5.00   sec  1.99 MBytes  16.7 Mbits/sec                  
[  7]   4.00-5.00   sec  4.42 MBytes  37.1 Mbits/sec                  
[  9]   4.00-5.00   sec  2.79 MBytes  23.4 Mbits/sec                  
[ 11]   4.00-5.00   sec  4.35 MBytes  36.5 Mbits/sec                  
[ 13]   4.00-5.00   sec  2.89 MBytes  24.3 Mbits/sec                  
[ 15]   4.00-5.00   sec  2.05 MBytes  17.2 Mbits/sec                  
[ 17]   4.00-5.00   sec  3.59 MBytes  30.1 Mbits/sec                  
[ 19]   4.00-5.00   sec  2.76 MBytes  23.2 Mbits/sec                  
[ 21]   4.00-5.00   sec  2.30 MBytes  19.3 Mbits/sec                  
[ 23]   4.00-5.00   sec  2.06 MBytes  17.3 Mbits/sec                  
[SUM]   4.00-5.00   sec  29.2 MBytes   245 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]   5.00-6.00   sec  1.96 MBytes  16.4 Mbits/sec                  
[  7]   5.00-6.00   sec  3.34 MBytes  28.0 Mbits/sec                  
[  9]   5.00-6.00   sec  3.05 MBytes  25.6 Mbits/sec                  
[ 11]   5.00-6.00   sec  5.58 MBytes  46.8 Mbits/sec                  
[ 13]   5.00-6.00   sec  3.09 MBytes  25.9 Mbits/sec                  
[ 15]   5.00-6.00   sec  2.38 MBytes  20.0 Mbits/sec                  
[ 17]   5.00-6.00   sec  3.58 MBytes  30.0 Mbits/sec                  
[ 19]   5.00-6.00   sec  2.17 MBytes  18.2 Mbits/sec                  
[ 21]   5.00-6.00   sec  1.94 MBytes  16.3 Mbits/sec                  
[ 23]   5.00-6.00   sec  2.84 MBytes  23.8 Mbits/sec                  
[SUM]   5.00-6.00   sec  29.9 MBytes   251 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]   6.00-7.00   sec  1.51 MBytes  12.7 Mbits/sec                  
[  7]   6.00-7.00   sec  2.94 MBytes  24.7 Mbits/sec                  
[  9]   6.00-7.00   sec  3.05 MBytes  25.6 Mbits/sec                  
[ 11]   6.00-7.00   sec  5.26 MBytes  44.1 Mbits/sec                  
[ 13]   6.00-7.00   sec  2.08 MBytes  17.4 Mbits/sec                  
[ 15]   6.00-7.00   sec  1.81 MBytes  15.2 Mbits/sec                  
[ 17]   6.00-7.00   sec  2.53 MBytes  21.2 Mbits/sec                  
[ 19]   6.00-7.00   sec  1.96 MBytes  16.5 Mbits/sec                  
[ 21]   6.00-7.00   sec  1.74 MBytes  14.6 Mbits/sec                  
[ 23]   6.00-7.00   sec  2.72 MBytes  22.8 Mbits/sec                  
[SUM]   6.00-7.00   sec  25.6 MBytes   215 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]   7.00-8.01   sec  2.29 MBytes  19.0 Mbits/sec                  
[  7]   7.00-8.01   sec  3.30 MBytes  27.4 Mbits/sec                  
[  9]   7.00-8.01   sec  2.73 MBytes  22.7 Mbits/sec                  
[ 11]   7.00-8.01   sec  2.98 MBytes  24.7 Mbits/sec                  
[ 13]   7.00-8.01   sec  2.18 MBytes  18.1 Mbits/sec                  
[ 15]   7.00-8.01   sec  3.20 MBytes  26.5 Mbits/sec                  
[ 17]   7.00-8.01   sec  2.72 MBytes  22.6 Mbits/sec                  
[ 19]   7.00-8.01   sec  2.41 MBytes  20.0 Mbits/sec                  
[ 21]   7.00-8.01   sec  3.84 MBytes  31.9 Mbits/sec                  
[ 23]   7.00-8.01   sec  3.48 MBytes  28.9 Mbits/sec                  
[SUM]   7.00-8.01   sec  29.2 MBytes   242 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]   8.01-9.00   sec  2.37 MBytes  20.1 Mbits/sec                  
[  7]   8.01-9.00   sec  3.18 MBytes  27.0 Mbits/sec                  
[  9]   8.01-9.00   sec  2.82 MBytes  23.9 Mbits/sec                  
[ 11]   8.01-9.00   sec  2.44 MBytes  20.7 Mbits/sec                  
[ 13]   8.01-9.00   sec  2.02 MBytes  17.2 Mbits/sec                  
[ 15]   8.01-9.00   sec  3.01 MBytes  25.6 Mbits/sec                  
[ 17]   8.01-9.00   sec  2.31 MBytes  19.6 Mbits/sec                  
[ 19]   8.01-9.00   sec  2.47 MBytes  21.0 Mbits/sec                  
[ 21]   8.01-9.00   sec  3.34 MBytes  28.4 Mbits/sec                  
[ 23]   8.01-9.00   sec  3.27 MBytes  27.8 Mbits/sec                  
[SUM]   8.01-9.00   sec  27.2 MBytes   231 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]   9.00-10.00  sec  3.02 MBytes  25.3 Mbits/sec                  
[  7]   9.00-10.00  sec  3.56 MBytes  29.8 Mbits/sec                  
[  9]   9.00-10.00  sec  3.33 MBytes  27.9 Mbits/sec                  
[ 11]   9.00-10.00  sec  2.92 MBytes  24.5 Mbits/sec                  
[ 13]   9.00-10.00  sec  2.62 MBytes  22.0 Mbits/sec                  
[ 15]   9.00-10.00  sec  3.61 MBytes  30.3 Mbits/sec                  
[ 17]   9.00-10.00  sec  2.10 MBytes  17.6 Mbits/sec                  
[ 19]   9.00-10.00  sec  2.16 MBytes  18.1 Mbits/sec                  
[ 21]   9.00-10.00  sec  3.93 MBytes  32.9 Mbits/sec                  
[ 23]   9.00-10.00  sec  3.68 MBytes  30.9 Mbits/sec                  
[SUM]   9.00-10.00  sec  30.9 MBytes   259 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  10.00-11.00  sec  3.05 MBytes  25.6 Mbits/sec                  
[  7]  10.00-11.00  sec  3.50 MBytes  29.4 Mbits/sec                  
[  9]  10.00-11.00  sec  3.20 MBytes  26.9 Mbits/sec                  
[ 11]  10.00-11.00  sec  3.10 MBytes  26.0 Mbits/sec                  
[ 13]  10.00-11.00  sec  2.77 MBytes  23.2 Mbits/sec                  
[ 15]  10.00-11.00  sec  3.45 MBytes  29.0 Mbits/sec                  
[ 17]  10.00-11.00  sec  1.92 MBytes  16.1 Mbits/sec                  
[ 19]  10.00-11.00  sec  2.00 MBytes  16.8 Mbits/sec                  
[ 21]  10.00-11.00  sec  3.64 MBytes  30.5 Mbits/sec                  
[ 23]  10.00-11.00  sec  3.58 MBytes  30.0 Mbits/sec                  
[SUM]  10.00-11.00  sec  30.2 MBytes   253 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  11.00-12.00  sec  3.00 MBytes  25.2 Mbits/sec                  
[  7]  11.00-12.00  sec  3.20 MBytes  26.8 Mbits/sec                  
[  9]  11.00-12.00  sec  3.05 MBytes  25.6 Mbits/sec                  
[ 11]  11.00-12.00  sec  2.97 MBytes  24.9 Mbits/sec                  
[ 13]  11.00-12.00  sec  2.69 MBytes  22.6 Mbits/sec                  
[ 15]  11.00-12.00  sec  3.19 MBytes  26.8 Mbits/sec                  
[ 17]  11.00-12.00  sec  1.88 MBytes  15.8 Mbits/sec                  
[ 19]  11.00-12.00  sec  1.89 MBytes  15.9 Mbits/sec                  
[ 21]  11.00-12.00  sec  3.41 MBytes  28.6 Mbits/sec                  
[ 23]  11.00-12.00  sec  3.27 MBytes  27.4 Mbits/sec                  
[SUM]  11.00-12.00  sec  28.6 MBytes   240 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  12.00-13.00  sec  3.45 MBytes  28.8 Mbits/sec                  
[  7]  12.00-13.00  sec  3.68 MBytes  30.7 Mbits/sec                  
[  9]  12.00-13.00  sec  2.28 MBytes  19.0 Mbits/sec                  
[ 11]  12.00-13.00  sec  2.55 MBytes  21.3 Mbits/sec                  
[ 13]  12.00-13.00  sec  3.27 MBytes  27.3 Mbits/sec                  
[ 15]  12.00-13.00  sec  2.60 MBytes  21.7 Mbits/sec                  
[ 17]  12.00-13.00  sec  1.71 MBytes  14.3 Mbits/sec                  
[ 19]  12.00-13.00  sec  1.70 MBytes  14.2 Mbits/sec                  
[ 21]  12.00-13.00  sec  3.70 MBytes  30.9 Mbits/sec                  
[ 23]  12.00-13.00  sec  3.62 MBytes  30.3 Mbits/sec                  
[SUM]  12.00-13.00  sec  28.6 MBytes   238 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  13.00-14.00  sec  3.45 MBytes  29.1 Mbits/sec                  
[  7]  13.00-14.00  sec  2.55 MBytes  21.5 Mbits/sec                  
[  9]  13.00-14.00  sec  1.87 MBytes  15.8 Mbits/sec                  
[ 11]  13.00-14.00  sec  2.65 MBytes  22.4 Mbits/sec                  
[ 13]  13.00-14.00  sec  3.32 MBytes  28.0 Mbits/sec                  
[ 15]  13.00-14.00  sec  2.87 MBytes  24.2 Mbits/sec                  
[ 17]  13.00-14.00  sec  1.76 MBytes  14.8 Mbits/sec                  
[ 19]  13.00-14.00  sec  1.80 MBytes  15.2 Mbits/sec                  
[ 21]  13.00-14.00  sec  3.31 MBytes  27.9 Mbits/sec                  
[ 23]  13.00-14.00  sec  3.38 MBytes  28.4 Mbits/sec                  
[SUM]  13.00-14.00  sec  27.0 MBytes   227 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  14.00-15.00  sec  2.48 MBytes  20.8 Mbits/sec                  
[  7]  14.00-15.00  sec  2.83 MBytes  23.7 Mbits/sec                  
[  9]  14.00-15.00  sec  1.60 MBytes  13.4 Mbits/sec                  
[ 11]  14.00-15.00  sec  2.09 MBytes  17.6 Mbits/sec                  
[ 13]  14.00-15.00  sec  3.05 MBytes  25.6 Mbits/sec                  
[ 15]  14.00-15.00  sec  2.96 MBytes  24.8 Mbits/sec                  
[ 17]  14.00-15.00  sec  1.97 MBytes  16.5 Mbits/sec                  
[ 19]  14.00-15.00  sec  1.96 MBytes  16.4 Mbits/sec                  
[ 21]  14.00-15.00  sec  2.32 MBytes  19.4 Mbits/sec                  
[ 23]  14.00-15.00  sec  3.33 MBytes  27.9 Mbits/sec                  
[SUM]  14.00-15.00  sec  24.6 MBytes   206 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  15.00-16.00  sec  1.23 MBytes  10.3 Mbits/sec                  
[  7]  15.00-16.00  sec  2.75 MBytes  23.1 Mbits/sec                  
[  9]  15.00-16.00  sec  1.23 MBytes  10.3 Mbits/sec                  
[ 11]  15.00-16.00  sec  2.01 MBytes  16.8 Mbits/sec                  
[ 13]  15.00-16.00  sec  2.48 MBytes  20.8 Mbits/sec                  
[ 15]  15.00-16.00  sec  2.60 MBytes  21.8 Mbits/sec                  
[ 17]  15.00-16.00  sec  1.55 MBytes  13.0 Mbits/sec                  
[ 19]  15.00-16.00  sec  2.09 MBytes  17.6 Mbits/sec                  
[ 21]  15.00-16.00  sec  1.91 MBytes  16.0 Mbits/sec                  
[ 23]  15.00-16.00  sec  2.77 MBytes  23.2 Mbits/sec                  
[SUM]  15.00-16.00  sec  20.6 MBytes   173 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  16.00-17.00  sec  2.05 MBytes  17.2 Mbits/sec                  
[  7]  16.00-17.00  sec  4.04 MBytes  33.9 Mbits/sec                  
[  9]  16.00-17.00  sec  2.09 MBytes  17.6 Mbits/sec                  
[ 11]  16.00-17.00  sec  2.61 MBytes  21.9 Mbits/sec                  
[ 13]  16.00-17.00  sec  3.96 MBytes  33.2 Mbits/sec                  
[ 15]  16.00-17.00  sec  3.32 MBytes  27.9 Mbits/sec                  
[ 17]  16.00-17.00  sec  1.84 MBytes  15.4 Mbits/sec                  
[ 19]  16.00-17.00  sec  2.22 MBytes  18.7 Mbits/sec                  
[ 21]  16.00-17.00  sec  3.76 MBytes  31.6 Mbits/sec                  
[ 23]  16.00-17.00  sec  2.96 MBytes  24.9 Mbits/sec                  
[SUM]  16.00-17.00  sec  28.9 MBytes   242 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  17.00-18.00  sec  1.83 MBytes  15.3 Mbits/sec                  
[  7]  17.00-18.00  sec  1.87 MBytes  15.6 Mbits/sec                  
[  9]  17.00-18.00  sec  1.26 MBytes  10.5 Mbits/sec                  
[ 11]  17.00-18.00  sec  2.74 MBytes  22.9 Mbits/sec                  
[ 13]  17.00-18.00  sec  3.50 MBytes  29.2 Mbits/sec                  
[ 15]  17.00-18.00  sec  3.77 MBytes  31.5 Mbits/sec                  
[ 17]  17.00-18.00  sec  2.14 MBytes  17.9 Mbits/sec                  
[ 19]  17.00-18.00  sec  1.64 MBytes  13.7 Mbits/sec                  
[ 21]  17.00-18.00  sec  2.78 MBytes  23.3 Mbits/sec                  
[ 23]  17.00-18.00  sec  1.55 MBytes  13.0 Mbits/sec                  
[SUM]  17.00-18.00  sec  23.1 MBytes   193 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  18.00-19.00  sec  2.82 MBytes  23.7 Mbits/sec                  
[  7]  18.00-19.00  sec  2.28 MBytes  19.2 Mbits/sec                  
[  9]  18.00-19.00  sec  44.2 KBytes   363 Kbits/sec                  
[ 11]  18.00-19.00  sec  2.64 MBytes  22.2 Mbits/sec                  
[ 13]  18.00-19.00  sec  2.07 MBytes  17.5 Mbits/sec                  
[ 15]  18.00-19.00  sec  2.06 MBytes  17.3 Mbits/sec                  
[ 17]  18.00-19.00  sec  2.16 MBytes  18.2 Mbits/sec                  
[ 19]  18.00-19.00  sec  2.09 MBytes  17.6 Mbits/sec                  
[ 21]  18.00-19.00  sec  2.03 MBytes  17.1 Mbits/sec                  
[ 23]  18.00-19.00  sec   500 KBytes  4.11 Mbits/sec                  
[SUM]  18.00-19.00  sec  18.7 MBytes   157 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  19.00-20.00  sec  2.78 MBytes  23.3 Mbits/sec                  
[  7]  19.00-20.00  sec  2.71 MBytes  22.7 Mbits/sec                  
[  9]  19.00-20.00  sec  1.04 MBytes  8.69 Mbits/sec                  
[ 11]  19.00-20.00  sec  2.51 MBytes  21.1 Mbits/sec                  
[ 13]  19.00-20.00  sec  1.60 MBytes  13.4 Mbits/sec                  
[ 15]  19.00-20.00  sec  3.20 MBytes  26.9 Mbits/sec                  
[ 17]  19.00-20.00  sec  1.62 MBytes  13.6 Mbits/sec                  
[ 19]  19.00-20.00  sec  3.51 MBytes  29.5 Mbits/sec                  
[ 21]  19.00-20.00  sec  2.55 MBytes  21.4 Mbits/sec                  
[ 23]  19.00-20.00  sec  2.71 MBytes  22.7 Mbits/sec                  
[SUM]  19.00-20.00  sec  24.2 MBytes   203 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  20.00-21.00  sec  2.33 MBytes  19.5 Mbits/sec                  
[  7]  20.00-21.00  sec  3.49 MBytes  29.2 Mbits/sec                  
[  9]  20.00-21.00  sec  1.78 MBytes  14.9 Mbits/sec                  
[ 11]  20.00-21.00  sec  2.33 MBytes  19.6 Mbits/sec                  
[ 13]  20.00-21.00  sec  1.74 MBytes  14.6 Mbits/sec                  
[ 15]  20.00-21.00  sec  2.76 MBytes  23.1 Mbits/sec                  
[ 17]  20.00-21.00  sec  1.76 MBytes  14.8 Mbits/sec                  
[ 19]  20.00-21.00  sec  2.14 MBytes  17.9 Mbits/sec                  
[ 21]  20.00-21.00  sec  1.78 MBytes  14.9 Mbits/sec                  
[ 23]  20.00-21.00  sec  3.34 MBytes  28.0 Mbits/sec                  
[SUM]  20.00-21.00  sec  23.4 MBytes   197 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  21.00-22.01  sec  2.18 MBytes  18.1 Mbits/sec                  
[  7]  21.00-22.01  sec  2.61 MBytes  21.6 Mbits/sec                  
[  9]  21.00-22.01  sec  1.96 MBytes  16.2 Mbits/sec                  
[ 11]  21.00-22.01  sec  2.82 MBytes  23.4 Mbits/sec                  
[ 13]  21.00-22.01  sec  2.10 MBytes  17.5 Mbits/sec                  
[ 15]  21.00-22.01  sec  3.12 MBytes  25.9 Mbits/sec                  
[ 17]  21.00-22.01  sec  2.40 MBytes  19.9 Mbits/sec                  
[ 19]  21.00-22.01  sec  1.93 MBytes  16.0 Mbits/sec                  
[ 21]  21.00-22.01  sec  3.13 MBytes  26.0 Mbits/sec                  
[ 23]  21.00-22.01  sec  4.04 MBytes  33.6 Mbits/sec                  
[SUM]  21.00-22.01  sec  26.3 MBytes   218 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  22.01-23.00  sec  1.33 MBytes  11.3 Mbits/sec                  
[  7]  22.01-23.00  sec  2.17 MBytes  18.4 Mbits/sec                  
[  9]  22.01-23.00  sec  2.28 MBytes  19.4 Mbits/sec                  
[ 11]  22.01-23.00  sec  3.39 MBytes  28.7 Mbits/sec                  
[ 13]  22.01-23.00  sec  1.92 MBytes  16.3 Mbits/sec                  
[ 15]  22.01-23.00  sec  2.47 MBytes  20.9 Mbits/sec                  
[ 17]  22.01-23.00  sec  3.11 MBytes  26.4 Mbits/sec                  
[ 19]  22.01-23.00  sec  2.74 MBytes  23.3 Mbits/sec                  
[ 21]  22.01-23.00  sec  3.81 MBytes  32.3 Mbits/sec                  
[ 23]  22.01-23.00  sec  2.43 MBytes  20.6 Mbits/sec                  
[SUM]  22.01-23.00  sec  25.6 MBytes   217 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  23.00-24.01  sec  1.14 MBytes  9.50 Mbits/sec                  
[  7]  23.00-24.01  sec  1.63 MBytes  13.5 Mbits/sec                  
[  9]  23.00-24.01  sec  2.08 MBytes  17.2 Mbits/sec                  
[ 11]  23.00-24.01  sec  1.80 MBytes  14.9 Mbits/sec                  
[ 13]  23.00-24.01  sec  1.68 MBytes  13.9 Mbits/sec                  
[ 15]  23.00-24.01  sec  1.72 MBytes  14.3 Mbits/sec                  
[ 17]  23.00-24.01  sec  3.54 MBytes  29.4 Mbits/sec                  
[ 19]  23.00-24.01  sec  2.33 MBytes  19.3 Mbits/sec                  
[ 21]  23.00-24.01  sec  3.03 MBytes  25.1 Mbits/sec                  
[ 23]  23.00-24.01  sec  2.39 MBytes  19.8 Mbits/sec                  
[SUM]  23.00-24.01  sec  21.3 MBytes   177 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  24.01-25.00  sec  1.16 MBytes  9.86 Mbits/sec                  
[  7]  24.01-25.00  sec  1.26 MBytes  10.7 Mbits/sec                  
[  9]  24.01-25.00  sec  1.83 MBytes  15.5 Mbits/sec                  
[ 11]  24.01-25.00  sec  1.35 MBytes  11.5 Mbits/sec                  
[ 13]  24.01-25.00  sec  1.52 MBytes  12.9 Mbits/sec                  
[ 15]  24.01-25.00  sec  1.28 MBytes  10.9 Mbits/sec                  
[ 17]  24.01-25.00  sec  3.19 MBytes  27.0 Mbits/sec                  
[ 19]  24.01-25.00  sec  1.98 MBytes  16.8 Mbits/sec                  
[ 21]  24.01-25.00  sec  2.52 MBytes  21.3 Mbits/sec                  
[ 23]  24.01-25.00  sec  3.75 MBytes  31.8 Mbits/sec                  
[SUM]  24.01-25.00  sec  19.8 MBytes   168 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  25.00-26.00  sec  1.07 MBytes  8.94 Mbits/sec                  
[  7]  25.00-26.00  sec  1.59 MBytes  13.4 Mbits/sec                  
[  9]  25.00-26.00  sec  2.50 MBytes  21.0 Mbits/sec                  
[ 11]  25.00-26.00  sec  1.87 MBytes  15.7 Mbits/sec                  
[ 13]  25.00-26.00  sec  1.45 MBytes  12.1 Mbits/sec                  
[ 15]  25.00-26.00  sec  1.69 MBytes  14.1 Mbits/sec                  
[ 17]  25.00-26.00  sec  4.11 MBytes  34.5 Mbits/sec                  
[ 19]  25.00-26.00  sec  2.51 MBytes  21.1 Mbits/sec                  
[ 21]  25.00-26.00  sec  1.95 MBytes  16.3 Mbits/sec                  
[ 23]  25.00-26.00  sec  2.72 MBytes  22.8 Mbits/sec                  
[SUM]  25.00-26.00  sec  21.5 MBytes   180 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  26.00-27.00  sec   974 KBytes  7.98 Mbits/sec                  
[  7]  26.00-27.00  sec  1.22 MBytes  10.2 Mbits/sec                  
[  9]  26.00-27.00  sec  1.46 MBytes  12.2 Mbits/sec                  
[ 11]  26.00-27.00  sec  1.21 MBytes  10.2 Mbits/sec                  
[ 13]  26.00-27.00  sec   783 KBytes  6.41 Mbits/sec                  
[ 15]  26.00-27.00  sec  1.36 MBytes  11.4 Mbits/sec                  
[ 17]  26.00-27.00  sec  2.46 MBytes  20.6 Mbits/sec                  
[ 19]  26.00-27.00  sec  1.47 MBytes  12.3 Mbits/sec                  
[ 21]  26.00-27.00  sec  1.84 MBytes  15.4 Mbits/sec                  
[ 23]  26.00-27.00  sec  1.63 MBytes  13.7 Mbits/sec                  
[SUM]  26.00-27.00  sec  14.4 MBytes   121 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  27.00-28.00  sec  2.07 MBytes  17.4 Mbits/sec                  
[  7]  27.00-28.00  sec  3.30 MBytes  27.7 Mbits/sec                  
[  9]  27.00-28.00  sec  2.06 MBytes  17.3 Mbits/sec                  
[ 11]  27.00-28.00  sec  1.49 MBytes  12.5 Mbits/sec                  
[ 13]  27.00-28.00  sec  1.30 MBytes  10.9 Mbits/sec                  
[ 15]  27.00-28.00  sec  2.06 MBytes  17.3 Mbits/sec                  
[ 17]  27.00-28.00  sec  3.35 MBytes  28.1 Mbits/sec                  
[ 19]  27.00-28.00  sec  1.78 MBytes  14.9 Mbits/sec                  
[ 21]  27.00-28.00  sec  2.14 MBytes  17.9 Mbits/sec                  
[ 23]  27.00-28.00  sec  2.54 MBytes  21.3 Mbits/sec                  
[SUM]  27.00-28.00  sec  22.1 MBytes   185 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  28.00-29.00  sec  3.03 MBytes  25.4 Mbits/sec                  
[  7]  28.00-29.00  sec  5.11 MBytes  42.8 Mbits/sec                  
[  9]  28.00-29.00  sec  1.88 MBytes  15.8 Mbits/sec                  
[ 11]  28.00-29.00  sec  2.34 MBytes  19.6 Mbits/sec                  
[ 13]  28.00-29.00  sec  2.82 MBytes  23.7 Mbits/sec                  
[ 15]  28.00-29.00  sec  2.19 MBytes  18.4 Mbits/sec                  
[ 17]  28.00-29.00  sec  2.50 MBytes  21.0 Mbits/sec                  
[ 19]  28.00-29.00  sec  2.48 MBytes  20.8 Mbits/sec                  
[ 21]  28.00-29.00  sec  2.38 MBytes  19.9 Mbits/sec                  
[ 23]  28.00-29.00  sec  2.24 MBytes  18.8 Mbits/sec                  
[SUM]  28.00-29.00  sec  27.0 MBytes   226 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  29.00-30.01  sec  2.03 MBytes  16.9 Mbits/sec                  
[  7]  29.00-30.01  sec  5.51 MBytes  45.9 Mbits/sec                  
[  9]  29.00-30.01  sec  1.65 MBytes  13.8 Mbits/sec                  
[ 11]  29.00-30.01  sec  2.82 MBytes  23.5 Mbits/sec                  
[ 13]  29.00-30.01  sec  2.60 MBytes  21.6 Mbits/sec                  
[ 15]  29.00-30.01  sec  1.90 MBytes  15.8 Mbits/sec                  
[ 17]  29.00-30.01  sec  1.71 MBytes  14.2 Mbits/sec                  
[ 19]  29.00-30.01  sec  2.77 MBytes  23.1 Mbits/sec                  
[ 21]  29.00-30.01  sec  3.24 MBytes  27.0 Mbits/sec                  
[ 23]  29.00-30.01  sec  2.38 MBytes  19.8 Mbits/sec                  
[SUM]  29.00-30.01  sec  26.6 MBytes   222 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[  5]  30.01-30.02  sec  61.3 KBytes  36.0 Mbits/sec                  
[  7]  30.01-30.02  sec  81.3 KBytes  47.7 Mbits/sec                  
[  9]  30.01-30.02  sec  35.6 KBytes  20.9 Mbits/sec                  
[ 11]  30.01-30.02  sec  45.6 KBytes  26.8 Mbits/sec                  
[ 13]  30.01-30.02  sec  58.5 KBytes  34.3 Mbits/sec                  
[ 15]  30.01-30.02  sec  0.00 Bytes  0.00 bits/sec                  
[ 17]  30.01-30.02  sec  25.7 KBytes  15.1 Mbits/sec                  
[ 19]  30.01-30.02  sec  22.8 KBytes  13.4 Mbits/sec                  
[ 21]  30.01-30.02  sec  0.00 Bytes  0.00 bits/sec                  
[ 23]  30.01-30.02  sec  44.0 KBytes  25.8 Mbits/sec                  
[SUM]  30.01-30.02  sec   375 KBytes   220 Mbits/sec                  
- - - - - - - - - - - - - - - - - - - - - - - - -
[ ID] Interval           Transfer     Bandwidth
[  5]   0.00-30.02  sec  0.00 Bytes  0.00 bits/sec                  sender
[  5]   0.00-30.02  sec  66.4 MBytes  18.5 Mbits/sec                  receiver
[  7]   0.00-30.02  sec  0.00 Bytes  0.00 bits/sec                  sender
[  7]   0.00-30.02  sec  91.1 MBytes  25.5 Mbits/sec                  receiver
[  9]   0.00-30.02  sec  0.00 Bytes  0.00 bits/sec                  sender
[  9]   0.00-30.02  sec  65.3 MBytes  18.2 Mbits/sec                  receiver
[ 11]   0.00-30.02  sec  0.00 Bytes  0.00 bits/sec                  sender
[ 11]   0.00-30.02  sec  82.8 MBytes  23.1 Mbits/sec                  receiver
[ 13]   0.00-30.02  sec  0.00 Bytes  0.00 bits/sec                  sender
[ 13]   0.00-30.02  sec  72.7 MBytes  20.3 Mbits/sec                  receiver
[ 15]   0.00-30.02  sec  0.00 Bytes  0.00 bits/sec                  sender
[ 15]   0.00-30.02  sec  76.1 MBytes  21.3 Mbits/sec                  receiver
[ 17]   0.00-30.02  sec  0.00 Bytes  0.00 bits/sec                  sender
[ 17]   0.00-30.02  sec  73.2 MBytes  20.4 Mbits/sec                  receiver
[ 19]   0.00-30.02  sec  0.00 Bytes  0.00 bits/sec                  sender
[ 19]   0.00-30.02  sec  67.8 MBytes  18.9 Mbits/sec                  receiver
[ 21]   0.00-30.02  sec  0.00 Bytes  0.00 bits/sec                  sender
[ 21]   0.00-30.02  sec  83.0 MBytes  23.2 Mbits/sec                  receiver
[ 23]   0.00-30.02  sec  0.00 Bytes  0.00 bits/sec                  sender
[ 23]   0.00-30.02  sec  83.5 MBytes  23.3 Mbits/sec                  receiver
[SUM]   0.00-30.02  sec  0.00 Bytes  0.00 bits/sec                  sender
[SUM]   0.00-30.02  sec   762 MBytes   213 Mbits/sec                  receiver

        '''
        # print2(rs)
        return a

    def get_cur_Bandwidth(self, *args, **kwargs):
        speed_l = []
        for i1 in range(1, 7):
            self.connect_reg()
            speed = self.reg.get_cur_Bandwidth()
            print2('第%s次网卡协商速率为 %s Mbps' % (i1, speed))
            speed_l.append(speed)
            self.max_speed = max(speed_l)
            time.sleep(1)
        print2('max(speed_l)', max(speed_l))
        self.max_speed = max(speed_l)
        # return max(speed_l)

    def get_max_speed(self, *args, **kwargs):
        return self.max_speed

    def robot_init(self):
        self.robot.robot_init()

    def get_poi_by_name(self, *args, **kwargs):
        print2(args, kwargs)
        return self.robot.get_poi_by_names(*args, **kwargs)

    def get_custom_methods(self):
        """获取类中所有自定义方法（排除内置方法）"""
        custom_methods = []

        # 获取所有属性和方法名
        for name in dir(self):
            # 获取属性/方法对象
            attr = getattr(self, name)

            # 检查是否是方法或函数（排除属性）
            if inspect.ismethod(attr) or inspect.isfunction(attr):
                # 排除以 '__' 开头和结尾的内置方法
                if not name.startswith('__') and not name.endswith('__'):
                    custom_methods.append((name, attr))

        return custom_methods

    def get_keyword_names(self):
        l1 = []
        methods = self.get_custom_methods()
        for name, method in methods[1]["rs"]:
            l1.append(name)
            # print(f"{name}: {method}")
        return l1


class remote_server:
    def start_remote_server(self, ip, port, data_dic, file=sys.stdout):
        '''开启远程服务器'''
        o = oper_server(file)  # 让打印不被客户端劫走
        o.add_data(data_dic)
        print2('开启%s:%s远程' % (ip, port))
        # RobotRemoteServer(o, ip, port)
        self.re_s = tcp_server(o)
        self.re_s.start_tcp_server(ip, int(port))
        # rr1 = threading.Thread(target=rr.serve, daemon=True)
        # rr1.start()
        # RobotRemoteServer(CL, *sys.argv[1:],port=6666)

    def stop_remote_server(self):
        self.re_s.stop_tcp_server()


# if __name__ == '__main__':
#     r = remote_server()
#     l1 = ['距离测试点1', '距离测试点2', '距离测试点3', '距离测试点4', '距离测试点5']
#     print(r.start_remote_server('192.168.1.26', 6666, {'nic_name_server': 'Intel(R) Dual Band Wireless-AC 3168'}))
#     # print(r.start_remote_server('192.168.1.33', 6666, {'nic_name_server': 'Realtek 8832CU Wireless LAN WiFi 6 USB NIC'}))
#     rr = oper_server(sys.stdout)
#
#     # print(rr.get_poi_by_name(l1))
# # rr.add_data({'nic_name_server': 'Intel(R) Dual Band Wireless-AC 3168', 'psw24': '12345678'})
# # rr.connect_reg()
# # rr.get_cur_Bandwidth()
#
#
#     # rr.iperf_delete_s_process()
#     # rr.iperf_run_server('192.168.1.33')
#     time.sleep(20)

    # print(rr.get_iperf_s_rs())
#     # rr.iperf_delete_s_process()
#
#     # rr.connect_wifi('ssid24')
#     # rr.get_connect_wifi_rs('ssid24')
#     rr.add_data(nic_name_server='Intel(R) Dual Band Wireless-AC 3168')
#     rr.connect_reg()
#     # rr.restart_nic()
#     # q.get_wireless_mode()
#     print(rr.get_nic_curr_data())
#     # rr.set_static_ip()
#     # all_wireless_mode = rr.get_wireless_mode()
#     # print2('远程服务器网卡的无线模式有', all_wireless_mode)
#     # a = str(max(int(v[0]) for v in all_wireless_mode['WirelessMode']))  # 获取值最大的
#     # a = [v for v in all_wireless_mode['WirelessMode'] if v[0] == a][0]
#     # print2('hdf', a)
#     # print2('设置802.11a/b/g 无线模式为%s' % a[1])
#     # print('WirelessMode', a)
#     # rr.set_wifi_pro('WirelessMode', a)
#     # rr.set_wifi_pro('WirelessMode',['34', '6. 双频带 802.11a/b/g', 1])
