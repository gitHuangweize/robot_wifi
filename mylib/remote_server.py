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

    def get_iperf_s_txt_rs(self, *args, **kwargs):
        rs = self.ipe.get_txt_rs()
        # print2(rs)
        return rs

    def get_cur_Bandwidth(self, *args, **kwargs):
        speed_l = []
        for i1 in range(1, 4):
            self.connect_reg()
            speed = self.reg.get_cur_Bandwidth()
            print2('第%s次网卡协商速率为 %s Mbps' % (i1, speed))
            print2('speed > 1000000kkk', speed > 1000000, type(speed))
            if speed > 1000000:
                print2('第%s次网卡协商速率为 %s Mbps，速率异常，重启网卡' % (i1, speed))
            else:
                speed_l.append(speed)
                self.max_speed = max(speed_l)
            time.sleep(1)
        if len(speed_l) == 0:
            self.max_speed = 999999999
        print2('max(speed_l)', max(speed_l))
        self.max_speed = max(speed_l)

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
        return l1[-1]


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
