import threading
import traceback
import time
import socket
import ast
from mylib import *


class tcp_server():
    def __init__(self, parent=None):
        self.stop_flag = False
        self._sock = None
        self.parent = parent  # 保存父类实例
        self.client_threads = []  # 存储客户端处理线程
        self.active_connections = {}  # 存储活动连接 {conn: thread}
        self.close_old_on_new = True  # 新连接时是否关闭旧连接，默认为True
        self.max_clients = 1  # 最大客户端数量，默认为1（保持单个连接）

    def __getattr__(self, name):
        """如果自身没有该属性，尝试从父类实例获取"""
        if self.parent:
            return getattr(self.parent, name)
        raise AttributeError(f"'{self.__class__.__name__}' object has no attribute '{name}'")

    def set_close_old_on_new(self, enable=True):
        """设置是否在新连接时关闭旧连接"""
        self.close_old_on_new = enable
        print2(f"设置新连接时关闭旧连接: {'启用' if enable else '禁用'}")

    def set_max_clients(self, max_clients):
        """设置最大客户端连接数"""
        self.max_clients = max_clients
        print2(f"设置最大客户端连接数: {max_clients}")

    def start_tcp_server(self, host='127.0.0.1', port=6556):
        self.conn_list = []
        self.addr_list = []

        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
            self._sock = s
            s.settimeout(1.0)  # Set timeout to allow periodic stop_flag check
            s.bind((host, port))
            s.listen()
            print2(f"TCP服务器启动，监听 {host}:{port}")
            print2(f"新连接策略: {'新连接关闭旧连接' if self.close_old_on_new else '允许多连接'}")
            print2(f"最大客户端数: {self.max_clients}")

            while not self.stop_flag:
                try:
                    conn, addr = s.accept()
                except socket.timeout:
                    continue
                except OSError:
                    # Socket closed, exit loop
                    break
                else:
                    print2(f"新的客户端连接: {addr}")

                    # 检查是否达到最大客户端限制
                    current_clients = len(self.conn_list)

                    if current_clients >= self.max_clients:
                        print2(f"已达到最大客户端数限制 ({self.max_clients})")

                        if self.close_old_on_new and current_clients > 0:
                            # 关闭所有旧连接
                            print2("正在关闭所有旧连接...")
                            self.close_all_clients()
                        else:
                            # 拒绝新连接
                            print2("拒绝新连接")
                            try:
                                conn.sendall("错误: 服务器已达到最大连接数限制")
                                conn.close()
                            except:
                                pass
                            continue

                    # 如果启用新连接关闭旧连接功能
                    if self.close_old_on_new and current_clients > 0:
                        print2("检测到新连接，正在关闭所有现有连接...")
                        self.close_all_clients()

                    # 为每个客户端创建独立的处理线程
                    client_thread = threading.Thread(
                        target=self.handle_client,
                        args=(conn, addr),
                        daemon=True
                    )
                    client_thread.start()

                    # 保存连接和线程信息
                    self.conn_list.append(conn)
                    self.addr_list.append(addr)
                    self.active_connections[conn] = {
                        'thread': client_thread,
                        'addr': addr,
                        'alive': True
                    }

                    print2(f"当前活跃连接数: {len(self.conn_list)}")

    def close_all_clients(self):
        """关闭所有客户端连接"""
        print2(f"正在关闭 {len(self.conn_list)} 个客户端连接...")

        # 创建连接列表副本进行迭代
        connections_to_close = self.conn_list.copy()

        for conn in connections_to_close:
            try:
                # 发送关闭通知（可选）
                try:
                    conn.sendall("连接被服务器关闭，因为有新客户端连接")
                except:
                    pass

                # 关闭连接
                conn.close()
                print2(f"已关闭连接: {self.active_connections.get(conn, {}).get('addr', '未知地址')}")

                # 从列表中移除
                if conn in self.conn_list:
                    self.conn_list.remove(conn)
                if conn in self.active_connections:
                    del self.active_connections[conn]

            except Exception as e:
                print2(f"关闭连接时出错: {e}")

        # 清理地址列表
        self.addr_list.clear()
        print2("所有客户端连接已关闭")

    def close_client_by_addr(self, addr):
        """根据地址关闭特定的客户端连接"""
        for conn, info in list(self.active_connections.items()):
            if info['addr'] == addr:
                try:
                    conn.close()
                    print2(f"已关闭连接: {addr}")

                    if conn in self.conn_list:
                        self.conn_list.remove(conn)
                    if conn in self.active_connections:
                        del self.active_connections[conn]

                    # 从addr_list中移除
                    if addr in self.addr_list:
                        self.addr_list.remove(addr)

                    return True
                except Exception as e:
                    print2(f"关闭连接 {addr} 时出错: {e}")
        return False

    def get_client_list(self):
        """获取当前连接的客户端列表"""
        clients = []
        for conn, info in self.active_connections.items():
            clients.append({
                'address': info['addr'],
                'alive': info.get('alive', True)
            })
        return clients

    def handle_client(self, conn, addr):
        """处理单个客户端连接的独立线程"""
        print2(f"开始处理客户端 {addr}")

        with conn:
            try:
                conn.settimeout(5.0)  # 设置接收超时，避免永久阻塞

                while not self.stop_flag:
                    try:
                        data = conn.recv(1024)
                    except socket.timeout:
                        # 超时，继续循环检查
                        continue
                    except (ConnectionResetError, ConnectionAbortedError, OSError) as e:
                        print2(f"客户端 {addr} 连接异常断开: {e}")
                        break

                    if not data:
                        print2(f"客户端 {addr} 已关闭连接")
                        break

                    mess = data.decode().strip()
                    print2(f"收到来自 {addr} 的消息: {mess}")

                    # 解析命令
                    command, args, kwargs = self.parse_command(mess)

                    if not command:
                        response = "错误: 空命令"
                        conn.sendall(response.encode())
                        continue

                    print2(f"解析结果 - 命令: {command}, 位置参数: {args}, 关键字参数: {kwargs}")

                    try:
                        if hasattr(self, command):
                            func = getattr(self, command)

                            # 尝试调用函数，支持*args和**kwargs
                            try:
                                # 首先尝试使用 args 和 kwargs 调用
                                result = func(*args, **kwargs)
                            except TypeError as e:
                                # 如果失败，尝试只使用args
                                if "keyword argument" in str(e):
                                    result = func(*args)
                                else:
                                    # 如果还失败，尝试只使用kwargs
                                    result = func(**kwargs)

                            # 格式化响应
                            try:
                                if isinstance(result, bytes):
                                    decoded = repr(result.decode()).replace('\\r', '').replace('\\n', ' ')
                                    response = f"执行命令 {command} 成功，返回: {decoded}"
                                else:
                                    response = f"执行命令 {command} 成功，返回: {result}"
                            except:
                                response = f"执行命令 {command} 成功，返回: {result}"
                        else:
                            response = f"未知命令: {command}"
                    except Exception as e:
                        print2(traceback.format_exc())
                        response = f"执行命令 {command} 出错: {e}"

                    print2(f"回复 {addr}: {response}")
                    try:
                        conn.sendall(response.encode())
                    except (ConnectionResetError, ConnectionAbortedError, OSError):
                        print2(f"发送响应到 {addr} 失败，连接可能已断开")
                        break

            except Exception as e:
                print2(f"处理客户端 {addr} 时发生异常: {e}")
                print2(traceback.format_exc())
            finally:
                # 清理连接信息
                if conn in self.conn_list:
                    self.conn_list.remove(conn)
                if conn in self.active_connections:
                    del self.active_connections[conn]
                print2(f"客户端 {addr} 处理结束")

    # parse_command 方法保持不变...
    def parse_command(self, command_str):
        """解析命令字符串，格式：方法名 [位置参数...] (args_tuple,) {kwargs_dict}"""
        # 去除开头可能的 "mess " 前缀
        if command_str.startswith('mess '):
            command_str = command_str[5:]

        command_str = command_str.strip()
        # print2(f"原始命令: {command_str}")

        # 1. 提取方法名（第一个单词）
        parts = command_str.split(' ', 1)
        func_name = parts[0]

        if len(parts) == 1:
            return func_name, [], {}

        param_str = parts[1].strip()
        # print2(f"方法名: {func_name}")
        # print2(f"参数部分: {param_str}")

        args = []
        kwargs = {}

        # 2. 查找元组和字典的位置
        # 使用栈来匹配括号和花括号
        def find_balanced(text, start_char, end_char):
            """找到配对的括号/花括号位置"""
            stack = []
            start_pos = -1
            end_pos = -1

            for i, char in enumerate(text):
                if char == start_char:
                    if not stack:
                        start_pos = i
                    stack.append(char)
                elif char == end_char:
                    if stack:
                        stack.pop()
                        if not stack:
                            end_pos = i
                            break

            return start_pos, end_pos

        # 查找元组位置
        tuple_start, tuple_end = find_balanced(param_str, '(', ')')
        # 查找字典位置
        dict_start, dict_end = find_balanced(param_str, '{', '}')

        # print2(f"元组位置: {tuple_start} - {tuple_end}")
        # print2(f"字典位置: {dict_start} - {dict_end}")

        # 3. 解析元组部分
        if tuple_start >= 0 and tuple_end > tuple_start:
            tuple_str = param_str[tuple_start:tuple_end + 1]
            # print2(f"提取元组字符串: {tuple_str}")

            try:
                tuple_data = ast.literal_eval(tuple_str)
                if isinstance(tuple_data, tuple):
                    for item in tuple_data:
                        args.append(item)
                elif tuple_data is not None:
                    args.append(tuple_data)
            except (SyntaxError, ValueError) as e:
                print2(f"解析元组失败: {e}")

        # 4. 解析字典部分
        if dict_start >= 0 and dict_end > dict_start:
            dict_str = param_str[dict_start:dict_end + 1]
            # print2(f"提取字典字符串: {dict_str}")

            try:
                kwargs = ast.literal_eval(dict_str)
            except (SyntaxError, ValueError) as e:
                print2(f"解析字典失败: {e}")

        # 5. 解析元组和字典之外的位置参数
        # 获取所有文本段
        segments = []
        last_pos = 0

        # 标记已处理的部分
        processed_ranges = []
        if tuple_start >= 0 and tuple_end > tuple_start:
            processed_ranges.append((tuple_start, tuple_end))
        if dict_start >= 0 and dict_end > dict_start:
            processed_ranges.append((dict_start, dict_end))

        # 按位置排序处理范围
        processed_ranges.sort()

        # 提取未处理的部分
        current_pos = 0
        for start, end in processed_ranges:
            if start > current_pos:
                # 提取当前位置到元组/字典开始之间的文本
                segment = param_str[current_pos:start].strip()
                if segment:
                    segments.append(segment)
            current_pos = end + 1

        # 提取最后一段
        if current_pos < len(param_str):
            segment = param_str[current_pos:].strip()
            if segment:
                segments.append(segment)

        # print2(f"提取的文本段: {segments}")

        # 6. 解析文本段中的位置参数
        for segment in segments:
            # 尝试直接解析
            try:
                value = ast.literal_eval(segment)
                args.append(value)
            except (SyntaxError, ValueError):
                # 如果不能解析为Python字面量，作为字符串处理
                # 分割可能存在的多个参数
                sub_parts = segment.split()
                for part in sub_parts:
                    # 尝试去掉可能的引号
                    if (part.startswith("'") and part.endswith("'")) or \
                            (part.startswith('"') and part.endswith('"')):
                        part = part[1:-1]
                    args.append(part)
        args.reverse()
        # print2(f"最终结果 - 方法名: {func_name}")
        # print2(f"位置参数: {args}{type(args)}")
        # print2(f"关键字参数: {kwargs}{type(kwargs)}")
        # print2("-" * 50)
        return func_name, args, kwargs

    def stop_tcp_server(self):
        self.stop_flag = True
        # 关闭所有客户端连接
        self.close_all_clients()

        if self._sock:
            try:
                self._sock.close()
            except Exception as e:
                print2(f"关闭服务器套接字时出错: {e}")
            self._sock = None


# # 示例：如何在外部控制连接策略
# if __name__ == "__main__":
#     server = tcp_server()
#
#     # 设置新连接时关闭旧连接（默认已启用）
#     server.set_close_old_on_new(True)
#
#     # 或者设置为允许多个连接
#     # server.set_close_old_on_new(False)
#     # server.set_max_clients(5)  # 允许最多5个连接
#
#     print2("启动TCP服务器...")
#     server.start_tcp_server('0.0.0.0', 8888)