import time

from tcp_remote import tcp_client
from tcp_remote.report_excel import *

rm = tcp_client.tcp_client()

class remote_client():
    def __init__(self):
        self.data_d = {}
        self.rm=rm


    def connect_server(self, ip, port):
        print2('连接远程网卡')
        self.rm.conn_server(ip, int(port),timeout=10)

    def get_server_func(self):
        '''获取服务端有哪些方法，这里还用来判断是否已连接上远程服务端'''
        try:
            return True,self.rm.send_mess('get_keyword_names')
        except TypeError as err:
            return False, err

    def send_data(self, *args,**kwargs):
        '''向服务端发送数据'''
        print2('向服务端发送数据',args,kwargs)
        self.rm.send_mess('add_data',args,kwargs)
        return True
        # return False

    def run_server(self, func_name, *args, **kwargs):
        print2('run server args',func_name,args,kwargs)
        # 对网卡进行操作时，如果执行失败或连接wifi失败，都会吧包远程服务器超时错误
        # for i in range(11):
        #     if not self.rm.run_tag:
        #         rs = self.rm.send_mess(func_name, args, kwargs)
        #         break
        #     else:
        #         print2('上一个没运行完，等1秒')
        #         time.sleep(1)
        #     if i==10:
        #         self.rm.run_tag = False
        rs = self.rm.send_mess(func_name, args, kwargs)
        print2('rs',rs)
        if rs['success']:
            return rs['rs']
        else:
            raise Exception(rs)

    def get_data(self, *args,**kwargs):
        '''获取服务端数据'''
        return self.rm.send_mess('get_data', args, kwargs)['rs']



# if __name__ == '__main__':
#     rr = remote_client()
#     rr.connect_server('192.168.1.34',6666)
#     # rr.connect_server('192.168.1.25', 6666)
#     # print2(rr.get_server_func())
#
#     # rr.run_server('robot_init')
#     # l1 = ['距离测试点1', '距离测试点2', '距离测试点3', '距离测试点4', '距离测试点5']
#     # print2(rr.run_server('get_poi_by_name', l1))
#
#
#     rs = rr.run_server('get_iperf_s_rs1')
#     print(rs)
#
# #     print2(rr.get_data())
#     rr.send_data({'server_path': 'D:\\tt\\uiuiuiui'})
#     time.sleep(3)
#     rr.send_data({'ssid': 'lyxdksfjl'})
#     rr.send_data({'iperf_port': '5005', 'ssid5': '13216546-FFF-5', 'psw5': '88888888','nic_name_server':'Intel(R) Dual Band Wireless-AC 3168'})
#     rr.run_server('connect_reg')  # 连接注册表，输入网卡名字
#     # rr.run_server('connect_wifi_wpa3', 'ssid5','wpa2.xml')
#     rr.run_server('set_nic')
#     rr.run_server('delete_wifi_profile', 'ssid5')
#     name = 'ssid5'
#     # for i in range(100):
#     #     if o.get_wifi_power(name)[0]:
#     #         break
#     #     time.sleep(1)
#     s=time.time()
#     rr.run_server('connect_wifi',name)
#     print2(time.time() - s)
#     print2(rr.run_server('get_cur_Bandwidth'))
#     print2(rr.run_server('get_sameSeg_ip','192.168.131.1'))
#     print2(rr.run_server('get_wireless_mode'))
#     print2('ds1f32ds1f')
#     print2('sleep 5')
#     time.sleep(5)
#     print2('s1f3d2',rr.run_server('get_wifi_power',name))

