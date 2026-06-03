#coding=utf-8
from tcp_remote.tcp_ser import *
from oper_wifi import oper_wifi
from tcp_remote.report_excel import *
from myiperf import myiperf
from mythread import *
from oper_robot import oper_robot
import sys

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
                return func(*args, **kwargs)
            except:
                print2(f'{func}运行失败了{traceback.format_exc()}')
                raise
        return wrapper


class handy_func():
    def __init__(self):
        self.data_d = {}
        self.wi = oper_wifi()
        self.reg = oper_reg()
        self.conn_rs = False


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

    def connect_reg(self):
        # print2('远程服务器变量字典', self.data_d, args, kwargs)

        self.reg.get_nic_obj()

        self.reg.set_nic_desc(self.data_d['desc'])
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

    def set_nic(self,desc):
        self.wi.set_nic(desc)

    def delete_wifi_profile(self, wifi_name):
        self.wi.delete_wifi_profile(wifi_name)

    def get_wifi_power(self, ssid, *args, **kwargs):
        '''key：ssid24、ssid5'''
        print2('get_wifi_power', ssid)
        # return self.wi.get_wifi_power(self.data_d[key])
        return self.wi.get_wifi_power_with_retry(ssid)



    def connect_wifi(self, ssid, psw, encry, *args, **kwargs):
        '''key：ssid24、ssid5'''
        self.conn_rs = False
        # ssid = self.data_d['ssid24'] if key == 'ssid24' else self.data_d['ssid5']
        self.wi.connect_wifi(ssid,psw, encry)  # 注意，如果连接不上，远程会直接报错

    def connect_wifi_wpa3(self, ssid,psw, xml_name, *args, **kwargs):
        self.conn_rs = False
        print2('server_data:', self.data_d)
        # ssid = self.data_d['ssid24'] if key == 'ssid24' else self.data_d['ssid5']
        self.conn_rs = self.wi.connect_wifi_wpa3(xml_name, ssid,psw,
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

    def get_cur_Bandwidth(self, *args, **kwargs):
        speed_l = []
        for i1 in range(1, 4):
            self.connect_reg()
            speed = self.reg.get_cur_Bandwidth()
            print2('第%s次网卡协商速率为 %s Mbps' % (i1, speed))
            speed_l.append(speed)
            self.max_speed = max(speed_l)
            if speed>1000000:
                print2('第%s次网卡协商速率为 %s Mbps，速率异常' % (i1, speed))
                break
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
        for name, method in methods["rs"][-1]:
            l1.append(name)
            # print(f"{name}: {method}")
        return l1


# if __name__ == '__main__':
#     r = remote_server()
#     l1 = ['距离测试点1', '距离测试点2', '距离测试点3', '距离测试点4', '距离测试点5']
#     # print(r.start_remote_server('192.168.6.26', 6666, {'nic_name_server': 'Intel(R) Dual Band Wireless-AC 3168'}))
#     print(r.start_remote_server('192.168.1.25', 6666, {'nic_name_server': 'Realtek 8832CU Wireless LAN WiFi 6 USB NIC'}))
#     rr = handy_func()

    # print(rr.get_poi_by_name(l1))
# rr.add_data({'nic_name_server': 'Intel(R) Dual Band Wireless-AC 3168', 'psw24': '12345678'})
#     rr.connect_reg()
# rr.get_cur_Bandwidth()


#     # rr.iperf_delete_s_process()
#     # rr.iperf_run_server('192.168.3.2')
#     # time.sleep(10)
#     # print(rr.get_iperf_s_rs())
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
