import re
import json
import os
import time

from wifi_xml import *
iperf_path = 'Tools\\iperf3.exe'

class myiperf:
    def __init__(self):
        self.rs_list = []

    # @staticmethod
    def delete_process_window(self, port=''):
        self.rs_list = []
        if port:
            self.port = port
        cmd = 'netstat -aon | findstr "[^0-9]%s[^0-9]"' % self.port
        child = subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE,startupinfo=startupinfo)
        outs = child.communicate()
        rr = decode_cmd_output(outs[0])
        print2('内容长度', len(rr))
        if len(rr) > 0:
            rr = rr.split('\n')
            del rr[-1]
            for out in rr:
                print2('5005进程数:', out)
                if len(rr) > 0:
                    pid = out.split()[-1]
                    if pid != '0':
                        child = subprocess.Popen('taskkill /f /pid %s' % pid, shell=True, stdout=subprocess.PIPE,startupinfo=startupinfo)
                        try:
                            outs = child.communicate(timeout=5)
                            print2(decode_cmd_output(outs[0]))
                        except:
                            print2('fail', time.time())

    def set_iperf_port(self, port):
        self.port = port

    def send_iperf_cmd(self,cmd,show=True):
        if isinstance(cmd,list):
            self.rs_list.append(' '.join(cmd) + '\n')
            print2('cmd:',' '.join(cmd))
        else:
            self.rs_list.append(cmd + '\n')
            print2('cmd:',cmd)
        with subprocess.Popen(cmd, shell=True, stdout=subprocess.PIPE, universal_newlines=True,startupinfo=startupinfo) as process:
            while True:
                output = process.stdout.readline()
                if output == '' and process.poll() is not None:
                    break
                if output:
                    self.rs_list.append(output)
                    if show:
                        print2(output)
                else:
                    time.sleep(1)
                    print2('output没有值')

    def run_server(self, ip,text=''):
        '''因为获取不了iperf3的实时回显，所以使用输出为txt的方式。'''
        cmd = "%s -s -B %s -p %s -1 %s" % (iperf_path,ip, self.port,text)
        # cmd = r'D:\svnyizhi\exeTool\wifi\robot_wifi\Tools\iperf3.exe -s -p 5005 --logfile tmp.txt'
        with open('tmp.txt','w') as f:
            print2('清空数据')
            f.write(f'清空数据{time.strftime("%y%m%d %H%M%S")}')
        cmd_l = cmd.split(' ')
        self.send_iperf_cmd(cmd_l,False)

    def run_client(self, bind_ip,server_ip, text=''):
        cmd = '%s -c %s -B %s -p %s %s' % (iperf_path,server_ip,bind_ip,self.port,text)
        # cmd = r'D:\svnyizhi\exeTool\wifi\robot_wifi\Tools\iperf3.exe -c 192.168.1.26 -p 5005 -t 60 --logfile tmp.txt'

        with open('tmp.txt','w') as f:
            print2('清空数据')
            f.write(f'清空数据{time.strftime("%y%m%d %H%M%S")}')
        self.rs_list=[]
        self.send_iperf_cmd(cmd,False)

    def get_rs(self):
        rs = ''.join(self.rs_list)
        return rs

    def get_txt_rs(self,txt='tmp.txt'):
        with open(txt,'r') as f:
            rs = f.read()
        return rs

    def _convert_rate_to_bps(self, value, unit):
        unit = unit.upper()
        if unit == 'G':
            return value * 1000 * 1000 * 1000
        if unit == 'M':
            return value * 1000 * 1000
        if unit == 'K':
            return value * 1000
        return value

    def _convert_rate_to_mbps(self, value, unit):
        unit = unit.upper()
        if unit == 'G':
            return value * 1000
        if unit == 'M':
            return value
        if unit == 'K':
            return value / 1000
        return value / 1000 / 1000

    def extract_interval_points(self, log_text, sym='SUM'):
        pattern = re.compile(
            r'\[(?P<tag>[^\]]+)\]\s+'
            r'(?P<start>\d+(?:\.\d+)?)\s*-\s*(?P<end>\d+(?:\.\d+)?)\s+sec'
            r'.*?(?P<rate>\d+(?:\.\d+)?)\s*(?P<unit>[GMK]?)bits/sec',
            re.IGNORECASE,
        )
        points = []
        sym_upper = sym.upper()
        for line in log_text.splitlines():
            if 'bits/sec' not in line:
                continue
            if 'receiver' in line.lower() or 'sender' in line.lower():
                continue
            match = pattern.search(line)
            if not match:
                continue
            tag = match.group('tag').strip().upper()
            if sym_upper == 'SUM':
                if tag != 'SUM':
                    continue
            else:
                if tag != sym_upper:
                    continue

            start_sec = float(match.group('start'))
            end_sec = float(match.group('end'))
            if end_sec <= start_sec:
                continue
            rate_value = float(match.group('rate'))
            unit = match.group('unit') or ''
            points.append({
                'sum': {
                    'start': start_sec,
                    'end': end_sec,
                    'bits_per_second': self._convert_rate_to_bps(rate_value, unit),
                    'mbits_per_second': self._convert_rate_to_mbps(rate_value, unit),
                }
            })
        return points

    def export_intervals_json(self, log_text, output_path, sym='SUM', metadata=None):
        intervals = self.extract_interval_points(log_text, sym=sym)
        if not intervals:
            return False
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        payload = {
            'metadata': metadata or {},
            'intervals': intervals,
        }
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(payload, f, ensure_ascii=False, indent=2)
        return True

    def calculate_avg_bandwidth(self,log_text, sym='RX-C'):
        """
        从iperf日志文本中计算平均带宽（使用1000进制）
        """
        # print2('log_text',log_text)
        pattern = rf'([\d.]+)\s*([GMK])bits/sec'

        values_mbps = []

        for line in log_text.split('\n'):
            if sym in line:
                match = re.search(pattern, line)
                if match:
                    value = float(match.group(1))
                    # print2(sym, 'value', value, match)
                    unit = match.group(2)

                    # 统一转换为 Mbps (使用1000进制，符合网络速率标准)
                    if unit == 'G':
                        value_mbps = value * 1000  # 1 Gbps = 1000 Mbps
                    elif unit == 'M':
                        value_mbps = value
                    elif unit == 'K':
                        value_mbps = value / 1000  # 1 Kbps = 0.001 Mbps
                    else:
                        continue

                    values_mbps.append(value_mbps)
                    # print2(f"转换: {value} {unit}bps = {value_mbps:.2f} Mbps")

        if not values_mbps:
            print2("未找到带宽数据")
            return None

        avg_mbps = sum(values_mbps) / len(values_mbps)
        print2(f'平均速率为{avg_mbps:.2f}Mbps')
        return f'{avg_mbps:.2f}'

# if __name__ == '__main__':
#     o = myiperf()
#     # o.delete_process_window('5005')
#     # th1 = threading.Thread(target=o.run_client, args=('192.168.1.25', '192.168.1.26','-t 50 -P 10'), daemon=True)
#     th1 = threading.Thread(target=o.run_server, args=( '192.168.1.26', '-t 50 -P 10'), daemon=True)
#     th1.start()
#     print2('open unicast server')
#     time.sleep(10)
#     o.delete_process_window('5005')
#     print2('kkk111',o.get_rs())
#     print2('kkk',o.get_txt_rs())


