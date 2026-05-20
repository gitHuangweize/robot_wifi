#coding=utf-8
import socket
import time
import traceback

from mylib import *


class tcp_client():
    def __init__(self):
        self.run_tag = False
        self.s = None
        self.host = None
        self.port = None
        self.timeout = None
        self.reconnect_attempts = 3  # 重连尝试次数
        self.reconnect_delay = 1  # 重连延迟（秒）

    def is_connection_alive(self):
        """检查连接是否有效"""
        if self.s is None:
            return False

        try:
            # 设置短超时进行测试
            self.s.settimeout(2)
            # 发送一个空数据或心跳包测试连接
            self.s.send(b'')
            return True
        except (OSError, socket.error):
            return False
        finally:
            # 恢复原始超时设置
            if self.timeout:
                self.s.settimeout(self.timeout)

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
        except (ConnectionResetError, ConnectionAbortedError):
            # 连接被重置或中止
            pass
        finally:
            self.s.settimeout(original_timeout)

        return data

    def conn_server(self, host='127.0.0.1', port=65432, timeout=10):
        self.host = host
        self.port = port
        self.timeout = timeout

        # 关闭现有连接
        self.disconn_server()

        # 创建新连接
        self.s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        try:
            self.s.connect((host, port))
        except:
            # print2(traceback.format_exc())
            print2('请检查wifi是否连接，server PC填写是否正确，服务端是否开启')
        self.s.settimeout(timeout)
        print2(f"已连接到服务器 {host}:{port}")

    def send_mess(self, funcName, *args, **kwargs):
            """
            Send a funcName with parameters to the TCP server.
            """

            # 尝试发送消息，如果失败则重连
            for attempt in range(self.reconnect_attempts):
                try:
                    # 检查连接状态
                    if not self.is_connection_alive():
                        if attempt > 0:  # 不是第一次尝试，需要等待
                            print2(f"第 {attempt} 次重连尝试，等待 {self.reconnect_delay} 秒...")
                            time.sleep(self.reconnect_delay)

                        print2("连接已断开，尝试重新连接...")
                        self.conn_server(self.host, self.port, self.timeout)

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

                    # 接收响应
                    data = ''
                    try:
                        chunk = self.s.recv(1024)
                        if not chunk:
                            raise ConnectionError("连接已断开")
                        data += chunk.decode()

                        # 尝试解析返回长度（保持原有逻辑）
                        if ',' in data:
                            rs_len_match = re.findall(r"'(.*?)'", data.split(',')[0])
                            if rs_len_match:
                                rs_len = rs_len_match[0].replace('+', '')
                                try:
                                    expected_len = int(rs_len)+35
                                    while len(data) < expected_len:
                                        chunk = self.s.recv(1024)
                                        if not chunk:
                                            break
                                        data += chunk.decode()
                                        print2(f'接收中... len(data)={len(data)}, 期望={expected_len}')
                                except ValueError:
                                    # 如果长度解析失败，继续接收直到超时
                                    pass
                    except socket.timeout:
                        raise Exception("接收数据超时")
                    except (ConnectionResetError, ConnectionAbortedError):
                        raise Exception("连接被重置")

                    if not data:
                        raise Exception("未接收到任何数据")

                    print2(f"收到服务器回复，长度: {len(data)} 字符")

                    # 尝试提取返回值
                    if '返回: ' in data:
                        return eval(data.split('返回: ')[-1])[1]
                    else:
                        return eval(data)

                except Exception as e:
                    print2(traceback.format_exc())
                    print2(f"发送消息失败 (尝试 {attempt + 1}/{self.reconnect_attempts}): {str(e)}")
                    if attempt == self.reconnect_attempts - 1:
                        # 最后一次尝试也失败
                        self.run_tag = False
                        raise Exception(f"发送消息失败，重连 {self.reconnect_attempts} 次后仍无法连接: {str(e)}")

                    # 清理当前连接
                    self.disconn_server()

    def disconn_server(self):
        if self.s:
            try:
                self.s.close()
            except:
                pass
            self.s = None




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