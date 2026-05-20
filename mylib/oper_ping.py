import subprocess
import signal
import queue
import time

from tcp_remote.report_excel import *

class oper_ping:
    """Ping命令控制器，支持多线程执行和外部停止"""

    def __init__(self):
        self.process = None
        self.is_running = False
        self.output_queue = queue.Queue()
        self.complete_output = ""

    def start_ping(self, ping_args=None):
        """
        在新线程中启动ping命令

        参数:
            host (str): 目标IP地址
            ping_args (list): 额外的ping参数，默认为['-w', '1000', '-t']

        返回:
            threading.Thread: 执行ping的线程对象
        """
        if self.is_running:
            raise RuntimeError("Ping命令已经在运行中")

        if ping_args is None:
            ping_args = ['-w', '1000','-t']

        # 重置状态
        self.complete_output = ""
        self.is_running = True

        # 创建线程执行ping
        thread = threading.Thread(
            target=self._ping_thread_func,
            args=(ping_args,),
            daemon=True
        )
        thread.start()

        return thread

    def _ping_thread_func(self, ping_args):
        """执行ping的线程函数（优化版）"""
        try:
            cmd = ping_args
            self.process = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                bufsize=0,  # 无缓冲，实时输出
                universal_newlines=True,
                creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
            )

            # 收集所有输出行的列表，避免字符串拼接的性能问题
            output_lines = []

            # 实时读取输出
            while self.is_running:
                # 使用select或非阻塞读取（这里简化）
                try:
                    line = self.process.stdout.readline()
                    if line:
                        output_lines.append(line)
                        self.output_queue.put(line)
                    elif self.process.poll() is not None:
                        break
                except (IOError, ValueError) as e:
                    # 文件可能被关闭，退出循环
                    break

                # 极短的sleep，让出CPU
                time.sleep(0.001)  # 1ms

            # 停止后，发送中断信号
            if self.process and self.process.poll() is None:
                # self.process.send_signal(signal.CTRL_BREAK_EVENT)
                self.process.send_signal(signal.CTRL_C_EVENT)


                # 等待统计信息生成并读取
                stats_timeout = time.time() + 3  # 最多等3秒统计信息
                stats_read = False

                while time.time() < stats_timeout:
                    try:
                        line = self.process.stdout.readline()
                        if line:
                            output_lines.append(line)
                            self.output_queue.put(line)

                            # 检查是否读取到统计信息
                            if any(keyword in line for keyword in
                                   ['平均', 'Average']):
                                stats_read = True
                        else:
                            # 如果已经读到统计信息，可以提前退出
                            if stats_read:
                                break
                    except:
                        break
                    time.sleep(0.01)

            # 确保完全读取所有剩余数据
            if self.process:
                try:
                    # 尝试非阻塞读取剩余内容
                    remaining_lines = []
                    while True:
                        try:
                            line = self.process.stdout.readline()
                            if line:
                                remaining_lines.append(line)

                            else:
                                break
                        except:
                            break

                    if remaining_lines:
                        output_lines.extend(remaining_lines)
                        for line in remaining_lines:
                            self.output_queue.put(line)

                    # 最后使用communicate确保万无一失
                    if self.process.poll() is None:
                        try:
                            stdout, stderr = self.process.communicate(timeout=2)
                            if stdout:
                                # 避免重复添加
                                if stdout not in ''.join(output_lines[-5:]):  # 简单的重复检查
                                    output_lines.append(stdout)
                                    self.output_queue.put(stdout)
                        except subprocess.TimeoutExpired:
                            self.process.kill()
                            stdout, stderr = self.process.communicate()
                            if stdout and stdout not in ''.join(output_lines[-5:]):
                                output_lines.append(stdout)
                                self.output_queue.put(stdout)
                except Exception as e:
                    error_msg = f"读取剩余输出时出错: {str(e)}"
                    output_lines.append(error_msg)
                    self.output_queue.put(error_msg)

            # 合并所有输出
            self.complete_output = ''.join(output_lines)
        except Exception as e:
            error_msg = f"Ping执行错误: {str(e)}"
            self.complete_output += error_msg
            self.output_queue.put(error_msg)
        finally:
            self.is_running = False
            self.output_queue.put(None)

    def stop_ping(self):
        """停止正在运行的ping命令"""
        print2('self.is_running', self.is_running, self.process)
        if not self.is_running or self.process is None:
            return False

        try:
            if self.process.poll() is None:  # 进程还在运行
                print2('发送终止ping信号')
                self.process.send_signal(signal.CTRL_BREAK_EVENT)
                # self.process.send_signal(signal.CTRL_C_EVENT)

                # 关键：等待统计信息生成
                print2('等待统计信息...')
                time.sleep(3)  # 给足够时间生成统计信息
                self.process.send_signal(signal.CTRL_C_EVENT)
                # 等待进程结束
                try:
                    self.process.wait(timeout=2)
                except subprocess.TimeoutExpired:
                    self.process.kill()
                    self.process.wait()

            self.is_running = False
            return True

        except Exception as e:
            print2(f"停止ping时出错: {e}")
            return False


    def get_output(self, timeout=1):
        """
        获取最新的输出行

        参数:
            timeout (float): 超时时间(秒)

        返回:
            str or None: 输出行，None表示没有更多输出
        """
        try:
            return self.output_queue.get(timeout=timeout)
        except queue.Empty:
            return None

    def get_complete_output(self):
        """获取完整的输出"""
        return self.complete_output

    def parse_statistics(self):
        """从输出中解析统计信息"""
        output = self.complete_output

        stats = {
            'packets_sent': 0,
            'packets_received': 0,
            'packet_loss': 100.0,
            'min_rtt': None,
            'max_rtt': None,
            'avg_rtt': None,
            'success': False
        }

        if not output:
            return stats

        try:
            lines = output.strip().split('\n')

            # 检查是否成功ping通
            for line in lines:
                if "ttl" in line.lower():
                    stats['success'] = True
                    break

            # 解析统计信息
            packets_received_num = 0

            for i, line in enumerate(lines):
                # Windows格式统计
                if 'break' in line.lower():
                    stats['packets_received'] = packets_received_num
                    if packets_received_num == 0:
                        stats['packet_loss'] = 100
                    else:
                        if packets_received_num > stats["packets_sent"]:
                            packets_received_num = stats["packets_sent"]
                        stats['packet_loss'] = f'{1 - (packets_received_num / stats["packets_sent"]):.2f}'
                    break
                if "ttl" in line.lower():
                    packets_received_num +=1
                elif "Packets:" in line or "数据包:" in line:
                    self._parse_windows_stats(line, stats)
                # 延迟统计 (Windows)
                elif "Minimum" in line and "Maximum" in line and "Average" in line:
                    self._parse_rtt_stats(line, stats)
                elif "最短" in line and "最长" in line and "平均" in line:
                    self._parse_rtt_stats(line, stats)
            stats['packets_received'] = packets_received_num
            if packets_received_num == 0:
                stats['packet_loss'] = 100
            else:
                if packets_received_num>stats["packets_sent"]:
                    packets_received_num = stats["packets_sent"]
                stats['packet_loss'] = f'{(1 - (packets_received_num / stats["packets_sent"]))*100:0.2f}'

        except Exception as e:
            print2(f"解析统计信息时出错: {e}")

        return stats

    def _parse_windows_stats(self, line, stats):
        """解析Windows格式的统计信息"""
        print2('发送包',line)
        if ',' in line:
            parts = line.split(',')
        else:
            parts = line.split('，')
        for part in parts:
            part = part.strip()
            if 'Sent' in part or '已发送' in part:
                sent = ''.join(filter(str.isdigit, part))
                if sent:
                    stats['packets_sent'] = int(sent)
            # elif 'Received' in part or '已接收' in part:
            #     received = ''.join(filter(str.isdigit, part))
            #     if received:
            #         stats['packets_received'] = int(received)
            # elif 'Lost' in part or '丢失' in part:
            #     lost_part = part.split('(')
            #     print2('lost_part',lost_part)
            #     if len(lost_part) > 1:
            #         loss = lost_part[1].split('%')[0]
            #         if loss:
            #             stats['packet_loss'] = float(loss)

    def _parse_rtt_stats(self, line, stats):
        """解析Windows RTT统计"""
        if ',' in line:
            parts = line.split(',')
        else:
            parts = line.split('，')
        for part in parts:
            if 'Minimum' in part or '最短' in part:
                min_rtt = ''.join(filter(lambda x: x.isdigit() or x == '.', part))
                if min_rtt:
                    stats['min_rtt'] = float(min_rtt)
            elif 'Maximum' in part or '最长' in part:
                max_rtt = ''.join(filter(lambda x: x.isdigit() or x == '.', part))
                if max_rtt:
                    stats['max_rtt'] = float(max_rtt)
            elif 'Average' in part or '平均' in part:
                avg_rtt = ''.join(filter(lambda x: x.isdigit() or x == '.', part))
                if avg_rtt:
                    stats['avg_rtt'] = float(avg_rtt)






# 使用示例
def main():
    # 创建Ping控制器
    ping_ctrl = oper_ping()

    # 启动ping命令（在新线程中）
    print2("启动ping命令...")
    ping_thread = ping_ctrl.start_ping("192.168.1.1")

    try:
        # 模拟其他任务执行
        print2("正在执行其他任务...")
        for i in range(10):
            print2(f"其他任务执行中... ({i + 1}/10)")
            time.sleep(1)

            # 实时获取ping输出
            output = ping_ctrl.get_output()
            while output:
                if output is not None:
                    print2(f"[PING实时输出] {output.strip()}")
                output = ping_ctrl.get_output(timeout=0.1)

        # 停止ping命令
        print2("\n停止ping命令...")
        ping_ctrl.stop_ping()

        # 获取完整输出
        print2("\n=== 完整ping输出 ===")
        complete_output = ping_ctrl.get_complete_output()
        print2(complete_output.split('complete_output')[0][-300:])

        # 解析统计信息
        print2("\n=== ping统计信息 ===")
        stats = ping_ctrl.parse_statistics()
        print2(f"发送包数: {stats['packets_sent']}")
        print2(f"接收包数: {stats['packets_received']}")
        print2(f"丢包率: {stats['packet_loss']}%")
        print2(f"最小延迟: {stats['min_rtt']}ms")
        print2(f"最大延迟: {stats['max_rtt']}ms")
        print2(f"平均延迟: {stats['avg_rtt']}ms")
        print2(f"是否成功: {stats['success']}")

    except KeyboardInterrupt:
        print2("\n用户中断，停止ping...")
        ping_ctrl.stop_ping()

    # 等待ping线程结束
    ping_thread.join(timeout=2)
    print2("程序结束")


# 更简洁的使用方式
class SimplePingTester:
    """简化的Ping测试器"""

    def __init__(self):
        self.controller = oper_ping()
        self.thread = None

    def start(self, ping_args=None):
        """开始ping测试"""
        print2('ping_args', ping_args)
        self.thread = self.controller.start_ping(ping_args)
        return self.thread

    def stop_and_get_result(self):
        """停止ping并获取结果"""
        self.controller.stop_ping()

        # 等待线程结束
        if self.thread:
            self.thread.join(timeout=10)

        # 获取结果
        output = self.controller.get_complete_output()
        print2('ping output')
        l1 = output.split('Control-Break')[0].split('\n')
        for v in l1[-20:]:
            print2(v)

        print_txt('完整ping记录开始')
        print_txt(output)
        print_txt('完整ping记录结束')
        stats = self.controller.parse_statistics()

        result = {
            'output': output.split('Control-Break')[0],
            'statistics': stats,
            'success': stats['success']
        }

        return result


# 使用SimplePingTester的示例
def test_simple_ping():
    tester = SimplePingTester()

    # 开始ping
    print2("开始ping测试...")
    tester.start('ping 192.168.1.1 -w 1000 -t')

    # 模拟其他操作
    for i in range(40):
        print2(f"{i} 执行其他网络测试...")
        time.sleep(5)

    # 停止ping并获取结果
    print2("停止ping并获取结果...")
    result = tester.stop_and_get_result()
    print2(result)
    print2(f"测试成功: {result['success']}")
    print2(f"丢包率: {result['statistics']['packet_loss']}%")
    print2(f"平均延迟: {result['statistics']['avg_rtt']}ms")

    # 可以保存结果到文件
    with open(f'../ping_result{time.strftime("%m%d_%H%M%S")}.txt', 'w', encoding='utf-8') as f:
        f.write(result['output'])


if __name__ == "__main__":
    # 运行完整示例
    # main()
    # 或运行简化示例
    test_simple_ping()


