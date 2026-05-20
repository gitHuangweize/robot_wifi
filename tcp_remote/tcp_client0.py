#coding=utf-8
import socket
import time
from mylib import *


class tcp_client():
    def __init__(self):
        self.run_tag=False

    def is_connection_alive(self):
        """检查连接是否有效"""
        if self.s is None:
            return False

        try:
            # 发送一个空数据测试连接
            self.s.settimeout(3)
            self.s.send(b'')
            return True
        except (OSError, socket.error):
            return False

    def receive_all_data(self, timeout=2):
        """接收所有数据，直到连接关闭或超时"""
        original_timeout = self.s.gettimeout()
        self.s.settimeout(timeout)

        data = b''
        try:
            while True:
                chunk = self.s.recv(4096)
                if not chunk:  # 服务器关闭连接
                    break
                data += chunk
        except socket.timeout:
            # 接收超时，返回已接收的数据
            pass
        finally:
            self.s.settimeout(original_timeout)

        return data

    def conn_server(self, host='127.0.0.1', port=65432, timeout=3):
        self.host = host
        self.port = port
        self.timeout = timeout
        self.s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.s.connect((host, port))
        print2(f"已连接到服务器 {host}:{port}")
        self.s.settimeout(timeout)

    def send_mess(self, funcName, *args, **kwargs):
        """
        Send a funcName with parameters to the TCP server.
        Supports both positional arguments (*args) and keyword arguments (**kwargs).

        :param funcName: The function name as a string.
        :param args: Positional arguments.
        :param kwargs: Keyword arguments.
        """
        self.run_tag = True
        if not self.is_connection_alive():
            print2("远程连接已断开，尝试重新连接...")
            try:
                self.disconn_server()  # 确保完全关闭
                # 重新连接（需要保存之前的连接参数）
                self.conn_server(self.host, self.port, self.timeout)
            except Exception as e:
                raise Exception(f"重连失败: {str(e)}")

        try:
            # 构建参数字符串
            args_str = ''
            if args:
                args_str = ' '.join(str(arg) for arg in args)

            kwargs_str = ''
            if kwargs:
                kwargs_str = ' '.join(f"{key}='{value}'" for key, value in kwargs.items())

            param_str = ''
            if args_str and kwargs_str:
                param_str = f"{args_str} {kwargs_str}"
            elif args_str:
                param_str = args_str
            elif kwargs_str:
                param_str = kwargs_str

            # 构建完整命令
            full_cmd = f"{funcName} {param_str}".strip()

            print2(f"发送命令: {full_cmd}")
            self.s.sendall(full_cmd.encode())

            # 接收所有数据
            # data = self.receive_all_data()
            data = ''
            chunk = self.s.recv(1024)
            data += chunk.decode()
            print2('datadata',data.split('返回')[0])
            print_txt('datadata',data)
            rs_len = re.findall('\'(.*)\'', data.split(',')[0])[0].replace('+','')
            # print2('rs_len', rs_len, type(rs_len),len(data))
            while len(data)<int(rs_len):
                chunk = self.s.recv(1024)
                data += chunk.decode()
                print2('len(data)',len(data),rs_len)

            if not data:
                raise Exception("未接收到任何数据")

            rs = data
            print2(f"收到服务器回复，长度: {len(rs)} 字符")

            # 尝试提取返回值
            if '返回: ' in rs:
                return eval(rs.split('返回: ')[-1])[1]
            else:
                return eval(rs)

        except socket.timeout:
            raise Exception("发送或接收数据超时，请检查服务器是否已关闭")
        except Exception as e:
            raise Exception(f"发送消息时发生错误: {str(e)}")
        finally:
            self.run_tag = False

    def disconn_server(self):
        if self.s:
            self.s.close()

    def send_power(self, port, cmd, com_num, speed=9600):
        self.conn_server(port=port)
        self.send_mess('connect_serial', com_num=com_num, speed=speed)
        rs = self.send_mess('ser_write', cmd=cmd, m_time=0.1)
        self.disconn_server()
        return rs
# if __name__ == "__main__":
#     client = tcp_client()
#     client.conn_server('192.168.1.26',port=6666)
#     rs = client.send_mess('get_iperf_s_rs1')
#     print(rs)
    # client.send_mess('tt', 2,cmd='kkk')
    # client.send_mess('tt', 2, cmd='kkk00')
    # client.send_mess('tt', 2, cmd='kk11')
    # client.send_mess('tt', 2, cmd='kkk22')
    # client.send_mess('tt', 2, cmd='kkk33')

    # Example usage: pass parameters as named arguments
    # client.send_mess('ser_write', cmd='set HV_2 close', m_time=0.1)
    # for i in range(30):
    #     client.conn_server(port=65432)
    #     client.send_mess('connect_serial', com_num=4, speed=9600)
    #     client.send_mess('ser_write', cmd='set HV_1 open', m_time=0.1)
    #     time.sleep(1)
    #     rs = client.send_mess('ser_write', cmd='get HV_1 state', m_time=0.1)
    #     client.disconn_server()
    #
    # from tcp_client import tcp_client
    #
    # tcp=tcp_client()
    # tcp.send_power(port=65432,cmd='',com_num=13)