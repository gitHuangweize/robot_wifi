#coding=utf-8
import os
import re
import time
import traceback
import ast

from wifi_ui import MyFrame
import wx
from wx import *
from mylib import *
from mylib.mythread import *
from mylib.skip_robot_util import (
    build_fake_poi_dicts,
    count_skip_robot_pois,
    is_skip_robot_enabled,
    normalize_skip_point,
    resolve_skip_robot_poi_lists,
)
from mylib.iperf_direction_util import direction_label, resolve_iperf_directions
from mylib.iperf_result_util import iperf_log_has_final_summary, parse_sum_receiver_mbps
from mylib.text_file_util import read_text_file

sheetName = '打流结果'
# wifi最大速率，平均速率，放到第三次那一行里面
iperf_title_l = ['测试项', '机器人位置', '次数', '频段', '测试设备', '测试设备IP', '测试SSID', 'WIFI功率', 'WIFI MAC' ,'WIFI发送(下载)(Mbps)', 'WIFI接收(上传)(Mbps)', '平均WIFI发送(下载)(Mbps)',
           '平均WIFI接收(上传)(Mbps)', '最大WIFI发送(下载)(Mbps)', '最大WIFI接收(上传)(Mbps)', '测试阶段', '测试方向', '天线方案', '是否Auto',
           '最优固定TX方案', '最优固定RX方案', 'auto初始是否最优TX', 'auto初始是否最优RX', 'auto回切是否最优TX', 'auto回切是否最优RX', '网卡协商速率(Mbps)', '加密方式',
           '写入时间']
# 修改ping标题列表，添加打流次数信息
ping_title_l = ['测试内容','机器人位置', '打流次数', '频段','WIFI MAC', 'ping开始时间', 'ping结束时间',
               '发送包数', '接收包数', '丢包率%', '最小延迟(ms)', '最大延迟(ms)', '测试阶段',
               '平均延迟(ms)', '写入时间']

xml_name = 'Tools\\wpa3.xml'
args_path = 'args.txt'
pois_txt = 'Tools\\pois.txt'
init_txt = 'Tools\\init.txt'
ping_obj1 = SimplePingTester()  #全程ping
ping_obj2 = SimplePingTester()  #分段ping

a = read_text_file(pois_txt)
exec(a)

class robot_wifi(MyFrame):
    def __init__(self, parent):
        MyFrame.__init__(self, parent)
        self.ism24_l = [self.staticText_ssid24, self.text_ssid24, self.staticText_psw24, self.text_psw24]
        self.ism5_l = [self.staticText_ssid5, self.text_ssid5, self.staticText_psw5, self.text_psw5]
        self.ism6_l = [self.staticText_ssid6, self.text_ssid6, self.staticText_psw6, self.text_psw6]
        self.rtime_info4 = [self.text_encryption]  # 实时显示的四个地方
        self.text_encryption.SetHint('wpa或wpa2或wpa3')
        self._oper_ele('Hide', self.ism6_l)
        self.client_left.Layout()
        self.reg = reg
        self.robot = oper_robot(url='http://192.168.11.1', port=1448)
        try:
            self.han = handy_func()
        except:
            print2(traceback.format_exc())
        # 服务端
        self.refresh_nic_server()
        # 客户端
        self.args_tag = False  # True：已获取wifi数据
        self.connect_server_tag = False  # 连接远程服务器成功

        # 添加漫游测试相关属性
        self.roaming_test_pois = []
        self.roaming_exc = None
        self.roaming_title_d = {}

        self.refresh_nic_client()
        self.oldstdout = sys.stdout
        self.rem_c = remote_client()
        self.rem_s = remote_server()
        self.telnet = oper_telnet()
        self.ipe_c = myiperf()
        self.exc = oper_excel()
        self.ping_exc = oper_excel()
        self.roaming_exc = oper_excel()
        self.iperf_test_dic = {}
        self.ping_test_dic = {}
        self.sleep_time = 30  # 修改web参数后等待等待时间
        self.args_old_label = self.button_conn_wifi.GetLabel()
        self.start_old_label = self.button_start_client.GetLabel()
        self.roaming_old_label = self.button_start_roaming.GetLabel()
        self.save_iperf_json = False
        self.iperf_json_dir = ''
        self.skip_robot = self.checkBox_skip_robot.IsChecked()
        self.skip_robot_point = normalize_skip_point(self.text_skip_robot_point.GetValue())
        self.button_test_telnet.Bind(wx.EVT_BUTTON, self.test_telnet)
        self.checkBox_telnet_enable.Bind(wx.EVT_CHECKBOX, self.oncheckBoxTelnet)
        self.checkBox_compare_test_enable.Bind(wx.EVT_CHECKBOX, self.oncheckBoxCompareTest)
        for checkbox in [self.checkBox_antenna1, self.checkBox_antenna2, self.checkBox_antenna3, self.checkBox_antenna4]:
            checkbox.Bind(wx.EVT_CHECKBOX, self.oncheckBoxTelnet)
        self._set_telnet_controls()
        self._set_compare_test_controls()
        threading.Thread(target=print_iter, args=(), daemon=True).start()
        # self.button_start_client.Enable()

    def close_support_tool(self, event):
        try:
            if 'conn_wifi_thread' in dir(self) or 'start_client_thread' in dir(
                    self) or 'connect_server_thread' in dir(
                self) or 'start_roaming_thread' in dir(
                self):
                self.stop_client()
        except:
            pass
        try:
            if 'start_server_thread' in dir(self):
                self.stop_server()
        except:
            pass

        # 保存report_subdir参数
        try:
            report_subdir = self.text_report_subdir.GetValue()
            rs = read_text_file(init_txt)
            with open(init_txt, 'w', encoding='utf-8', newline='\n') as f:
                for v in rs.split('\n'):
                    if 'report_subdir' in v:
                        f.write(f"report_subdir='{report_subdir}'\n")
                    else:
                        f.write(v + '\n')
        except:
            pass
        # try:
        #     self.web.driver_quit()
        # except:
        #     pass
        wx.Exit()  # 关闭窗口

    '''页面元素操作'''

    def _oper_ele(self, *args):
        for arg in args[1]:
            if args[0] == 'Hide':
                arg.Hide()
            elif args[0] == 'Show':
                arg.Show()
            elif args[0] == 'Enable':
                arg.Enable()
            elif args[0] == 'Disable':
                arg.Disable()

    def oncheckBox24(self, event):
        if self.checkBox_24g.IsChecked():
            self._oper_ele('Show', self.ism24_l)
        else:
            self._oper_ele('Hide', self.ism24_l)
        self.client_left.Layout()

    def oncheckBox5(self, event):
        if self.checkBox_5g.IsChecked():
            self._oper_ele('Show', self.ism5_l)
        else:
            self._oper_ele('Hide', self.ism5_l)
        self.client_left.Layout()
        
    def oncheckBox6(self, event):
        if self.checkBox_6g.IsChecked():
            self._oper_ele('Show', self.ism6_l)
        else:
            self._oper_ele('Hide', self.ism6_l)
        self.client_left.Layout()

    def oncheckBoxTelnet(self, event):
        self._set_telnet_controls()

    def oncheckBoxCompareTest(self, event):
        self._set_compare_test_controls()

    def _set_telnet_controls(self):
        controls = [
            self.text_telnet_host,
            self.text_telnet_port,
            self.text_telnet_username,
            self.text_telnet_password,
            self.text_telnet_prompt,
            self.text_telnet_apply_cmds,
            self.text_telnet_restore_cmds,
            self.text_telnet_auto_initial_cmds,
            self.text_telnet_auto_restore_cmds,
            self.checkBox_antenna1,
            self.checkBox_antenna2,
            self.checkBox_antenna3,
            self.checkBox_antenna4,
            self.button_test_telnet,
        ]
        if self.checkBox_telnet_enable.IsChecked():
            self._oper_ele('Enable', controls)
        else:
            self._oper_ele('Disable', controls)
        antenna_controls = [
            (self.checkBox_antenna1, self.text_antenna1_cmds),
            (self.checkBox_antenna2, self.text_antenna2_cmds),
            (self.checkBox_antenna3, self.text_antenna3_cmds),
            (self.checkBox_antenna4, self.text_antenna4_cmds),
        ]
        telnet_enabled = self.checkBox_telnet_enable.IsChecked()
        for checkbox, text_ctrl in antenna_controls:
            if telnet_enabled and checkbox.IsChecked():
                self._oper_ele('Enable', [text_ctrl])
            else:
                self._oper_ele('Disable', [text_ctrl])

    def _set_compare_test_controls(self):
        controls = [
            self.text_compare_onu_ip,
            self.text_compare_ssid24,
            self.text_compare_psw24,
            self.text_compare_ssid5,
            self.text_compare_psw5,
            self.text_compare_ssid6,
            self.text_compare_psw6,
        ]
        if self.checkBox_compare_test_enable.IsChecked():
            self._oper_ele('Enable', controls)
        else:
            self._oper_ele('Disable', controls)

    def set_args_write(self, event):
        self._oper_ele('Enable', self.rtime_info4)

    def set_args_onlyread(self, event):
        self._oper_ele('Disable', self.rtime_info4)

    def _parse_telnet_commands(self, text):
        return [line.strip() for line in text.splitlines() if line.strip()]

    def _truncate_telnet_output(self, text, max_len=600):
        text = text.replace('\r', '').strip()
        if len(text) <= max_len:
            return text
        return text[:max_len] + ' ...<truncated>'

    def _sanitize_path_component(self, value):
        value = str(value).strip()
        value = re.sub(r'[\\/:*?"<>|]+', '_', value)
        value = value.replace('->', '_to_').replace('→', '_to_')
        value = re.sub(r'\s+', '_', value)
        value = re.sub(r'_+', '_', value)
        return value.strip('_') or 'unknown'

    def _init_iperf_json_capture(self, report_path, xls_time, mode='point'):
        self.iperf_json_dir = ''
        if not self.save_iperf_json:
            return
        dir_name = f'iperf_json_{mode}_{xls_time}'
        self.iperf_json_dir = os.path.join(report_path, dir_name)
        os.makedirs(self.iperf_json_dir, exist_ok=True)
        print2('iperf JSON目录', os.path.abspath(self.iperf_json_dir))

    def _init_monitor_capture(self, report_path, xls_time, mode='point'):
        self.monitor_dir = ''
        if not getattr(self, 'is_iperf', False):
            return
        self.monitor_dir = os.path.join(report_path, f'monitor_{mode}_{xls_time}')
        os.makedirs(self.monitor_dir, exist_ok=True)
        print2('监控采样目录', os.path.abspath(self.monitor_dir))

    def _begin_iperf_monitor(self, direction, try_index=1):
        if not getattr(self, 'monitor_dir', ''):
            return None
        try:
            from monitor.stage_runner import StageMonitorSession, build_monitor_prefix
            point = getattr(self, 'current_display_name', '') or 'point'
            band = self.iperf_test_dic.get('频段', getattr(self, 'band', ''))
            stage = getattr(self, 'current_test_stage', '') or 'stage'
            device = getattr(self, 'current_device_label', '') or getattr(self, 'onu_ip', '')
            prefix = build_monitor_prefix([
                point, band, direction or 'bidir', f'try{try_index}',
                stage, device, time.strftime('%H%M%S'),
            ])
            title = f'{point} {band} {direction} try{try_index} {stage}'.strip()
            session = StageMonitorSession(
                output_dir=self.monitor_dir,
                prefix=prefix,
                telnet_cfg=getattr(self, 'telnet_config', None),
                band=band,
                title=title,
                meta={
                    'point': point,
                    'band': band,
                    'direction': direction or 'bidir',
                    'round': try_index,
                    'stage': stage,
                    'device': device,
                    'ssid': getattr(self, 'ssid', '') or self.iperf_test_dic.get('测试SSID', ''),
                    'client_nic_name': getattr(self, 'client_nic_name', ''),
                    'antenna_scheme': getattr(self, 'current_antenna_scheme', '') or stage,
                    'negotiated_mbps': self.iperf_test_dic.get('网卡协商速率(Mbps)', ''),
                },
            )
            session.start()
            print2('监控采样已启动', prefix)
            return session
        except Exception:
            print2('监控采样启动失败', traceback.format_exc())
            return None

    def _finalize_monitor_summary(self):
        """测速结束后，基于 monitor 目录生成汇总表/对比图。"""
        monitor_dir = getattr(self, 'monitor_dir', '')
        if not monitor_dir or not os.path.isdir(monitor_dir):
            return {}
        try:
            from monitor.summary_builder import build_monitor_dir_summary
            result = build_monitor_dir_summary(
                monitor_dir,
                prefix='monitor_campaign',
                title='同点位监控汇总对比',
            )
            if result:
                print2('监控汇总已生成', result)
            return result
        except Exception:
            print2('监控汇总生成失败', traceback.format_exc())
            return {}

    def _end_iperf_monitor(self, session, log_text=''):
        if not session:
            return
        try:
            intervals = []
            if log_text:
                intervals = self.ipe_c.extract_interval_points(log_text, sym='SUM')
            result = session.stop(iperf_intervals=intervals)
            print2('监控采样已结束', result)
            antenna_events = result.get('antenna_events') or []
            if antenna_events:
                print2('天线切换次数', len(antenna_events))
        except Exception:
            print2('监控采样结束失败', traceback.format_exc())
            try:
                session.stop()
            except Exception:
                pass

    def _build_iperf_json_path(self, mode, direction, try_index=1, display_name='', stage_name='',
                               cycle_num='', source_side='client', start_name='', end_name='',
                               timestamp=None):
        if not self.save_iperf_json or not self.iperf_json_dir:
            return ''
        timestamp = timestamp or time.strftime('%y%m%d_%H%M%S')
        parts = [mode]
        device_token = (
            getattr(self, 'current_device_label', '') or
            getattr(self, 'current_device_name', '') or
            getattr(self, 'onu_ip', '')
        )
        if device_token:
            parts.extend(['device', self._sanitize_path_component(device_token)])
        if display_name:
            parts.extend(['point', self._sanitize_path_component(display_name)])
        if start_name or end_name:
            parts.extend([
                self._sanitize_path_component(start_name or 'start'),
                'to',
                self._sanitize_path_component(end_name or 'end'),
            ])
        if cycle_num not in ['', None]:
            parts.extend(['cycle', str(cycle_num)])
        if stage_name:
            parts.extend(['stage', self._sanitize_path_component(stage_name)])
        parts.extend([
            'dir', self._sanitize_path_component(direction or 'bidir'),
            'try', str(try_index),
            'src', self._sanitize_path_component(source_side),
            timestamp,
        ])
        return os.path.join(self.iperf_json_dir, '_'.join(parts) + '.json')

    def _build_iperf_json_metadata(self, mode, direction, try_index=1, display_name='', stage_name='',
                                   cycle_num='', source_side='client', start_name='', end_name=''):
        return {
            'mode': mode,
            'direction': direction or 'bidir',
            'try_index': try_index,
            'display_name': display_name,
            'start_name': start_name,
            'end_name': end_name,
            'stage_name': stage_name,
            'cycle_num': cycle_num,
            'source_side': source_side,
            'band': self.iperf_test_dic.get('频段', getattr(self, 'band', '')),
            'device_label': getattr(self, 'current_device_label', ''),
            'device_name': getattr(self, 'current_device_name', ''),
            'device_ip': getattr(self, 'onu_ip', ''),
            'device_ssid': getattr(self, 'ssid', ''),
            'report_subdir': getattr(self, 'report_subdir', ''),
            'client_nic_name': getattr(self, 'client_nic_name', ''),
            'stream_time': getattr(self, 'stream_time', ''),
            'iperf_args': getattr(self, 'iperf_args', ''),
            'created_at': time.strftime('%Y-%m-%d %H:%M:%S'),
        }

    def _save_iperf_json_sidecar(self, log_text, sym, mode, direction, try_index=1, display_name='',
                                 stage_name='', cycle_num='', source_side='client', start_name='',
                                 end_name=''):
        if not self.save_iperf_json or not log_text:
            return ''
        json_path = self._build_iperf_json_path(
            mode=mode,
            direction=direction,
            try_index=try_index,
            display_name=display_name,
            stage_name=stage_name,
            cycle_num=cycle_num,
            source_side=source_side,
            start_name=start_name,
            end_name=end_name,
        )
        metadata = self._build_iperf_json_metadata(
            mode=mode,
            direction=direction,
            try_index=try_index,
            display_name=display_name,
            stage_name=stage_name,
            cycle_num=cycle_num,
            source_side=source_side,
            start_name=start_name,
            end_name=end_name,
        )
        try:
            if self.ipe_c.export_intervals_json(log_text, json_path, sym=sym, metadata=metadata):
                print2('iperf JSON已保存', os.path.abspath(json_path))
                return json_path
            print2('iperf JSON未保存，未解析到interval数据', metadata)
        except Exception:
            print2('保存iperf JSON失败', traceback.format_exc())
        return ''

    def _run_iperf_json_batch_analysis(self):
        if not self.save_iperf_json or not self.iperf_json_dir or not os.path.isdir(self.iperf_json_dir):
            return {}
        try:
            from iperf_curve_analyzer import batch_analyze_directory
        except Exception:
            print2('加载iperf批量分析模块失败', traceback.format_exc())
            return {}
        try:
            result = batch_analyze_directory(self.iperf_json_dir)
            if result:
                print2('iperf批量汇总完成', result)
            return result
        except Exception:
            print2('iperf批量汇总失败', traceback.format_exc())
            return {}

    def _is_skip_robot(self):
        checked = False
        try:
            checked = self.checkBox_skip_robot.IsChecked()
        except Exception:
            checked = False
        return checked or is_skip_robot_enabled(getattr(self, 'skip_robot', False))

    def _sync_skip_robot_settings(self):
        self.skip_robot = self._is_skip_robot()
        try:
            point = self.text_skip_robot_point.GetValue()
        except Exception:
            point = getattr(self, 'skip_robot_point', '工位点')
        self.skip_robot_point = normalize_skip_point(point)

    def _sync_iperf_directions(self):
        enable_rx = True
        enable_tx = True
        try:
            enable_rx = self.checkBox_iperf_rx.IsChecked()
            enable_tx = self.checkBox_iperf_tx.IsChecked()
        except Exception:
            enable_rx = bool(getattr(self, 'iperf_rx_enable', True))
            enable_tx = bool(getattr(self, 'iperf_tx_enable', True))
        self.iperf_rx_enable = enable_rx
        self.iperf_tx_enable = enable_tx
        self.iperf_directions = resolve_iperf_directions(enable_rx, enable_tx)

    def _selected_iperf_directions(self, requested=''):
        enable_rx = bool(getattr(self, 'iperf_rx_enable', True))
        enable_tx = bool(getattr(self, 'iperf_tx_enable', True))
        return resolve_iperf_directions(enable_rx, enable_tx, requested=requested)

    def _apply_skip_robot_poi_lists(self):
        """跳过机器人移动，但按界面点位清单模拟多点（便于汇总折线）。"""
        mapping = resolve_skip_robot_poi_lists(
            getattr(self, 'skip_robot_point', '工位点'),
            room=getattr(self, 'room_test_pois', []),
            distance=getattr(self, 'distance_test_pois', []),
            circle=getattr(self, 'circle_test_pois', []),
        )
        self.room_test_pois = mapping['room_test_pois']
        self.distance_test_pois = mapping['distance_test_pois']
        self.circle_test_pois = mapping['circle_test_pois']
        total = count_skip_robot_pois(mapping)
        if mapping.get('mode') == 'single_point':
            self.skip_robot_point = mapping['distance_test_pois'][0]
            print2(f'skip_robot=1，点位列表为空，回退单点: {self.skip_robot_point}')
        else:
            print2(
                f'skip_robot=1，按地图点位模拟共 {total} 个'
                f'（穿墙{len(self.room_test_pois)}/'
                f'长距离{len(self.distance_test_pois)}/'
                f'拐角{len(self.circle_test_pois)}），不移动机器人'
            )

    def _get_poi_dicts_for_names(self, names):
        if self._is_skip_robot():
            return build_fake_poi_dicts(names)
        return self.robot.get_poi_by_names(names)

    def _robot_move_and_wait(self, poi_dict, mode=0):
        """移动并等待到达；skip_robot 时直接视为已到位。"""
        if self._is_skip_robot():
            name = poi_dict.get('metadata', {}).get('display_name', '')
            print2(f'skip_robot=1，跳过移动，当前位置视为 {name}')
            return True
        self.robot.move_robot(poi_dict, mode=mode)
        self.robot.get_robot_statu()
        return True

    def _robot_init_or_skip(self):
        if self._is_skip_robot():
            print2('skip_robot=1，跳过机器人初始化')
            return True
        self.robot.robot_init()
        return True

    def _robot_gohome_or_skip(self):
        if self._is_skip_robot():
            print2('skip_robot=1，跳过回桩')
            return
        self.robot.gohome()
        self.robot.get_robot_statu()

    def _parse_poi_list(self, text, field_name):
        text = text.strip()
        if not text:
            return []
        try:
            value = ast.literal_eval(text)
        except Exception:
            raise ValueError(f'{field_name}格式错误{text},请用英文符号')
        if not isinstance(value, list):
            raise ValueError(f'{field_name}格式错误{text},请用列表')
        return value

    def _build_test_devices(self):
        devices = [
            {
                'label': 'A',
                'name': '设备A',
                'onu_ip': self.text_onu_ip.GetValue().strip(),
                'bands': {
                    '24': {'ssid': self.text_ssid24.GetValue(), 'psw': self.text_psw24.GetValue()},
                    '5': {'ssid': self.text_ssid5.GetValue(), 'psw': self.text_psw5.GetValue()},
                    '6': {'ssid': self.text_ssid6.GetValue(), 'psw': self.text_psw6.GetValue()},
                }
            }
        ]
        if not self.checkBox_compare_test_enable.IsChecked():
            return devices
        compare_onu_ip = self.text_compare_onu_ip.GetValue().strip()
        compare_band_values = {
            '24': {'ssid': self.text_compare_ssid24.GetValue(), 'psw': self.text_compare_psw24.GetValue()},
            '5': {'ssid': self.text_compare_ssid5.GetValue(), 'psw': self.text_compare_psw5.GetValue()},
            '6': {'ssid': self.text_compare_ssid6.GetValue(), 'psw': self.text_compare_psw6.GetValue()},
        }
        if compare_onu_ip or any(v['ssid'].strip() or v['psw'].strip() for v in compare_band_values.values()):
            devices.append({
                'label': 'B',
                'name': '设备B',
                'onu_ip': compare_onu_ip,
                'bands': compare_band_values,
            })
        return devices

    def _validate_test_devices(self, devices, enabled_bands):
        if not devices:
            raise ValueError('未读取到测试设备配置')
        for device in devices:
            if not device['onu_ip']:
                raise ValueError(f"{device['name']} ONU IP不能为空")
            for band in enabled_bands:
                band_cfg = device['bands'][band]
                if not band_cfg['ssid'].strip():
                    raise ValueError(f"{device['name']} 请填写{band}G ssid名称")
                if not band_cfg['psw'].strip():
                    raise ValueError(f"{device['name']} 请填写{band}G 密码")

    def _create_device_runtime_state(self):
        return {
            'send_liu_list': [],
            'recept_liu_list': [],
            'stage_stats': {
                '原始': {'send': [], 'recv': []},
                '改参后': {'send': [], 'recv': []},
            },
            'point_scheme_records': [],
            'current_antenna_scheme': '',
            'current_is_auto_scheme': '',
            'liu_test_d': {'average_send': [], 'average_recept': [], 'max_send': [], 'max_recept': []},
            'last_line': None,
        }

    def _restore_device_runtime_state(self, runtime_state):
        self.send_liu_list = runtime_state['send_liu_list']
        self.recept_liu_list = runtime_state['recept_liu_list']
        self.stage_stats = runtime_state['stage_stats']
        self.point_scheme_records = runtime_state['point_scheme_records']
        self.current_antenna_scheme = runtime_state['current_antenna_scheme']
        self.current_is_auto_scheme = runtime_state['current_is_auto_scheme']
        self.liu_test_d = runtime_state['liu_test_d']
        self.line = runtime_state.get('last_line')

    def _save_device_runtime_state(self, runtime_state):
        runtime_state['send_liu_list'] = self.send_liu_list
        runtime_state['recept_liu_list'] = self.recept_liu_list
        runtime_state['stage_stats'] = self.stage_stats
        runtime_state['point_scheme_records'] = self.point_scheme_records
        runtime_state['current_antenna_scheme'] = self.current_antenna_scheme
        runtime_state['current_is_auto_scheme'] = self.current_is_auto_scheme
        runtime_state['liu_test_d'] = self.liu_test_d
        runtime_state['last_line'] = getattr(self, 'line', None)

    def _load_test_device_context(self, device_cfg, band):
        band_cfg = device_cfg['bands'][band]
        self.current_device = device_cfg
        self.current_device_label = device_cfg['label']
        self.current_device_name = device_cfg['name']
        self.current_device_band = band
        self.onu_ip = device_cfg['onu_ip']
        self.ssid = band_cfg['ssid']
        self.psw = band_cfg['psw']
        self.ssid_text = f'ssid{band}'
        self.psw_text = f'psw{band}'
        self.han.data_d[self.ssid_text] = self.ssid
        self.han.data_d[self.psw_text] = self.psw
        self.iperf_test_dic['测试设备'] = self.current_device_name
        self.iperf_test_dic['测试设备IP'] = self.onu_ip
        self.iperf_test_dic['测试SSID'] = self.ssid
        if self.is_ping:
            self.ping_test_dic['测试设备'] = self.current_device_name
            self.ping_test_dic['测试设备IP'] = self.onu_ip
            self.ping_test_dic['测试SSID'] = self.ssid
        self.text_wifi.SetValue(self.ssid)
        try:
            current_seg_ip = self.reg.get_sameSeg_ip(self.onu_ip)
            if current_seg_ip:
                self.iperf_c_ip = current_seg_ip
        except Exception:
            pass
        self.rem_c.send_data(onu_ip=self.onu_ip)

    def _set_band_runtime_config(self, band, config):
        self.band = band
        self.iperf_test_dic['频段'] = config['label']
        self.ping_test_dic['频段'] = config['label']

    def _get_active_test_devices(self):
        if self.is_iperf:
            return self.test_devices
        return self.test_devices[:1]

    def _get_antenna_scheme_inputs(self):
        return [
            ('天线1', self.checkBox_antenna1.IsChecked(), self.text_antenna1_cmds.GetValue()),
            ('天线2', self.checkBox_antenna2.IsChecked(), self.text_antenna2_cmds.GetValue()),
            ('天线3', self.checkBox_antenna3.IsChecked(), self.text_antenna3_cmds.GetValue()),
            ('天线4', self.checkBox_antenna4.IsChecked(), self.text_antenna4_cmds.GetValue()),
        ]

    def _get_telnet_config(self, require_restore=True):
        config = {
            'enabled': self.checkBox_telnet_enable.IsChecked() and self.is_iperf,
            'host': self.text_telnet_host.GetValue().strip(),
            'port': self.text_telnet_port.GetValue().strip(),
            'username': self.text_telnet_username.GetValue().strip(),
            'password': self.text_telnet_password.GetValue(),
            'prompt': self.text_telnet_prompt.GetValue().strip() or '#',
            'apply_cmds': self._parse_telnet_commands(self.text_telnet_apply_cmds.GetValue()),
            'restore_cmds': self._parse_telnet_commands(self.text_telnet_restore_cmds.GetValue()),
            'auto_initial_cmds': self._parse_telnet_commands(self.text_telnet_auto_initial_cmds.GetValue()),
            'auto_restore_cmds': self._parse_telnet_commands(self.text_telnet_auto_restore_cmds.GetValue()),
            'mode': 'disabled',
            'antenna_schemes': [],
        }
        if not config['enabled']:
            return config
        if not config['host']:
            raise Exception('请填写Telnet IP')
        try:
            config['port'] = int(config['port'])
        except Exception:
            raise Exception('Telnet 端口必须为数字')
        selected_schemes = []
        for name, enabled, raw_text in self._get_antenna_scheme_inputs():
            cmds = self._parse_telnet_commands(raw_text)
            if enabled:
                if not cmds:
                    raise Exception(f'请至少填写一条{name}命令')
                selected_schemes.append({'name': name, 'cmds': cmds})
        if selected_schemes:
            if not config['auto_initial_cmds']:
                raise Exception('请至少填写一条Auto-初始命令')
            if require_restore and not config['auto_restore_cmds']:
                raise Exception('请至少填写一条Auto-回切命令')
            config['mode'] = 'antenna'
            config['antenna_schemes'] = selected_schemes
            return config
        if not config['apply_cmds']:
            raise Exception('请至少填写一条Telnet配置命令')
        if require_restore and not config['restore_cmds']:
            raise Exception('请至少填写一条Telnet还原命令')
        config['mode'] = 'legacy'
        return config

    def _run_telnet_commands(self, commands, action_name):
        config = self.telnet_config
        print2(f'Telnet {action_name}开始，目标 {config["host"]}:{config["port"]}')
        self.telnet.connect(
            config['host'],
            config['port'],
            config['username'],
            config['password'],
            config['prompt'],
        )
        try:
            for cmd in commands:
                cmd = cmd.strip()
                if not cmd:
                    continue
                print2(f'Telnet执行命令: {cmd}')
                try:
                    output = self.telnet.run_command(cmd)
                except Exception as e:
                    print2(f'Telnet命令失败: {cmd} -> {e}')
                    raise Exception(f'Telnet命令失败: {cmd} -> {e}')
                print2(f'Telnet返回: {self._truncate_telnet_output(output)}')
        finally:
            self.telnet.close()
        print2(f'Telnet {action_name}完成')

    def test_telnet(self, event):
        threading.Thread(target=self._test_telnet_worker, daemon=True).start()

    def _test_telnet_worker(self):
        old_is_iperf = getattr(self, 'is_iperf', False)
        try:
            self.is_iperf = True
            self.telnet_config = self._get_telnet_config()
            if self.telnet_config.get('mode') == 'antenna':
                self._run_telnet_commands(self.telnet_config['auto_initial_cmds'], 'Auto-初始验证')
                for scheme in self.telnet_config['antenna_schemes']:
                    self._run_telnet_commands(scheme['cmds'], f'{scheme["name"]}验证')
                self._run_telnet_commands(self.telnet_config['auto_restore_cmds'], 'Auto-回切验证')
            else:
                self._run_telnet_commands(self.telnet_config['apply_cmds'], '配置验证')
                self._run_telnet_commands(self.telnet_config['restore_cmds'], '还原验证')
            wx.CallAfter(wx.MessageBox, 'Telnet连接和命令验证成功')
        except Exception as e:
            print2(traceback.format_exc())
            wx.CallAfter(wx.MessageBox, f'Telnet验证失败: {e}')
        finally:
            self.is_iperf = old_is_iperf

    '''公共部分'''

    def _must_mess(self, text_l, var_l='', panel='client'):
        for i in range(len(text_l)):
            if not var_l[i]:
                t = '请填写%s页面%s后再运行' % (panel, text_l[i])
                wx.MessageBox(t)
                return False  # 未填写必填项
        return True

    def _button_ctrl(func):
        @wraps(func)  # 使func.__name__返回的仍是传入的方法，而不是wrapper
        def wrapper(self, *args, **kwargs):
            # print2('button_ctrl', func.__name__, '\n')
            if func.__name__ == 'conn_wifi' or func.__name__ == 'connect_server' or \
                    func.__name__ == 'start_client' or func.__name__ == 'start_roaming':
                sys.stdout = self.text_log_client
                if func.__name__ == 'conn_wifi':
                    button0 = self.button_conn_wifi
                    # self.button_start_client.Disable()
                    button0.SetLabel('running...')
                elif func.__name__ == 'connect_server':
                    button0 = self.button_connect_server
                elif func.__name__ == 'start_client':
                    button0 = self.button_start_client
                    self.button_conn_wifi.Disable()
                    self.button_test_args.Disable()
                    button0.SetLabel('running...')
                elif func.__name__ == 'start_roaming':
                    button0 = self.button_start_roaming
                    self.button_conn_wifi.Disable()
                    self.button_test_args.Disable()
                    button0.SetLabel('running...')
                button1 = self.button_stop_client
                button1.Enable()
                button0.Disable()
                try:
                    func(self, *args, **kwargs)
                    # button1.Disable()
                except Exception as e:
                    # button1.Disable()
                    # print2(func.__name__, e)
                    # if self.web.check_driver():
                    #     self._ignore_error(self.web.driver_quit)
                    if 'HTTPConnectionPool' not in str(e):
                        print2('not HTTPConnectionPool %s' % e)
                        print2(traceback.format_exc())
                        wx.MessageBox(str(e))
                finally:
                    button0.Enable()
                    if func.__name__ == 'start_client':
                        self.button_conn_wifi.Enable()
                        self.button_test_args.Enable()
                    if func.__name__ == 'conn_wifi':
                        self.button_conn_wifi.SetLabel(self.args_old_label)
                    elif func.__name__ == 'start_client':
                        self.button_start_client.SetLabel(self.start_old_label)
                    elif func.__name__ == 'start_roaming':
                        self.button_start_roaming.SetLabel(self.roaming_old_label)
                        self.button_conn_wifi.Enable()
                        self.button_test_args.Enable()

            elif func.__name__ == 'stop_client':
                sys.stdout = self.text_log_client
                self.button_stop_client.Disable()
                try:
                    func(self, *args, **kwargs)
                except:
                    print2(traceback.format_exc())
                    raise Exception('stop_client error')
                finally:
                    if 'args_old_label' in dir(self):
                        self.button_conn_wifi.SetLabel(self.args_old_label)
                    if 'start_old_label' in dir(self):
                        self.button_start_client.SetLabel(self.start_old_label)
                    self.button_start_roaming.SetLabel(self.roaming_old_label)
                    self.button_connect_server.Enable()
                    if self.connect_server_tag:
                        self.button_conn_wifi.Enable()
                        self.button_start_roaming.Enable()
                    if self.args_tag and self.connect_server_tag:
                        self.button_start_client.Enable()
                        self.button_start_roaming.Enable()
                    if self.args_tag:
                        self.button_conn_wifi.Enable()
                        self.button_test_args.Enable()
                    self.button_stop_client.Enable()
                    self.button_test_args.Enable()
            elif func.__name__ in ['start_server','start_roaming']:
                sys.stdout = self.text_log_server
                if func.__name__ == 'start_server':
                    button0 = self.button_start_server
                else:
                    button0 = self.button_start_roaming
                button1 = self.button_stop_server
                button1.Enable()
                button0.Disable()
                try:
                    if not func(self, *args, **kwargs):
                        button0.Enable()
                        button1.Disable()
                except Exception as e:
                    button0.Enable()
                    button1.Disable()
                    print2(e)
                    wx.MessageBox(str(e))
            elif func.__name__ == 'stop_server':
                sys.stdout = self.text_log_server
                self.button_stop_server.Disable()
                func(self, *args, **kwargs)
                self.button_start_server.Enable()
                self.button_start_roaming.Enable()

        return wrapper

    '''服务端功能操作'''

    @start_thread()
    @_button_ctrl
    def start_server(self, event):
        # if not is_admin():
        #     wx.MessageBox('需要以管理员权限打开')
        #     return
        try:
            self.server_PC = self.text_server_PC.GetValue()
            nic_name_server = self.choice_nic_name_server.GetValue()
            remote_port = self.text_remote_port.GetValue()

            if not self._must_mess(['server PC'], [self.server_PC], 'param'):
                return False
            rs = read_text_file(init_txt)
            with open(init_txt, 'w', encoding='utf-8', newline='\n') as f:
                for v in rs.split('\n'):
                    if 'server_pc' in v:
                        f.write(f"server_pc='{self.server_PC}'")
                    elif 'server_port' in v:
                        f.write(f"server_port='{remote_port}'")
                    else:
                        f.write(v)
                    f.write('\n')
            print2('%s...\n' % self.button_start_server.GetLabel())
            # 传递参数给服务端
            d = {'nic_name_server': nic_name_server, 'server_path': os.getcwd()}
            # 修改wifi网卡为静态ip，后面可以进行iperf打流p
            self.rem_s.start_remote_server(self.server_PC, remote_port, d, self.text_log_server)
        except:
            print2(traceback.format_exc())
            raise

    @_button_ctrl
    def stop_server(self, event=''):
        if event:
            print2('%s...\n' % self.button_stop_server.GetLabel())
        else:
            sys.stdout = self.oldstdout
        self.rem_s.stop_remote_server()
        if 'start_server_thread' in dir(self):
            self._ignore_error(stop_thread, self.start_server_thread)
        if event:
            print2('服务端已停止运行\n')

    def nic_name_server_choice(self, event):
        event.Skip()

    def refresh_nic_server(self, event=''):
        # 服务端要获取有线网卡
        try:
            if event:
                self.text_log_server.AppendText('刷新网卡\n')
            self.reg.get_nic_obj(NetEnabled=True)
            self.nic_name_server_l = self.reg.get_nic()
            self.choice_nic_name_server.Set(self.nic_name_server_l[::-1])
            for i, v in enumerate(self.nic_name_server_l[::-1]):
                if 'usb' in v.lower():
                    self.choice_nic_name_server.SetSelection(i)
                    return
            self.choice_nic_name_server.SetSelection(0)
        except:
            print2(traceback.format_exc())

    def refresh_nic_client(self, event=''):
        # 机器人机常见：WMI 慢/卡死或扫不到 USB；下拉框以 pywifi 为准（连接 WiFi 同源）
        from mylib.nic_name_util import is_wireless_nic_name, pick_preferred_nic_index

        try:
            if event:
                print2('%s...\n' % self.button_refresh_nic_client.GetLabel())
            pywifi_names = [
                n for n in self._list_pywifi_nic_names() if is_wireless_nic_name(n)
            ]
            print2('pywifi网卡:', pywifi_names if pywifi_names else '(空)')
            # 机器人机 WMI 易卡；pywifi 已有结果时不再等 WMI
            wmi_names = []
            if not pywifi_names:
                wmi_names = self._list_wmi_wireless_names(timeout_sec=4)
                print2('WMI无线网卡:', wmi_names if wmi_names else '(空)')
            merged = []
            for name in list(pywifi_names) + list(wmi_names):
                if name and name not in merged:
                    merged.append(name)
            self.nic_name_client_d = {n: 0 for n in merged}
            names = list(reversed(merged))
            self._apply_client_nic_choices(names)
            print2('无线网卡列表:', names if names else '(空)')
            idx = pick_preferred_nic_index(names)
            if idx >= 0:
                self.choice_nic_name_client.SetSelection(idx)
                print2('当前选中网卡:', names[idx])
            elif event:
                wx.MessageBox('未检测到无线网卡，请检查驱动或是否被禁用')
            print2('网卡已刷新')
        except Exception:
            print2(traceback.format_exc())
            if event:
                wx.MessageBox('刷新网卡失败，请看客户端日志')

    def _apply_client_nic_choices(self, names):
        """先组好列表再写入下拉，避免中途 Clear 后异常导致空白。"""
        ctrl = self.choice_nic_name_client
        ctrl.Clear()
        for name in names or []:
            ctrl.Append(name)

    def _list_pywifi_nic_names(self):
        """与 conn_wifi 相同来源，机器人上 Ugreen USB 走这条最稳。"""
        try:
            import pywifi
            return [i._raw_obj.get('name', '') for i in pywifi.PyWiFi().interfaces()]
        except Exception as e:
            print2('读取 pywifi 网卡失败', e)
            return []

    def _list_wmi_wireless_names(self, timeout_sec=4):
        """WMI 在部分机器人机上会卡住，超时则放弃，不影响下拉刷新。"""
        import threading
        try:
            import pythoncom
        except Exception as e:
            print2('pythoncom 不可用，跳过 WMI', e)
            return []

        result = {'names': [], 'error': None}

        def worker():
            try:
                pythoncom.CoInitialize()
                self.reg.get_nic_obj(physical_only=False)
                result['names'] = list((self.reg.get_wireless_nic() or {}).keys())
            except Exception as e:
                result['error'] = e
            finally:
                try:
                    pythoncom.CoUninitialize()
                except Exception:
                    pass

        th = threading.Thread(target=worker, daemon=True)
        th.start()
        th.join(max(1, int(timeout_sec)))
        if th.is_alive():
            print2(f'WMI刷新超时({timeout_sec}s)，仅使用 pywifi 列表')
            return []
        if result['error']:
            print2('WMI刷新网卡失败', result['error'])
            return []
        return result['names']

    def clear_log(self, event):
        self.text_log.SetValue('')

    '''客户端功能操作'''

    def _log_c(self, value):
        self.text_log_client.AppendText(value)

    def _set_s_maxWifiPro(self):
        '''如果远程不是最大的wifi协议，修改为最大'''
        # cur_d = self.rem_c.run_server('get_nic_curr_data')
        if 'access_registry' not in dir(self.han):
            self.han.connect_reg()
        cur_d = self.han.get_nic_curr_data()
        # cur_d = self._rem_c_more('get_nic_curr_data', timeout=30)
        print2('cur_d', cur_d)
        d = {}
        '''根据当前结果获取远程电脑的文本'''
        for k in self.all_wireless_mode.keys():
            for i in self.all_wireless_mode[k]:
                # print2('12345678',i[0],cur_d[k][1])
                if i[0] == cur_d[k][1]:
                    d[k] = i  # {'IEEE11nMode': ['2', '802.11ac', 1], 'WirelessMode': ['17', '1. 5GHz 802.11a', 1]}
        print2(d)
        print2('远程客户端当前无线模式为: %s %s' % (d['WirelessMode'][1], d['IEEE11nMode'][1]))
        a = str(max(int(v[0]) for v in self.all_wireless_mode['WirelessMode']))  # 获取值最大的
        a = [v for v in self.all_wireless_mode['WirelessMode'] if v[0] == a][0]
        b = str(max(int(v[0]) for v in self.all_wireless_mode['IEEE11nMode']))  # 获取值最大的
        b = [v for v in self.all_wireless_mode['IEEE11nMode'] if v[0] == b][0]
        if cur_d['WirelessMode'][1] != a[0] or cur_d['IEEE11nMode'][1] != b[0]:
            if cur_d['WirelessMode'][0] != a[0]:
                print2('设置802.11a/b/g 无线模式为%s' % a[1])
            if cur_d['IEEE11nMode'][0] != b[0]:
                print2('设置802.11n/ac/ax 无线模式为%s' % b[1])
            self._set_wifi_pro(a, b, True)
        else:
            print2('当前网卡配置已是最大，无需修改')
            # self.text_WirelessMode.SetValue(d['WirelessMode'][1])
            # self.text_IEEE11nMode.SetValue(d['IEEE11nMode'][1])
            self.iperf_test_dic['wifi网卡配置1'] = d['WirelessMode'][1]
            self.iperf_test_dic['wifi网卡配置2'] = d['IEEE11nMode'][1]
        self.wifi_pro_max = {'WirelessMode': d['WirelessMode'][1], 'IEEE11nMode': d['IEEE11nMode'][1]}

    def _wx_choose(self, text):
        '''弹出用户输入框并获取输入值'''
        dlg = wx.MessageDialog(None, text, 'Message', wx.YES_NO)
        if dlg.ShowModal() == wx.ID_YES:
            dlg.Destroy()
            return True
        else:
            dlg.Destroy()
            return False

    def test_args(self, event):
        print2('%s...\n' % self.button_test_args.GetLabel())
        sys.stdout = self.text_log_client
        self.button_test_args.Disable()
        try:
            self._sync_skip_robot_settings()
            if self._is_skip_robot():
                print2('skip_robot=1，跳过参数页回桩验证')
            else:
                if 'test_pois_rs' not in dir(self.robot):
                    self.robot.robot_init()
                self._robot_gohome_or_skip()
        except:
            print2(f'机器人回桩失败,{traceback.format_exc()}')
        self.button_test_args.Enable()


    @start_thread()
    @_button_ctrl
    @err_print
    def start_client(self, event):
        if not is_admin():
            print2('需要以管理员权限打开')
            wx.MessageBox('需要以管理员权限打开')
            return
        self.stop_tag = False
        self.han.wi.stop_tag = False
        print2('%s...\n' % self.start_old_label)
        self.text_start_time.SetValue(time.strftime("%H:%M:%S"))
        # self.onu_wifi_pro5 = "axacna"
        self.onu_ip = self.text_onu_ip.GetValue()
        self.compare_onu_ip = self.text_compare_onu_ip.GetValue().strip()
        self.compare_test_enable = self.checkBox_compare_test_enable.IsChecked()
        self.angle_fixed = self.checkBox_angle_fixed.IsChecked()
        if self.angle_fixed:
            print2('机器人固定角度')
            self.robot.flag = ["with_yaw"]
        else:
            print2('机器人随机角度')
            self.robot.flag = []
        self.client_nic_name = self.choice_nic_name_client.GetValue()
        self.han.data_d['desc'] = self.client_nic_name
        # print2('lclclclclc', self.client_nic_name)
        self.reg.get_nic_obj(physical_only=False)
        self.reg.set_nic_desc(self.client_nic_name)
        self.reg.get_nic_depend_desc()
        try:
            self.iperf_c_ip = self.reg.get_sameSeg_ip(self.onu_ip)
        except:
            t = f'请配置{self.client_nic_name}网卡的onu ip网段ip后，点击刷新网卡，再运行'
            print2(t)
            raise Exception(t)
        if not self.iperf_c_ip:
            seen = getattr(self.reg.nicConfig, 'IPAddress', None) if getattr(self.reg, 'nicConfig', None) else None
            seg = '.'.join(str(self.onu_ip).split('.')[:3]) + '.x'
            t = (
                '%s 网卡找不到和%s同网段的ip。WMI地址=%s。'
                '请确认该网卡 IPv4 为 %s，管理员权限运行后重试'
            ) % (self.choice_nic_name_client.GetValue(), self.onu_ip, seen, seg)
            raise Exception(t)
        self.infinite_loop = self.checkBox_infinite_loop.IsChecked()
        self.returnBatteryPercentage = self.text_returnBatteryPercentage.GetValue()
        try:
            self.returnBatteryPercentage = float(self.returnBatteryPercentage)
            if not 5<=self.returnBatteryPercentage<100:
                raise
        except:
            t = '电量回桩电量请填写5-99的数字'
            print2(t)
            wx.MessageBox(t)
            return

        self.leaveBatteryPercentage = self.text_leaveBatteryPercentage.GetValue()
        try:
            self.leaveBatteryPercentage = float(self.leaveBatteryPercentage)
            if not 5 < self.leaveBatteryPercentage <= 100:
                raise
        except:
            t = '电量离桩电量请填写6-100的数字'
            print2(t)
            wx.MessageBox(t)
            return

        self.segment_ping_params = self.text_segment_ping_params.GetValue()
        self.full_ping_params = self.text_full_ping_params.GetValue()

        checkBox_24g = self.checkBox_24g.IsChecked()
        self.ssid24 = self.text_ssid24.GetValue()
        checkBox_5g = self.checkBox_5g.IsChecked()
        self.ssid5 = self.text_ssid5.GetValue()
        checkBox_6g = self.checkBox_6g.IsChecked()
        self.ssid6 = self.text_ssid6.GetValue()
        enabled_bands = [band for band, checked in [('24', checkBox_24g), ('5', checkBox_5g), ('6', checkBox_6g)] if checked]
        if not enabled_bands:
            wx.MessageBox('2.4g / 5g / 6g 至少勾选一个')
            return
        self.test_devices = self._build_test_devices()
        try:
            self._validate_test_devices(self.test_devices, enabled_bands)
        except ValueError as e:
            wx.MessageBox(str(e))
            return

        self.is_ping = self.checkBox_ping.IsChecked()
        self.is_iperf = self.checkBox_iperf.IsChecked()
        if not self.is_ping and not self.is_iperf:
            t = 'ping和iperf至少勾选一个'
            print2(t)
            wx.MessageBox(t)
            return
        self._sync_iperf_directions()
        if self.is_iperf and not self.iperf_directions:
            t = 'iperf 打流方向请至少勾选 RX 或 TX'
            print2(t)
            wx.MessageBox(t)
            return
        xls_time = time.strftime('%y%m%d_%H%M%S')
        # 获取报告子目录
        self.report_subdir = self.text_report_subdir.GetValue()
        report_path = f'report/{self.report_subdir}'
        if not os.path.exists(report_path):
            os.mkdir(report_path)
        if self.is_ping:
            self.ping_xlsName = f'{report_path}/ping_report%s.xls' % xls_time
            print2('ping测试日志文件路径', self.ping_xlsName)
        if self.is_iperf:
            self.iperf_xlsName = f'{report_path}/iperf_report%s.xls' % xls_time
            print2('iperf打流日志文件路径', self.iperf_xlsName)
            print2(f'iperf打流方向: {direction_label(self.iperf_directions)}')
        self.save_iperf_json = self.checkBox_save_iperf_json.IsChecked() and self.is_iperf
        self._init_iperf_json_capture(report_path, xls_time, mode='point')
        self._init_monitor_capture(report_path, xls_time, mode='point')

        self.stream_time = self.text_stream_time.GetValue()
        print2(f'每次打流时间{self.stream_time}秒')
        self.iperf_port = self.text_iperf_port.GetValue()
        self.psw24 = self.text_psw24.GetValue()
        self.psw5 = self.text_psw5.GetValue()
        self.psw6 = self.text_psw6.GetValue()
        self.compare_ssid24 = self.text_compare_ssid24.GetValue()
        self.compare_psw24 = self.text_compare_psw24.GetValue()
        self.compare_ssid5 = self.text_compare_ssid5.GetValue()
        self.compare_psw5 = self.text_compare_psw5.GetValue()
        self.compare_ssid6 = self.text_compare_ssid6.GetValue()
        self.compare_psw6 = self.text_compare_psw6.GetValue()
        # self.web.psw24 = self.psw24
        # self.web.psw5 = self.psw5
        self.iperf_args = self.text_iperf_args.GetValue()
        if not self._must_mess(['stream time', 'iperf port'],
                               [self.stream_time, self.iperf_port], 'param'):
            return False
        try:
            self.telnet_config = self._get_telnet_config()
        except Exception as e:
            print2(str(e))
            wx.MessageBox(str(e))
            return
        self.ipe_c.set_iperf_port(self.iperf_port)
        self.rem_c.send_data(iperf_port=self.iperf_port)
        self.rem_c.send_data(onu_ip=self.onu_ip)
        if 'client_nic_name' not in dir(self):
            self.client_nic_name = self.choice_nic_name_client.GetValue()
        self._rem_c_more1(self.han.set_nic, self.client_nic_name)

        self.room_test_pois = self.text_room_test_pois.GetValue()
        self.distance_test_pois = self.text_distance_test_pois.GetValue()
        self.circle_test_pois = self.text_circle_test_pois.GetValue()
        try:
            self.room_test_pois = self._parse_poi_list(self.room_test_pois, '穿墙测试点')
        except ValueError as e:
            wx.MessageBox(str(e))
            return

        print2(f'穿墙测试点: {self.room_test_pois}')

        try:
            self.distance_test_pois = self._parse_poi_list(self.distance_test_pois, '长距离测试点')
        except ValueError as e:
            wx.MessageBox(str(e))
            return

        print2(f'长距离测试点: {self.distance_test_pois}')

        try:
            self.circle_test_pois = self._parse_poi_list(self.circle_test_pois, '拐角测试点')
        except ValueError as e:
            wx.MessageBox(str(e))
            return
        print2(f'拐角测试点: {self.circle_test_pois}')
        self._sync_skip_robot_settings()

        l1 = ['wpa', 'wpa2', 'wpa3']
        self.start_encrypt = self.text_encryption.GetValue()
        en_tag = False
        for w in l1:
            if w in self.start_encrypt.lower():
                en_tag = True
        if not en_tag:
            wx.MessageBox(f'加密方式请填写onu wifi的当前加密方式，否则会造成wifi连接失败')
            return
        self.iperf_test_num = int(self.text_iperf_test_num.GetValue())
        init_txt_d = {
            'ssid24':self.ssid24,
            'psw24': self.psw24,
            'ssid5':self.ssid5,
            'psw5':self.psw5,
            'ssid6': self.ssid6,
            'psw6': self.psw6,
            'onu_ip':self.onu_ip,
            'compare_test_enable': ['1' if self.checkBox_compare_test_enable.IsChecked() else '0'][0],
            'compare_onu_ip': self.compare_onu_ip,
            'compare_ssid24': self.compare_ssid24,
            'compare_psw24': self.compare_psw24,
            'compare_ssid5': self.compare_ssid5,
            'compare_psw5': self.compare_psw5,
            'compare_ssid6': self.compare_ssid6,
            'compare_psw6': self.compare_psw6,
            'stream_time':self.stream_time,
            'encry':self.start_encrypt,
            'iperf_port' : self.iperf_port,
            'server_pc':self.server_PC ,
            'server_port' :self.remote_port,
            'iperf_args' : self.iperf_args,
            'save_iperf_json': ['1' if self.checkBox_save_iperf_json.IsChecked() else '0'][0],
            'iperf_rx': ['1' if self.checkBox_iperf_rx.IsChecked() else '0'][0],
            'iperf_tx': ['1' if self.checkBox_iperf_tx.IsChecked() else '0'][0],
            'telnet_enable': ['1' if self.checkBox_telnet_enable.IsChecked() else '0'][0],
            'telnet_host': self.text_telnet_host.GetValue().strip(),
            'telnet_port': self.text_telnet_port.GetValue().strip(),
            'telnet_username': self.text_telnet_username.GetValue().strip(),
            'telnet_password': self.text_telnet_password.GetValue(),
            'telnet_prompt': self.text_telnet_prompt.GetValue().strip() or '#',
            'telnet_apply_cmds': self.text_telnet_apply_cmds.GetValue(),
            'telnet_restore_cmds': self.text_telnet_restore_cmds.GetValue(),
            'telnet_auto_initial_cmds': self.text_telnet_auto_initial_cmds.GetValue(),
            'telnet_auto_restore_cmds': self.text_telnet_auto_restore_cmds.GetValue(),
            'antenna1_enable': ['1' if self.checkBox_antenna1.IsChecked() else '0'][0],
            'antenna1_cmds': self.text_antenna1_cmds.GetValue(),
            'antenna2_enable': ['1' if self.checkBox_antenna2.IsChecked() else '0'][0],
            'antenna2_cmds': self.text_antenna2_cmds.GetValue(),
            'antenna3_enable': ['1' if self.checkBox_antenna3.IsChecked() else '0'][0],
            'antenna3_cmds': self.text_antenna3_cmds.GetValue(),
            'antenna4_enable': ['1' if self.checkBox_antenna4.IsChecked() else '0'][0],
            'antenna4_cmds': self.text_antenna4_cmds.GetValue(),
            'iperf_test_num' : self.iperf_test_num,
            'room_test_pois': self.room_test_pois,
            'distance_test_pois':self.distance_test_pois,
            'circle_test_pois':self.circle_test_pois,
            'end_gohome':['1' if self.checkBox_gohome.IsChecked() else '0'][0],
            'angle_fixed':['1' if self.checkBox_angle_fixed.IsChecked() else '0'][0],
            'ping':['1' if self.checkBox_ping.IsChecked() else '0'][0],
            'iperf':['1' if self.checkBox_iperf.IsChecked() else '0'][0],
            'infinite_loop':['1' if self.checkBox_infinite_loop.IsChecked() else '0'][0],
            'skip_robot':['1' if self._is_skip_robot() else '0'][0],
            'skip_robot_point': self.skip_robot_point,
            'returnBatteryPercentage': int(self.returnBatteryPercentage),
            'leaveBatteryPercentage':int(self.leaveBatteryPercentage),
            'segment_ping_params': self.segment_ping_params,
            'full_ping_params':self.full_ping_params
        }
        rs = read_text_file(init_txt)

        with open(init_txt, 'w', encoding='utf-8', newline='\n') as f:
            written_keys = set()
            for v in rs.split('\n'):
                is_tag = False
                for k in sorted(init_txt_d.keys(), key=len, reverse=True):
                    if k == 'ping':
                        continue
                    stripped = v.strip()
                    if not (stripped.startswith(f'{k}=') or stripped.startswith(f'#{k}')):
                        continue
                    if k in ['room_test_pois', 'distance_test_pois', 'circle_test_pois']:
                        if '#' not in v:
                            f.write(f'#{k}参考值{eval(k)}\n')
                            f.write(f"{k}={init_txt_d[k]}\n")
                    else:
                        if k in ['telnet_enable', 'telnet_host', 'telnet_port', 'telnet_username',
                                 'telnet_password', 'telnet_prompt', 'telnet_apply_cmds',
                                 'telnet_restore_cmds', 'telnet_auto_initial_cmds',
                                 'telnet_auto_restore_cmds', 'antenna1_enable', 'antenna1_cmds',
                                 'antenna2_enable', 'antenna2_cmds', 'antenna3_enable',
                                 'antenna3_cmds', 'antenna4_enable', 'antenna4_cmds']:
                            f.write(f"{k}={repr(init_txt_d[k])}\n")
                        else:
                            f.write(f"{k}='{init_txt_d[k]}'\n")
                    written_keys.add(k)
                    is_tag = True
                    break
                if not is_tag:
                    f.write(v+'\n')
            for k, value in init_txt_d.items():
                if k in written_keys:
                    continue
                if k in ['room_test_pois', 'distance_test_pois', 'circle_test_pois']:
                    f.write(f"{k}={value}\n")
                elif k in ['telnet_enable', 'telnet_host', 'telnet_port', 'telnet_username',
                           'telnet_password', 'telnet_prompt', 'telnet_apply_cmds',
                           'telnet_restore_cmds', 'telnet_auto_initial_cmds',
                           'telnet_auto_restore_cmds', 'antenna1_enable', 'antenna1_cmds',
                           'antenna2_enable', 'antenna2_cmds', 'antenna3_enable',
                           'antenna3_cmds', 'antenna4_enable', 'antenna4_cmds']:
                    f.write(f"{k}={repr(value)}\n")
                else:
                    f.write(f"{k}='{value}'\n")

        if self._is_skip_robot():
            self._apply_skip_robot_poi_lists()
            print2(f'穿墙测试点: {self.room_test_pois}')
            print2(f'长距离测试点: {self.distance_test_pois}')
            print2(f'拐角测试点: {self.circle_test_pois}')

        if self.is_iperf:
            try:
                self.exc.set_file(self.iperf_xlsName, sheetName)
            except:
                self.exc.create_file(self.iperf_xlsName, sheetName)
                self.exc.set_file(self.iperf_xlsName, sheetName)
            self.exc.get_write_obj()
            self.title_d = {}
            for i in range(len(iperf_title_l)):
                self.exc.write_value(1, i, iperf_title_l[i], back=True)
                self.title_d[iperf_title_l[i]] = i
            self.exc.write_value(0, 0, '测试员', back=True)
            self.exc.write_value(0, 2, '打流软件', back=True)
            self.exc.write_value(0, 3, 'iperf3')
            self.exc.write_value(0, 4, '测试电脑WiFi网卡', back=True)
            self.exc.write_value(0, 5, self.client_nic_name)
            # 读取ping测试时间（仅单独ping测试时使用）
        if self.is_ping and not self.is_iperf:
            self.ping_time = self.text_ping_time.GetValue()
            try:
                self.ping_time = int(self.ping_time)
                if self.ping_time <= 0:
                    wx.MessageBox("ping测试时间必须大于0秒")
                    return
                print2(f'单独ping测试时间: {self.ping_time}秒')
            except ValueError:
                wx.MessageBox("ping测试时间必须为数字")
                return
        elif self.is_iperf and self.is_ping:
            print2('同时测试模式：ping时间将跟随iperf测试时间')

        if self.is_ping:
            try:
                self.ping_exc.set_file(self.ping_xlsName, sheetName)
            except:
                self.ping_exc.create_file(self.ping_xlsName, sheetName)
                self.ping_exc.set_file(self.ping_xlsName, sheetName)
            self.ping_exc.get_write_obj()
            self.ping_title_d = {}
            for i in range(len(ping_title_l)):
                self.ping_exc.write_value(1, i, ping_title_l[i], back=True)
                self.ping_title_d[ping_title_l[i]] = i
            self.ping_exc.write_value(0, 0, '测试员', back=True)
            self.ping_exc.write_value(0, 2, '测试电脑WiFi网卡', back=True)
            self.ping_exc.write_value(0, 3, self.client_nic_name)
        
        if self._is_skip_robot():
            self._robot_init_or_skip()
        else:
            self.robot.robot_init()
            fail_pois = []
            for v in self.room_test_pois+self.circle_test_pois+self.distance_test_pois:
                if v not in self.robot.display_name_list:
                    fail_pois.append(v)
            if fail_pois:
                t=f'测试点中，机器人地图星标点不存在{fail_pois}，请检查，当前星标点有'
                print2(t)
                groups = self.robot.group_by_prefix(self.robot.display_name_list)
                for i, (prefix, items) in enumerate(groups.items(), 1):
                    print2(f"{items}")
                    print2()
                wx.MessageBox(f'{t} {self.robot.display_name_list}')
                return

        if checkBox_24g:
            text = '24'
        elif checkBox_5g:
            text = '5'
        elif checkBox_6g:
            text = '6'
        first_device = self.test_devices[0]
        self._load_test_device_context(first_device, text)
        if not self.first_conn(text):
            return

        self.iperf_test_dic['加密方式'] = self.start_encrypt

        # 频段配置字典
        band_configs = {
            '24': {'check': checkBox_24g, 'label': '2.4G'},
            '5': {'check': checkBox_5g, 'label': '5G'},
            '6': {'check': checkBox_6g, 'label': '6G'}
        }


        if self.infinite_loop:
            print2('无限循环测试')

            while not self.stop_tag:
                for band, config in band_configs.items():
                    if config['check']:
                        self._set_band_runtime_config(band, config)
                        self._load_test_device_context(self.test_devices[0], band)
                        if not self.first_conn(band):
                            print2(f'切频段连接失败，跳过{band}G当前轮测试')
                            continue
                        conn_tag = False
                        cur_conn_wifi_name = self.han.wi.get_wifi_conn_name()
                        if cur_conn_wifi_name and cur_conn_wifi_name != self.ssid:
                            self.han.delete_wifi_profile(cur_conn_wifi_name)
                            conn_tag=True
                        elif cur_conn_wifi_name == self.ssid:
                            print2(f'已连接上{self.ssid}')
                        if conn_tag:
                        # print2(self.han.wi.get_wifi_power_with_retry(self.ssid))
                            for i in range(5):
                                if self.stop_tag:
                                    return
                                if self.start_encrypt == 'wpa3':
                                    if self.han.connect_wifi_wpa3(self.ssid, self.psw, xml_name):
                                        break
                                else:
                                    self.han.connect_wifi(self.ssid, self.psw, self.start_encrypt)
                                try:
                                    rs = self.han.wi.get_wifi_conn_status(self.ssid)
                                    if rs[0]:
                                        break
                                except:
                                    print2(f'切换频段连接{self.ssid}失败，重试')
                            if self.han.conn_rs:
                                cur_wifi = self.han.wi.get_wifi_conn_name()
                                if cur_wifi != self.ssid:
                                    print2(f'{band}G 频段连接{self.ssid}失败')
                        if self.is_ping:
                            print2(f"开始{band}G全局ping")
                            ping_obj1.start(self.full_ping_params.split(' '))
                            self.full_ping_start_time = time.strftime("%H:%M:%S")

                        self._start_client(band)


                        if self.is_ping:
                            print2(f"停止{band}G全局ping并获取结果...")
                            full_ping_rs = ping_obj1.stop_and_get_result()
                            self.ping_test_dic['测试内容']='全程'
                            self.ping_test_dic['ping开始时间'] =self.full_ping_start_time
                            self.ping_test_dic['ping结束时间'] = time.strftime('%H:%M:%S')
                            self.ping_test_dic['发送包数'] = full_ping_rs['statistics']['packets_sent']
                            self.ping_test_dic['接收包数'] = full_ping_rs['statistics']['packets_received']
                            self.ping_test_dic['丢包率%'] = full_ping_rs['statistics']['packet_loss']
                            self.ping_test_dic['最小延迟(ms)'] = full_ping_rs['statistics']['min_rtt']
                            self.ping_test_dic['最大延迟(ms)'] = full_ping_rs['statistics']['max_rtt']
                            self.ping_test_dic['平均延迟(ms)'] = full_ping_rs['statistics']['avg_rtt']
                            self._write_ping_xls()
        else:
            print2('单次测试')

            for band, config in band_configs.items():
                if config['check']:
                    self._set_band_runtime_config(band, config)
                    self._load_test_device_context(self.test_devices[0], band)
                    if not self.first_conn(band):
                        print2(f'切频段连接失败，跳过{band}G当前轮测试')
                        continue

                    conn_tag = False
                    cur_conn_wifi_name = self.han.wi.get_wifi_conn_name()
                    if cur_conn_wifi_name and cur_conn_wifi_name != self.ssid:
                        self.han.delete_wifi_profile(cur_conn_wifi_name)
                        conn_tag = True
                    elif cur_conn_wifi_name == self.ssid:
                        print2(f'已连接上{self.ssid}')
                    if conn_tag:
                        # print2(self.han.wi.get_wifi_power_with_retry(self.ssid))
                        for i in range(5):
                            if self.stop_tag:
                                return
                            if self.start_encrypt == 'wpa3':
                                if self.han.connect_wifi_wpa3(self.ssid, self.psw, xml_name):
                                    break
                            else:
                                self.han.connect_wifi(self.ssid, self.psw, self.start_encrypt)
                            try:
                                if not self.han.conn_rs:
                                    rs = self.han.wi.get_wifi_conn_status(self.ssid)
                                else:
                                    rs = [True,'wpa3 conn success']
                                    self.sleep1(5)
                                if rs[0]:
                                    break
                            except:
                                print2(f'切换频段连接{self.ssid}失败，重试')
                        if not self.han.conn_rs:
                            cur_wifi = self.han.wi.get_wifi_conn_name()
                            if cur_wifi != self.ssid:
                                print2(f'{band}G 频段连接{self.ssid}失败')
                    if self.is_ping:
                        print2(f"开始{band}G全局ping")
                        ping_obj1.start(self.full_ping_params.split(' '))
                        self.full_ping_start_time = time.strftime("%H:%M:%S")
                    self._start_client(band)
                    if self.is_ping:
                        print2(f"停止{band}G全局ping并获取结果...")
                        full_ping_rs = ping_obj1.stop_and_get_result()
                        self.ping_test_dic['测试内容'] = '全程'
                        self.ping_test_dic['ping开始时间'] = self.full_ping_start_time
                        self.ping_test_dic['ping结束时间'] = time.strftime('%H:%M:%S')
                        self.ping_test_dic['发送包数'] = full_ping_rs['statistics']['packets_sent']
                        self.ping_test_dic['接收包数'] = full_ping_rs['statistics']['packets_received']
                        self.ping_test_dic['丢包率%'] = full_ping_rs['statistics']['packet_loss']
                        self.ping_test_dic['最小延迟(ms)'] = full_ping_rs['statistics']['min_rtt']
                        self.ping_test_dic['最大延迟(ms)'] = full_ping_rs['statistics']['max_rtt']
                        self.ping_test_dic['平均延迟(ms)'] = full_ping_rs['statistics']['avg_rtt']
                        self._write_ping_xls()

        # self.web.driver_quit()
        batch_result = {}
        monitor_summary = {}
        if self.is_iperf:
            batch_result = self._run_iperf_json_batch_analysis()
            monitor_summary = self._finalize_monitor_summary()
        self.button_conn_wifi.Enable()
        if self.is_iperf:
            t = f"本次测试已结束，iperf测试结果文件路径{os.path.abspath(self.exc.file_name)}"
            if self.save_iperf_json and self.iperf_json_dir:
                t += f"\niperf JSON目录：{os.path.abspath(self.iperf_json_dir)}"
            if batch_result.get('summary_csv'):
                t += f"\niperf JSON汇总：{batch_result['summary_csv']}"
            if batch_result.get('abnormal_csv'):
                t += f"\n异常样本汇总：{batch_result['abnormal_csv']}"
            if batch_result.get('overview_grouped_csv'):
                t += f"\niperf JSON分组汇总：{batch_result['overview_grouped_csv']}"
            if batch_result.get('overview_avg_png'):
                t += f"\niperf 总览图：{batch_result['overview_avg_png']}"
            if batch_result.get('overview_abnormal_png'):
                t += f"\niperf 异常图：{batch_result['overview_abnormal_png']}"
            if monitor_summary.get('summary_png'):
                t += f"\n监控对比汇总图：{monitor_summary['summary_png']}"
            if monitor_summary.get('summary_csv'):
                t += f"\n监控对比汇总表：{monitor_summary['summary_csv']}"
            if monitor_summary.get('point_avg_csv'):
                t += f"\n点位平均速率表：{monitor_summary['point_avg_csv']}"
            if monitor_summary.get('antenna_usage_csv'):
                t += f"\n天线学习使用表：{monitor_summary['antenna_usage_csv']}"
            print2(t)
            print2(t)
        if self.is_ping:
            t = f"本次测试已结束，ping测试结果文件路径{os.path.abspath(self.ping_exc.file_name)}"
            print2(t)
        if not self.stop_tag:
            if self.checkBox_gohome.IsChecked():
                try:
                    print2('测试结束，机器人回桩')
                    self._robot_gohome_or_skip()
                except Exception:
                    print2(f'机器人回桩失败,{traceback.format_exc()}')
            else:
                print2('测试结束，机器人不回桩')
            wx.MessageBox(t)

    @start_thread()
    @_button_ctrl
    @err_print
    def start_roaming(self, event):
        """漫游测试：在机器人移动过程中持续打流，移动结束后记录平均速率"""
        if not is_admin():
            print2('需要以管理员权限打开')
            wx.MessageBox('需要以管理员权限打开')
            return
        self._sync_skip_robot_settings()
        if self._is_skip_robot():
            msg = 'skip_robot=1 时不支持漫游测试（需机器人移动），请取消跳过机器人后再试'
            print2(msg)
            wx.MessageBox(msg)
            return

        self.stop_tag = False
        self.han.wi.stop_tag = False
        print2('开始漫游测试...')
        self.text_start_time.SetValue(time.strftime("%H:%M:%S"))

        # 获取基础配置
        self.onu_ip = self.text_onu_ip.GetValue()
        self.client_nic_name = self.choice_nic_name_client.GetValue()
        self.roaming_speed = self.text_roaming_speed.GetValue()
        self.psw24 = self.text_psw24.GetValue()
        self.psw5 = self.text_psw5.GetValue()
        self.psw6 = self.text_psw6.GetValue()
        self.room_test_pois = self.text_room_test_pois.GetValue()
        self.distance_test_pois = self.text_distance_test_pois.GetValue()
        self.circle_test_pois = self.text_circle_test_pois.GetValue()
        self.returnBatteryPercentage = self.text_returnBatteryPercentage.GetValue()
        try:
            self.returnBatteryPercentage = float(self.returnBatteryPercentage)
            if not 5 <= self.returnBatteryPercentage < 100:
                raise
        except:
            t = '电量回桩电量请填写5-99的数字'
            print2(t)
            wx.MessageBox(t)
            return

        self.leaveBatteryPercentage = self.text_leaveBatteryPercentage.GetValue()
        try:
            self.leaveBatteryPercentage = float(self.leaveBatteryPercentage)
            if not 5 < self.leaveBatteryPercentage <= 100:
                raise
        except:
            t = '电量离桩电量请填写6-100的数字'
            print2(t)
            wx.MessageBox(t)
            return

        self.segment_ping_params = self.text_segment_ping_params.GetValue()
        self.full_ping_params = self.text_full_ping_params.GetValue()
        checkBox_24g = self.checkBox_24g.IsChecked()
        self.ssid24 = self.text_ssid24.GetValue()
        if checkBox_24g and not self.ssid24:
            wx.MessageBox('请填写2.4g ssid名称')
            return
        checkBox_5g = self.checkBox_5g.IsChecked()
        self.ssid5 = self.text_ssid5.GetValue()
        if checkBox_5g and not self.ssid5:
            wx.MessageBox('请填写5g ssid名称')
            return
        checkBox_6g = self.checkBox_6g.IsChecked()
        self.ssid6 = self.text_ssid6.GetValue()
        if checkBox_6g and not self.ssid6:
            wx.MessageBox('请填写6g ssid名称')
            return
        self.han.data_d['desc'] = self.client_nic_name
        self.han.wi.set_nic(self.client_nic_name)
        self.han.connect_reg()
        self.han.reg.get_nic_obj(physical_only=False)
        self.han.reg.set_nic_desc(self.client_nic_name)
        self.han.reg.get_nic_depend_desc()

        # 获取iperf客户端IP
        try:
            self.iperf_c_ip = self.han.reg.get_sameSeg_ip(self.onu_ip)
        except:
            t = f'请配置{self.client_nic_name}网卡的onu ip网段ip后，点击刷新网卡，再运行'
            print2(t)
            raise Exception(t)

        if not self.iperf_c_ip:
            t = '%s 网卡找不到和%s同网段的ip，请配置静态ip后刷新网卡再执行' % (self.client_nic_name, self.onu_ip)
            raise Exception(t)

        # 获取WiFi配置
        checkBox_24g = self.checkBox_24g.IsChecked()
        checkBox_5g = self.checkBox_5g.IsChecked()
        checkBox_6g = self.checkBox_6g.IsChecked()

        if not (checkBox_24g or checkBox_5g or checkBox_6g):
            wx.MessageBox('请至少选择一个频段')
            return

        # 确定使用的频段（优先使用5G）
        if checkBox_5g:
            self.ssid = self.text_ssid5.GetValue()
            self.psw = self.text_psw5.GetValue()
            self.band = '5G'
        elif checkBox_24g:
            self.ssid = self.text_ssid24.GetValue()
            self.psw = self.text_psw24.GetValue()
            self.band = '2.4G'
        elif checkBox_6g:
            self.ssid = self.text_ssid6.GetValue()
            self.psw = self.text_psw6.GetValue()
            self.band = '6G'

        if not self.ssid or not self.psw:
            wx.MessageBox('请填写所选频段的SSID和密码')
            return

        self.start_encrypt = self.text_encryption.GetValue()

        # 获取漫游测试点
        self.roaming_test_pois = self.text_roaming_test_pois.GetValue()
        try:
            self.roaming_test_pois = self._parse_poi_list(self.roaming_test_pois, '漫游测试点')
            if not isinstance(self.roaming_test_pois, list) or len(self.roaming_test_pois) < 2:
                wx.MessageBox('漫游测试点必须是至少包含2个点的列表')
                return
        except ValueError as e:
            wx.MessageBox(str(e))
            return



        # 获取iperf参数
        self.stream_time = self.text_stream_time.GetValue()
        self.iperf_port = self.text_iperf_port.GetValue()
        self.iperf_args = self.text_iperf_args.GetValue()
        self.save_iperf_json = self.checkBox_save_iperf_json.IsChecked()
        self._sync_iperf_directions()
        self.server_PC = self.text_server_PC.GetValue()
        self.infinite_loop = self.checkBox_infinite_loop.IsChecked()

        self.iperf_test_num = int(self.text_iperf_test_num.GetValue())
        self.compare_onu_ip = self.text_compare_onu_ip.GetValue().strip()
        self.compare_test_enable = self.checkBox_compare_test_enable.IsChecked()
        self.compare_ssid24 = self.text_compare_ssid24.GetValue()
        self.compare_psw24 = self.text_compare_psw24.GetValue()
        self.compare_ssid5 = self.text_compare_ssid5.GetValue()
        self.compare_psw5 = self.text_compare_psw5.GetValue()
        self.compare_ssid6 = self.text_compare_ssid6.GetValue()
        self.compare_psw6 = self.text_compare_psw6.GetValue()
        init_txt_d = {
            'ssid24': self.ssid24,
            'psw24': self.psw24,
            'ssid5': self.ssid5,
            'psw5': self.psw5,
            'ssid6': self.ssid6,
            'psw6': self.psw6,
            'onu_ip': self.onu_ip,
            'compare_test_enable': ['1' if self.checkBox_compare_test_enable.IsChecked() else '0'][0],
            'compare_onu_ip': self.compare_onu_ip,
            'compare_ssid24': self.compare_ssid24,
            'compare_psw24': self.compare_psw24,
            'compare_ssid5': self.compare_ssid5,
            'compare_psw5': self.compare_psw5,
            'compare_ssid6': self.compare_ssid6,
            'compare_psw6': self.compare_psw6,
            'stream_time': self.stream_time,
            'encry': self.start_encrypt,
            'iperf_port': self.iperf_port,
            'server_pc': self.server_PC,
            'server_port': self.remote_port,
            'iperf_args': self.iperf_args,
            'save_iperf_json': ['1' if self.checkBox_save_iperf_json.IsChecked() else '0'][0],
            'iperf_rx': ['1' if self.checkBox_iperf_rx.IsChecked() else '0'][0],
            'iperf_tx': ['1' if self.checkBox_iperf_tx.IsChecked() else '0'][0],
            'roaming_speed': self.roaming_speed,
            'iperf_test_num': self.iperf_test_num,
            'room_test_pois': self.room_test_pois,
            'distance_test_pois': self.distance_test_pois,
            'circle_test_pois': self.circle_test_pois,
            'roaming_test_pois': self.roaming_test_pois,
            'end_gohome': ['1' if self.checkBox_gohome.IsChecked() else '0'][0],
            'angle_fixed': ['1' if self.checkBox_angle_fixed.IsChecked() else '0'][0],
            'ping': ['1' if self.checkBox_ping.IsChecked() else '0'][0],
            'iperf': ['1' if self.checkBox_iperf.IsChecked() else '0'][0],
            'infinite_loop': ['1' if self.checkBox_infinite_loop.IsChecked() else '0'][0],
            'returnBatteryPercentage': int(self.returnBatteryPercentage),
            'leaveBatteryPercentage': int(self.leaveBatteryPercentage),
            'segment_ping_params': self.segment_ping_params,
            'full_ping_params': self.full_ping_params
        }
        rs = read_text_file(init_txt)

        with open(init_txt, 'w', encoding='utf-8', newline='\n') as f:
            for v in rs.split('\n'):
                is_tag = False
                for k in sorted(init_txt_d.keys(), key=len, reverse=True):
                    if k == 'ping':
                        continue
                    stripped = v.strip()
                    if not (stripped.startswith(f'{k}=') or stripped.startswith(f'#{k}')):
                        continue
                    if k in ['room_test_pois', 'distance_test_pois', 'circle_test_pois', 'roaming_test_pois']:
                        if '#' not in v:
                            f.write(f"{k}={init_txt_d[k]}\n")
                    else:
                        f.write(f"{k}='{init_txt_d[k]}'\n")
                    is_tag = True
                    break
                if not is_tag:
                    f.write(v + '\n')

        # 设置iperf端口
        self.ipe_c.set_iperf_port(self.iperf_port)
        self.rem_c.send_data(iperf_port=self.iperf_port)
        self.rem_c.send_data(onu_ip=self.onu_ip)



        # 初始化机器人
        self.robot.robot_init()

        # 验证测试点
        fail_pois = []
        for v in self.roaming_test_pois:
            if v not in self.robot.display_name_list:
                fail_pois.append(v)

        if fail_pois:
            t = f'测试点中，机器人地图星标点不存在{fail_pois}，请检查'
            print2(t)
            groups = self.robot.group_by_prefix(self.robot.display_name_list)
            for i, (prefix, items) in enumerate(groups.items(), 1):
                print2(f"{items}")
            wx.MessageBox(f'{t} {self.robot.display_name_list}')
            return

        # 连接WiFi
        self._connect_wifi_for_roaming()

        # 获取服务端iperf IP
        self._get_server_ipeIp()

        # 创建Excel文件
        xls_time = time.strftime('%y%m%d_%H%M%S')
        # 获取报告子目录
        self.report_subdir = self.text_report_subdir.GetValue()
        report_path = f'report/{self.report_subdir}'
        if not os.path.exists(report_path):
            os.mkdir(report_path)
        self.roaming_xlsName = f'{report_path}/roaming_report%s.xls' % xls_time
        print2('漫游测试日志文件路径', self.roaming_xlsName)
        self._init_iperf_json_capture(report_path, xls_time, mode='roaming')
        self._init_monitor_capture(report_path, xls_time, mode='roaming')

        # 设置Excel标题
        roaming_title_l = ['测试项', '起点', '终点', '频段',
                           'WIFI MAC', '平均WIFI发送(下载)(Mbps)', '平均WIFI接收(上传)(Mbps)',
                           # '最大WIFI发送(下载)(Mbps)', '最大WIFI接收(上传)(Mbps)',
                           # '最小WIFI发送(下载)(Mbps)', '最小WIFI接收(上传)(Mbps)',
                           '网卡协商速率(Mbps)', '加密方式', '移动时间(秒)', '写入时间']

        try:
            self.roaming_exc.set_file(self.roaming_xlsName, sheetName)
        except:
            self.roaming_exc.create_file(self.roaming_xlsName, sheetName)
            self.roaming_exc.set_file(self.roaming_xlsName, sheetName)

        self.roaming_exc.get_write_obj()
        self.roaming_title_d = {}
        for i in range(len(roaming_title_l)):
            self.roaming_exc.write_value(1, i, roaming_title_l[i], back=True)
            self.roaming_title_d[roaming_title_l[i]] = i

        self.roaming_exc.write_value(0, 0, '测试员', back=True)
        self.roaming_exc.write_value(0, 2, '漫游测试', back=True)
        self.roaming_exc.write_value(0, 3, 'iperf3')
        self.roaming_exc.write_value(0, 4, '测试电脑WiFi网卡', back=True)
        self.roaming_exc.write_value(0, 5, self.client_nic_name)

        # 开始漫游测试

        if self.infinite_loop:
            print2('无限循环漫游测试')

            while not self.stop_tag:
                self._roaming_test()
        else:
            print2('单次漫游测试')
            self._roaming_test()
        # self.roaming_exc.file_name = 'report/report/roaming_report260319_150628.xls'
        print2('生成曲线图')
        save_roaming_charts_png(self.roaming_exc.file_name)
        batch_result = self._run_iperf_json_batch_analysis()
        monitor_summary = self._finalize_monitor_summary()
        t = f'漫游测试完成，测试报告路径：{os.path.abspath(self.roaming_exc.file_name)}\n速率图片路径：{os.path.abspath(self.roaming_exc.file_name).replace(".xls",".png")}'
        if self.save_iperf_json and self.iperf_json_dir:
            t += f'\niperf JSON目录：{os.path.abspath(self.iperf_json_dir)}'
        if batch_result.get('summary_csv'):
            t += f"\niperf JSON汇总：{batch_result['summary_csv']}"
        if batch_result.get('abnormal_csv'):
            t += f"\n异常样本汇总：{batch_result['abnormal_csv']}"
        if batch_result.get('overview_grouped_csv'):
            t += f"\niperf JSON分组汇总：{batch_result['overview_grouped_csv']}"
        if batch_result.get('overview_avg_png'):
            t += f"\niperf 总览图：{batch_result['overview_avg_png']}"
        if batch_result.get('overview_abnormal_png'):
            t += f"\niperf 异常图：{batch_result['overview_abnormal_png']}"
        if monitor_summary.get('summary_png'):
            t += f"\n监控对比汇总图：{monitor_summary['summary_png']}"
        if monitor_summary.get('summary_csv'):
            t += f"\n监控对比汇总表：{monitor_summary['summary_csv']}"
        if monitor_summary.get('point_avg_csv'):
            t += f"\n点位平均速率表：{monitor_summary['point_avg_csv']}"
        if monitor_summary.get('antenna_usage_csv'):
            t += f"\n天线学习使用表：{monitor_summary['antenna_usage_csv']}"
        print2(t)
        if not self.stop_tag:
            if self.checkBox_gohome.IsChecked():
                try:
                    print2('测试结束，机器人回桩')
                    self._robot_gohome_or_skip()
                except Exception:
                    print2(f'机器人回桩失败,{traceback.format_exc()}')
            else:
                print2('测试结束，机器人不回桩')
        wx.MessageBox(t)

    def _connect_wifi_for_roaming(self):
        """漫游测试专用WiFi连接"""
        print2(f'开始连接WiFi: {self.ssid}')
        self.han.data_d['psw'] = self.psw
        self.han.data_d['ssid'] = self.ssid

        # 删除旧的WiFi配置
        cur_conn_wifi_name = self.han.wi.get_wifi_conn_name()
        if cur_conn_wifi_name and cur_conn_wifi_name != self.ssid:
            self.han.delete_wifi_profile(cur_conn_wifi_name)
        elif cur_conn_wifi_name and cur_conn_wifi_name == self.ssid:
            print2(f'{self.ssid}已连接')
        else:
            # 查找WiFi
            if not self._get_wifi_power():
                t = '查找wifi(%s)超时失败，停止运行，请检查' % self.ssid
                wx.MessageBox(t)
                raise Exception(t)

            # 连接WiFi
            for i in range(5):
                if self.stop_tag:
                    return
                if self.start_encrypt == 'wpa3':
                    if self.han.connect_wifi_wpa3(self.ssid, self.psw, xml_name):
                        break
                else:
                    self.han.connect_wifi(self.ssid, self.psw, self.start_encrypt)
                try:
                    if not self.han.conn_rs:
                        rs = self.han.wi.get_wifi_conn_status(self.ssid)
                    else:
                        rs = [True, 'wpa3 conn success']
                        self.sleep1(5)
                    if rs[0]:
                        break
                except:
                    print2(f'连接{self.ssid}失败，重试')

            # 检查连接结果
            cur_wifi = self.han.wi.get_wifi_conn_name()
            if cur_wifi != self.ssid:
                raise Exception(f'连接{self.ssid}失败')

        print2('WiFi连接成功')
        self.han.connect_reg()
        mac = self.han.wi.get_wifi_mac()
        print2(f'WiFi MAC地址: {mac}')

        # 获取网卡协商速率
        self.get_nic_max_speed()

    def _roaming_test(self):
        """执行漫游测试 - 在移动过程中持续打流"""
        # 获取所有测试点的坐标
        poi_dics = self.robot.get_poi_by_names(self.roaming_test_pois)

        # 遍历每个移动段（从点i到点i+1）
        for i in range(len(poi_dics) - 1):
            if self.stop_tag:
                return

            cur_batteryPercentage = self.robot.get_batteryPercentage()
            print2(f'机器人当前电量{cur_batteryPercentage}')
            if cur_batteryPercentage <= self.returnBatteryPercentage:
                print2(
                    f'电量{cur_batteryPercentage}低于机器人回桩电量{self.returnBatteryPercentage}，回桩，等待电量充至{self.leaveBatteryPercentage}后继续运行')
                self.robot.gohome()
                s = time.time()
                print2(f'充电中，1分钟查看一次电量，电量{cur_batteryPercentage}')
                while s - time.time() < 3600:
                    self.sleep1(60)
                    cur_batteryPercentage = self.robot.get_batteryPercentage()
                    if cur_batteryPercentage >= self.leaveBatteryPercentage:
                        print2(f'电量{cur_batteryPercentage}大于等于{self.leaveBatteryPercentage}，继续测试')
                        break
            check_pc_battery()

            start_point = poi_dics[i]
            end_point = poi_dics[i + 1]
            start_name = start_point['metadata']['display_name']
            end_name = end_point['metadata']['display_name']

            print2(f'\n====== 开始漫游段: {start_name} -> {end_name} ======')
            self.text_poi.SetValue(f'{start_name}->{end_name}')

            # # 获取起点功率
            # print2(f'获取起点{start_name}的WiFi功率')
            # power_start = self.han.get_wifi_power(self.ssid)
            # if power_start[0]:
            #     power_start_val = power_start[1]
            #     mac = power_start[3]
            #     print2(f'起点功率: {power_start_val} dBm')
            # else:
            #     power_start_val = '获取失败'
            #     mac = ''

            # 移动到起点（如果不是第一个点，可能已经在起点）
            if i == 0 or (i > 0 and self.roaming_test_pois[i] != self.roaming_test_pois[i - 1]):
                print2(f'移动到起点: {start_name}')
                self.robot.move_robot(start_point)
                try:
                    self.robot.get_robot_statu()
                except:
                    print2(f'移动到起点{start_name}失败')
                    continue
                print2(f'已到达起点{start_name}，等待3秒稳定连接...')
                self.sleep1(3)

            # 准备打流参数
            cmd = f'-t 36000 -b {self.roaming_speed} --bidir --logfile tmp.txt'

            # 开启iperf打流（使用长时间运行模式）
            print2(f'开始{start_name}->{end_name}段落的连续打流测试')

            # 启动双向打流线程
            self._connect_wifi_for_roaming()
            self._start_continuous_iperf_recept(cmd)

            # 记录移动开始时间
            move_start_time = time.time()

            # 开始移动机器人
            print2(f'机器人从{start_name}移动到{end_name}')
            self.robot.move_robot(end_point,mode=2)

            # 等待移动完成
            try:
                self.robot.get_robot_statu()
            except:
                print2(f'机器人从{start_name}移动到{end_name}失败')
                # 停止打流
                self._stop_continuous_iperf()
                continue

            # 移动完成，记录移动时间
            move_time = time.time() - move_start_time
            print2(f'移动完成，耗时: {move_time:.1f}秒')

            # 停止打流并获取结果
            self._stop_continuous_iperf()

            # 等待打流完成（让打流再持续一段时间，确保覆盖整个移动过程）
            # 解析并收集速率数据
            c_rs = self.ipe_c.get_txt_rs()
            print2('iperf client rs', c_rs)
            self._save_iperf_json_sidecar(
                c_rs,
                sym='RX-C',
                mode='roaming',
                direction='tx',
                try_index=1,
                stage_name='roaming',
                source_side='client',
                start_name=start_name,
                end_name=end_name,
            )
            try:
                avg_send = self.ipe_c.calculate_avg_bandwidth(c_rs, 'RX-C')  # wifi发送（下载）方向，机器人电脑接收速率
            except:
                avg_send = '无数据'
            s_rs = self._rem_c_more('get_iperf_s_txt_rs', timeout=10)
            print2('iperf server rs', s_rs)
            self._save_iperf_json_sidecar(
                s_rs,
                sym='RX-S',
                mode='roaming',
                direction='rx',
                try_index=1,
                stage_name='roaming',
                source_side='server',
                start_name=start_name,
                end_name=end_name,
            )
            try:
                avg_recv = self.ipe_c.calculate_avg_bandwidth(s_rs, 'RX-S')  # wifi接收（上传）方向，服务器接收速率
            except:
                avg_recv = '无数据'

            mac = self.han.wi.get_wifi_mac()
            # 记录结果
            roaming_dic = {
                '测试项': '漫游测试',
                '起点': start_name,
                '终点': end_name,
                '频段': self.band,
                # 'WIFI功率(起点)': power_start_val,
                # 'WIFI功率(终点)': power_end_val,
                'WIFI MAC': mac,
                '平均WIFI发送(下载)(Mbps)': avg_send,
                '平均WIFI接收(上传)(Mbps)': avg_recv,
                # '最大WIFI发送(下载)(Mbps)': max_send,
                # '最大WIFI接收(上传)(Mbps)': max_recv,
                # '最小WIFI发送(下载)(Mbps)': min_send,
                # '最小WIFI接收(上传)(Mbps)': min_recv,
                '网卡协商速率(Mbps)': self.iperf_test_dic.get('网卡协商速率(Mbps)', ''),
                '加密方式': self.start_encrypt,
                '移动时间(秒)': f'{move_time:.1f}'
            }

            # 写入Excel
            self._write_roaming_xls(roaming_dic)

            print2(f'段落 {start_name}->{end_name} 测试完成\n')


    def _start_continuous_iperf_recept(self, cmd):
        """启动持续接收方向打流（上传）"""
        try:
            self._rem_c_more('iperf_delete_s_process')
            self._rem_c_more('iperf_run_server','--logfile tmp.txt', self.iperf_s_ip)
        except:
            print2(traceback.format_exc())
            raise Exception('远程电脑开启iperf服务端失败')

        print2('远程电脑已开启iperf服务端')

        # 创建接收方向打流线程
        self.continuous_recept_thread = threading.Thread(
            target=self.ipe_c.run_client,
            args=(self.iperf_c_ip, self.iperf_s_ip, cmd,),
            daemon=True
        )
        self.continuous_recept_thread.start()

        # 等待打流启动
        self.sleep1(3)



    def _start_continuous_iperf_send(self, cmd, rate_list):
        """启动持续发送方向打流（下载）"""
        try:
            self._rem_c_more('iperf_delete_s_process')
            self._rem_c_more('iperf_run_server', self.iperf_s_ip)
        except:
            print2(traceback.format_exc())
            raise Exception('远程电脑开启iperf服务端失败')

        print2('远程电脑已开启iperf服务端')

        # 创建发送方向打流线程
        self.continuous_send_thread = threading.Thread(
            target=self._run_continuous_iperf_send,
            args=(cmd, rate_list),
            daemon=True
        )
        self.continuous_send_thread.start()

        # 等待打流启动
        self.sleep1(3)

    def _run_continuous_iperf_send(self, cmd, rate_list):
        """运行持续发送方向打流并收集速率数据"""
        print2('发送方向打流开始')

        # 运行iperf客户端（发送方向，加-R参数）
        self.ipe_c.run_client(self.iperf_c_ip, self.iperf_s_ip, cmd + ' -R')

        # 解析并收集速率数据
        rs = self.ipe_c.get_rs()
        print2('roaming send client rs', rs)
        rates = self._extract_iperf_rates(rs)
        rate_list.extend(rates)

        print2(f'发送方向打流结束，收集到{len(rates)}个速率样本')

    def _extract_iperf_rates(self, iperf_output):
        """从iperf输出中提取所有速率数据"""
        rates = []
        lines = iperf_output.split('\n')

        for line in lines:
            # 匹配格式如: [SUM]   0.00-1.00   sec  112 MBytes  940 Mbits/sec
            if 'SUM' in line and 'Mbits/sec' in line:
                try:
                    # 提取速率值
                    parts = line.split()
                    for i, part in enumerate(parts):
                        if 'Mbits/sec' in part:
                            rate_str = parts[i - 1]
                            # 去除可能的特殊字符
                            rate_str = rate_str.replace(',', '').strip()
                            rate = float(rate_str)
                            rates.append(rate)
                            break
                except:
                    continue

        return rates

    def _stop_continuous_iperf(self):
        """停止持续打流"""
        print2('停止持续打流...')

        # 停止iperf客户端进程
        try:
            self.ipe_c.delete_process_window()
        except:
            pass

        # 等待线程结束
        if hasattr(self, 'continuous_recept_thread') and self.continuous_recept_thread.is_alive():
            try:
                self.continuous_recept_thread.join(timeout=5)
            except:
                pass

        print2('持续打流已停止')

    def _write_roaming_xls(self, data_dic):
        """将漫游测试结果写入Excel"""
        self.roaming_exc.set_file(self.roaming_exc.file_name, sheetName)
        line = self.roaming_exc.get_max_lines()
        data_dic['写入时间'] = time.strftime('%y%m%d %H:%M:%S')
        print2('roaming_data_dic',data_dic)
        for key, value in data_dic.items():
            if key in self.roaming_title_d:
                # 速率字段特殊处理
                if key in ['平均WIFI发送(下载)(Mbps)', '平均WIFI接收(上传)(Mbps)']:
                           # '最大WIFI发送(下载)(Mbps)', '最大WIFI接收(上传)(Mbps)',
                           # '最小WIFI发送(下载)(Mbps)', '最小WIFI接收(上传)(Mbps)'
                    if isinstance(value, (int, float)):
                        # 如果速率低于协商速率的一半，标红
                        if value < data_dic.get('网卡协商速率(Mbps)', 0) / 2:
                            self.roaming_exc.write_value(line, self.roaming_title_d[key], f'{value:.2f}', red=True)
                        else:
                            self.roaming_exc.write_value(line, self.roaming_title_d[key], f'{value:.2f}')
                    else:
                        self.roaming_exc.write_value(line, self.roaming_title_d[key], value)
                else:
                    self.roaming_exc.write_value(line, self.roaming_title_d[key], value)

    def check_cur_wifi_name(self):
        cur_conn_wifi_name = self.han.wi.get_wifi_conn_name()
        if cur_conn_wifi_name and cur_conn_wifi_name != self.ssid:
            t = f'当前{self.client_nic_name}连接的wifi名为{cur_conn_wifi_name},不是{self.ssid}，删除wifi后重新连接'
            print2(t)
            self.han.delete_wifi_profile(cur_conn_wifi_name)
            return None
        else:
            return cur_conn_wifi_name

    def _get_wifi_connect_timeout(self):
        return 180

    def _get_wifi_status_wait_timeout(self):
        return 45

    def conn_check_wifi(self, display_name):
        rs = self.check_cur_wifi_name()
        if rs:
            return rs
        connect_timeout = self._get_wifi_connect_timeout()
        if self._conn_wifi_more(self.ssid_text, self.start_encrypt, timeout=connect_timeout):
            print2(f'在{display_name}位置，连接wifi {self.ssid}成功')
        else:
            t = f'在{display_name}位置连接wifi失败({connect_timeout}s)，ssid: {self.ssid}'
            print2(t)
        return self.check_cur_wifi_name()

    def first_conn(self,text='24'):
        # self._set_s_maxWifiPro()
        if self.stop_tag:
            return
        print2(f'开始{text}G wifi测试')
        if getattr(self, 'current_device', None):
            self._load_test_device_context(self.current_device, text)
        else:
            self.ssid = eval(f"self.ssid{text}")
            self.ssid_text = f'ssid{text}'
            self.psw = eval(f"self.psw{text}")
            self.psw_text = f'psw{text}'
        self.text_wifi.SetValue(self.ssid)
        # self.text_channelWidth.SetValue(self.iperf_test_dic['频宽(MHz)'])
        # self.text_channelNumber.SetValue(self.iperf_test_dic['信道'])
        # self.cur_en = self.iperf_test_dic['加密方式']

        if self.start_encrypt == 'None':
            self.han.data_d[self.psw_text] = None
        else:
            self.han.data_d[self.psw_text] = self.psw
        connect_timeout = self._get_wifi_connect_timeout()
        cur_conn_wifi_name = self.han.wi.get_wifi_conn_name()
        if cur_conn_wifi_name != self.ssid:
            if cur_conn_wifi_name:
                self.han.delete_wifi_profile(cur_conn_wifi_name)
            if not self._get_wifi_power():
                t = '首次查找wifi( %s )超时失败（20s）,跳过当前测试，请检查' % self.ssid
                wx.MessageBox(t)
                print_txt(t)
                return False
            if self._conn_wifi_more(self.ssid_text, self.start_encrypt, timeout=connect_timeout):
                print2('连接wifi成功')
                mac = self.han.wi.get_wifi_mac()
                self.ping_test_dic['WIFI MAC'] = mac
            else:
                t = '首次连接wifi失败(%ss)，ssid: %s,跳过当前测试，请检查' % (connect_timeout, self.ssid)
                wx.MessageBox(t)
                print_txt(t)
                return False
        elif self.is_ping:
            mac = self.han.wi.get_wifi_mac()
            self.ping_test_dic['WIFI MAC'] = mac
        # else:
        #     self.get_nic_max_speed()

        self.han.connect_reg()  # 获取新的信息
        self._get_server_ipeIp()
        return True

    def _start_client(self, text='24'):
        if self.stop_tag:
            return
        if self.is_iperf:
            print2(f'开始{text}G wifi打流测试')
        if self.is_ping:
            print2(f'开始{text}G ping测试')

        def robot_wifi_test(l1, str1, num=3):
            poi_dics = self._get_poi_dicts_for_names(l1)
            ping_keys = ['发送包数','接收包数','丢包率%','最小延迟(ms)','最大延迟(ms)','平均延迟(ms)']
            active_devices = self._get_active_test_devices()
            for d in poi_dics:
                if self.stop_tag:
                    return
                if not self._is_skip_robot():
                    cur_batteryPercentage = self.robot.get_batteryPercentage()
                    print2(f'机器人当前电量{cur_batteryPercentage}')
                    if cur_batteryPercentage<=self.returnBatteryPercentage:
                        print2(f'电量{cur_batteryPercentage}低于机器人回桩电量{self.returnBatteryPercentage}，回桩，等待电量充至{self.leaveBatteryPercentage}后继续运行')
                        self.robot.gohome()
                        s=time.time()
                        print2(f'充电中，1分钟查看一次电量，电量{cur_batteryPercentage}')
                        while s - time.time()<3600:
                            self.sleep1(60)
                            cur_batteryPercentage = self.robot.get_batteryPercentage()
                            if cur_batteryPercentage>=self.leaveBatteryPercentage:
                                print2(f'电量{cur_batteryPercentage}大于等于{self.leaveBatteryPercentage}，继续测试')
                                break

                check_pc_battery()
                if self.is_ping:
                    for k in ping_keys:
                        self.ping_test_dic[k] = ''
                device_runtime_states = {
                    device_cfg['label']: self._create_device_runtime_state()
                    for device_cfg in active_devices
                }

                display_name = d['metadata']['display_name']
                self.text_poi.SetValue(display_name)
                self.iperf_test_dic['测试项'] = str1
                if self.is_ping:
                    if '机器人位置' in dir(self.iperf_test_dic):
                        last_display_name = self.iperf_test_dic['机器人位置']
                        self.ping_test_dic['机器人位置'] = f'{last_display_name}->{display_name}'
                    else:
                        self.ping_test_dic['机器人位置'] = display_name

                self.iperf_test_dic['机器人位置'] = display_name
                if self.is_ping and not self._is_skip_robot():
                    self.ping_test_dic['ping开始时间'] = time.strftime('%H:%M:%S')
                    self._execute_segment_ping("分段（机器人移动）", timeout=None)
                move_ok = True
                try:
                    self._robot_move_and_wait(d)
                except Exception:
                    move_ok = False
                    if self.is_ping and not self._is_skip_robot():
                        print2("报错，停止分段ping并获取结果...")
                        ping_obj2.stop_and_get_result()
                    if self.is_iperf:
                        for device_cfg in active_devices:
                            runtime_state = device_runtime_states[device_cfg['label']]
                            self._load_test_device_context(device_cfg, text)
                            self._restore_device_runtime_state(runtime_state)
                            self.iperf_test_dic['次数'] = 1
                            self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = '机器人移动失败'
                            self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = '机器人移动失败'
                            self._write_xls()
                            self._save_device_runtime_state(runtime_state)
                    if self.is_ping:
                        self._write_ping_xls()
                if move_ok:
                    if self.is_ping and not self._is_skip_robot():
                        self._process_segment_ping_result("分段（机器人移动）")

                    if self.stop_tag:
                        return
                    if self._is_skip_robot():
                        print2(f'skip_robot=1，在固定点 {display_name} 开始测试')
                        self.sleep1(1)
                    else:
                        print2(f'已到达位置{display_name}，5秒后开始测试')
                        self.sleep1(5)
                    for i in range(1, num + 1):
                        self.text_liu_num.SetValue(str(i))
                        for device_cfg in active_devices:
                            runtime_state = device_runtime_states[device_cfg['label']]
                            self._load_test_device_context(device_cfg, text)
                            self._restore_device_runtime_state(runtime_state)
                            self.last_num_liu = [True if i == num else False]
                            self.iperf_test_dic['平均WIFI发送(下载)(Mbps)'] = ''
                            self.iperf_test_dic['平均WIFI接收(上传)(Mbps)'] = ''
                            self.iperf_test_dic['最大WIFI发送(下载)(Mbps)'] = ''
                            self.iperf_test_dic['最大WIFI接收(上传)(Mbps)'] = ''
                            self.iperf_test_dic['天线方案'] = ''
                            self.iperf_test_dic['是否Auto'] = ''
                            self.iperf_test_dic['最优固定TX方案'] = ''
                            self.iperf_test_dic['最优固定RX方案'] = ''
                            self.iperf_test_dic['auto初始是否最优TX'] = ''
                            self.iperf_test_dic['auto初始是否最优RX'] = ''
                            self.iperf_test_dic['auto回切是否最优TX'] = ''
                            self.iperf_test_dic['auto回切是否最优RX'] = ''
                            self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = ''
                            self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = ''
                            self.iperf_test_dic['次数'] = i
                            if self.is_ping:
                                self.ping_test_dic['打流次数'] = i
                                self.ping_test_dic['频段'] = self.iperf_test_dic['频段']
                                self.ping_test_dic['ping开始时间'] = time.strftime('%H:%M:%S')
                                self.ping_test_dic['ping结束时间'] = ''
                                self.ping_test_dic['写入时间'] = ''
                            print2(f'{display_name}第{i}次打流开始，当前{device_cfg["name"]}({self.onu_ip})')
                            try:
                                cur_wifi = self.conn_check_wifi(display_name)
                                if cur_wifi != self.ssid:
                                    if self.is_iperf:
                                        self._conn_wifi_fail()
                                    if self.is_ping:
                                        self.ping_test_dic.update({
                                            '发送包数': 'WiFi连接失败',
                                            '接收包数': 'WiFi连接失败',
                                            '丢包率%': 'WiFi连接失败',
                                            '最小延迟(ms)': 'WiFi连接失败',
                                            '最大延迟(ms)': 'WiFi连接失败',
                                            '平均延迟(ms)': 'WiFi连接失败'
                                        })
                                        self._write_ping_xls()
                                    continue
                                speed_ok = self.get_nic_max_speed()
                                # 已连接时走 wlanapi，避免每轮打流前 pywifi 全网扫描
                                rs = self.han.wi.get_wifi_power_with_retry(
                                    self.ssid, max_retries=1, allow_scan=False)
                                if not rs[0]:
                                    rs = self.han.get_wifi_power(self.ssid)
                                if rs[0]:
                                    self.iperf_test_dic['WIFI功率'] = rs[1]
                                    self.text_wireless_power.SetValue(str(rs[1]))
                                else:
                                    self.iperf_test_dic['WIFI功率'] = '获取功率失败'
                                    self.text_wireless_power.SetValue('fail')
                                if not speed_ok:
                                    raise RuntimeError('获取网卡协商速率失败')
                                mac = self.han.wi.get_wifi_mac()
                                self.iperf_test_dic['WIFI MAC'] = mac
                                self.ping_test_dic['WIFI MAC'] = mac
                                self._execute_point_cycle_with_optional_telnet(i, display_name)
                            except Exception as e:
                                if self.is_iperf:
                                    error_text = e.args[0] if e.args else str(e)
                                    if self.iperf_test_dic['WIFI接收(上传)(Mbps)'] == '':
                                        self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = f'{error_text}失败'
                                    if self.iperf_test_dic['WIFI发送(下载)(Mbps)'] == '':
                                        self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = f'{error_text}失败'
                                    self._write_xls()
                                elif self.is_ping:
                                    self.iperf_test_dic['发送包数'] = f'失败{e}'
                                    self._write_ping_xls()
                            finally:
                                self._save_device_runtime_state(runtime_state)
                            if self.is_iperf:
                                print2(f'{display_name}第{i}次打流结束，当前{device_cfg["name"]}')
                            if self.is_iperf:
                                if '失败' in self.iperf_test_dic['WIFI接收(上传)(Mbps)'] or '失败' in self.iperf_test_dic['WIFI发送(下载)(Mbps)']:
                                    print2(f'{display_name}第{i}次{device_cfg["name"]}打流失败，继续下一设备或下一次测试')
                        print2(f'{display_name}第{i}次测试结束')



        d1 = {'穿墙吞吐量测试': self.room_test_pois,
              '长距离吞吐量测试': self.distance_test_pois,
              '拐角吞吐量测试': self.circle_test_pois}

        for k in d1:
            if self.stop_tag:
                return
            if len(d1[k]) > 0:
                if self.is_iperf:
                    print2(f'开始{k}')
                if self.is_ping:
                    print2(f'开始{k.replace("吞吐量测试","ping测试")}')
                robot_wifi_test(d1[k], k, num=self.iperf_test_num)
            else:
                print2(f'{k}点数量为零，跳过')



        # try:
        #     del self.iperf_test_dic['网卡wifi协议配置']
        # except:
        #     pass

    def _execute_segment_ping(self, segment_name, timeout=None):
        """执行分段ping测试的统一方法"""
        print2(f"开始{segment_name} ping测试...")

        # 启动ping
        ping_obj2.start(self.segment_ping_params.split(' '))
        self.sleep1(5)
        self.ping_test_dic['ping开始时间'] = time.strftime('%H:%M:%S')
        self.ping_test_dic['测试内容'] = segment_name

        # 如果有超时时间，就等待指定时间
        if timeout:
            for i in range(timeout):
                if self.stop_tag:
                    ping_obj2.controller.stop_ping()
                    return None

                # 定期检查WiFi状态
                if i % 5 == 0 and i > 0:
                    cur_wifi = self.check_cur_wifi_name()
                    if cur_wifi != self.ssid:
                        print2(f"分段ping期间WiFi断开，尝试重连...")
                        self._conn_wifi_more(self.ssid_text, self.start_encrypt, timeout=10)

                time.sleep(1)

                if i % 10 == 0:
                    print2(f"{segment_name}ping进行中... {i + 1}/{timeout}秒")



    def _process_segment_ping_result(self, segment_name):
        """处理分段ping结果"""
        # 获取结果
        ping_result = ping_obj2.stop_and_get_result()
        print2(f"{segment_name}分段ping完成")

        try:
            stats = ping_result['statistics']

            # 更新ping测试结果字典
            self.ping_test_dic.update({
                '发送包数': stats.get('packets_sent', 0),
                '接收包数': stats.get('packets_received', 0),
                '丢包率%': stats.get('packet_loss', '100.0'),
                '最小延迟(ms)': stats.get('min_rtt', 'N/A'),
                '最大延迟(ms)': stats.get('max_rtt', 'N/A'),
                '平均延迟(ms)': stats.get('avg_rtt', 'N/A'),
                'ping结束时间': time.strftime('%H:%M:%S'),
                '测试内容': segment_name
            })
            # 打印结果
            print2(f"\n{segment_name}ping测试结果:")
            print2(f"  发送包数: {self.ping_test_dic['发送包数']}")
            print2(f"  接收包数: {self.ping_test_dic['接收包数']}")
            print2(f"  丢包率: {self.ping_test_dic['丢包率%']}%")
            print2(f"  最小延迟: {self.ping_test_dic['最小延迟(ms)']}ms")
            print2(f"  最大延迟: {self.ping_test_dic['最大延迟(ms)']}ms")
            print2(f"  平均延迟: {self.ping_test_dic['平均延迟(ms)']}ms")
            # 写入Excel
            self._write_ping_xls()



        except Exception as e:
            print2(f"处理ping结果时出错: {str(e)}")
            traceback.print_exc()

    def _execute_combined_iperf_ping(self, test_cycle_num, display_name):
        """执行iperf和ping同时测试"""
        print2(f'第{test_cycle_num}次测试：iperf和ping同时进行')

        try:
            # ============== 1. 开始ping测试 ==============
            print2('启动ping测试...')
            self.ping_test_dic['ping开始时间'] = time.strftime('%H:%M:%S')
            directions = self._selected_iperf_directions(
                getattr(self, 'current_test_direction', '') or '')
            if not directions:
                raise RuntimeError('未选择 iperf 打流方向')
            # self._execute_segment_ping("iperf测试", timeout=timeout_val)
            self._execute_segment_ping("iperf测试")

            cmd = '-t %s ' % self.stream_time + self.iperf_args
            if 'rx' in directions:
                print2('开始WIFI接收(上传)方向打流...')
                s_rs = self._iperf_wifi_recept_combined(cmd, ping_obj2, try_index=1)
                try:
                    wifi_recept = self._get_wifi_rs_num(s_rs, 'WIFI接收(上传)速率为')
                    self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = wifi_recept
                except Exception:
                    print2('接收方向打流失败...')
                    self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = f'打流失败{s_rs[-120:]}'
                    ping_obj2.controller.stop_ping()
                    return

            if 'tx' in directions:
                print2('开始WIFI发送(下载)方向打流...')
                c_rs = self._iperf_wifi_send_combined(cmd, ping_obj2, try_index=1)
                try:
                    wifi_send = self._get_wifi_rs_num(c_rs, 'WIFI发送(下载)速率为')
                    self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = wifi_send
                except Exception:
                    print2('发送方向打流失败...')
                    self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = f'打流失败{c_rs[-120:]}'

            print2('停止ping测试并获取结果...')
            self.ping_test_dic['ping结束时间'] = time.strftime('%H:%M:%S')
            self._process_segment_ping_result("分段（iperf测试）")
            self._write_xls()
            self._update_stage_summary_if_needed(test_cycle_num)
            print2(f'第{test_cycle_num}次测试完成（iperf+ping）')

        except Exception as e:
            print2(f'第{test_cycle_num}次测试失败: {str(e)}')
            traceback.print_exc()

            # 确保ping测试被停止
            try:
                ping_obj2.controller.stop_ping()
            except:
                pass

    def _iperf_wifi_recept_combined(self, cmd, ping_obj, str1='第一次', try_index=1):
        """执行接收方向iperf测试（同时运行ping）"""
        print2(f'开始{str1}WIFI接收(上传)方向打流')
        monitor = self._begin_iperf_monitor('rx', try_index=try_index)
        s_rs = ''
        try:
            try:
                self._rem_c_more('iperf_delete_s_process')
                self._rem_c_more('iperf_run_server', self.iperf_s_ip)
            except:
                print2(traceback.format_exc())
                raise Exception('远程电脑开启iperf服务端失败')

            print2('远程电脑已开启iperf服务端')
            self.iperf_c_th = threading.Thread(target=self.ipe_c.run_client, args=(
                self.iperf_c_ip, self.iperf_s_ip, cmd,))
            self.iperf_c_th.start()
            print2(f'{str1}正向（WIFI接收(上传)方向）打流中')
            self.check_value_stable(self.get_iperf_rs_list, timeout=int(self.stream_time) + 25)
            c_rs = self.ipe_c.get_rs()
            print2('iperf client:\n', c_rs)
            try:
                s_rs = self._rem_c_more('get_iperf_s_rs', timeout=100)
            except:
                print2(traceback.format_exc())
                raise Exception(f'{str1}WIFI接收(上传)方向打流，获取远程电脑iperf服务端打流结果失败')
            print2('iperf server:\n', s_rs)
            self._save_iperf_json_sidecar(
                s_rs,
                sym='SUM',
                mode='point',
                direction='rx',
                try_index=try_index,
                display_name=getattr(self, 'current_display_name', ''),
                stage_name=getattr(self, 'current_test_stage', ''),
                cycle_num=getattr(self, 'current_test_cycle_num', ''),
                source_side='server',
            )
            return s_rs
        finally:
            self._end_iperf_monitor(monitor, s_rs)

    def _iperf_wifi_send_combined(self, cmd, ping_obj, str1='第一次', try_index=1):
        """执行发送方向iperf测试（同时运行ping）"""
        print2(f'开始{str1}WIFI发送(下载)方向打流')
        monitor = self._begin_iperf_monitor('tx', try_index=try_index)
        c_rs = ''
        try:
            try:
                self._rem_c_more('iperf_delete_s_process')
                self._rem_c_more('iperf_run_server', self.iperf_s_ip)
            except:
                print2(traceback.format_exc())
                raise Exception('远程电脑开启iperf服务端失败')

            print2('远程电脑已开启iperf服务端')
            self.iperf_c_th = threading.Thread(target=self.ipe_c.run_client,
                                               args=(self.iperf_c_ip, self.iperf_s_ip, cmd + ' -R',))
            self.iperf_c_th.start()
            print2(f'{str1}反向（WIFI发送(下载)方向）打流中')
            self.check_value_stable(self.get_iperf_rs_list, timeout=int(self.stream_time) + 25)
            c_rs = self.ipe_c.get_rs()
            print2('iperf client:\n', c_rs)
            s_rs = self._rem_c_more('get_iperf_s_rs', timeout=100)
            print2('iperf server:\n', s_rs)
            self._save_iperf_json_sidecar(
                c_rs,
                sym='SUM',
                mode='point',
                direction='tx',
                try_index=try_index,
                display_name=getattr(self, 'current_display_name', ''),
                stage_name=getattr(self, 'current_test_stage', ''),
                cycle_num=getattr(self, 'current_test_cycle_num', ''),
                source_side='client',
            )
            return c_rs
        finally:
            self._end_iperf_monitor(monitor, c_rs)

    def _execute_ping_only_at_point(self, test_cycle_num, display_name):
        """在测试点执行单独ping测试"""
        print2(f'第{test_cycle_num}次：单独ping测试开始')

        self.ping_test_dic['打流次数'] = test_cycle_num
        self.ping_test_dic['频段'] = self.iperf_test_dic['频段']
        self.ping_test_dic['ping开始时间'] = time.strftime('%H:%M:%S')
        self.ping_test_dic['ping结束时间'] = ''
        self.ping_test_dic['测试内容'] = '分段(测试点)'  # 明确这是分段ping

        try:
            # 根据是否与iperf同时测试决定ping时间
            if self.is_iperf:
                # 同时测试模式：ping时间 = iperf总时间
                ping_duration = int(self.stream_time) * max(1, len(self._selected_iperf_directions())) + 50
                print2(f'同时测试模式：ping将运行{ping_duration}秒（跟随iperf时间）')
            else:
                # 单独ping测试模式：使用UI输入的时间
                ping_duration = int(self.ping_time)
                print2(f'单独ping测试模式：ping将运行{ping_duration}秒')

            # 开始ping测试
            print2(f"开始分段ping测试，目标IP: {self.onu_ip}")
            ping_obj2.start(self.segment_ping_params.split(' '))

            # ============== 关键修复：在等待期间定期检查WiFi连接状态 ==============
            start_time = time.time()
            for i in range(ping_duration):
                if self.stop_tag:
                    print2("测试被用户终止")
                    ping_obj2.controller.stop_ping()
                    return

                # 定期检查WiFi连接状态（每5秒检查一次）
                if i % 5 == 0 and i > 0:
                    cur_conn_wifi_name = self.check_cur_wifi_name()
                    if cur_conn_wifi_name != self.ssid:
                        print2(f'第{i + 1}秒：WiFi断开，当前连接: {cur_conn_wifi_name}, 目标: {self.ssid}')
                        # 尝试重新连接
                        if not self._conn_wifi_more(self.ssid_text, self.start_encrypt, timeout=30):
                            print2("WiFi重连失败，提前结束ping测试")
                            ping_obj2.controller.stop_ping()
                            break

                time.sleep(1)

                # 每10秒打印一次进度
                if i % 10 == 0:
                    print2(f'ping测试进行中... {i + 1}/{ping_duration}秒')
                    # 可以在这里添加更多的状态检查

            # 停止ping并获取结果
            ping_result = ping_obj2.stop_and_get_result()
            self.ping_test_dic['ping结束时间'] = time.strftime('%H:%M:%S')

            # 计算实际运行时间
            actual_duration = time.time() - start_time
            print2(f"分段ping测试完成，实际运行时间: {actual_duration:.1f}秒")

            # 处理ping结果
            self._process_ping_result_for_cycle(ping_result, test_cycle_num)

            print2(f'第{test_cycle_num}次ping测试完成')

        except Exception as e:
            print2(f'第{test_cycle_num}次ping测试失败: {str(e)}')
            traceback.print_exc()
            self.ping_test_dic.update({
                '发送包数': '测试失败',
                '接收包数': '测试失败',
                '丢包率%': '测试失败',
                '最小延迟(ms)': '测试失败',
                '最大延迟(ms)': '测试失败',
                '平均延迟(ms)': '测试失败',
                'ping结束时间': time.strftime('%H:%M:%S')
            })
            self._write_ping_xls()

    def _execute_point_cycle_with_optional_telnet(self, test_cycle_num, display_name):
        if self.telnet_config.get('mode') == 'antenna' and self.is_iperf:
            self._execute_antenna_cycle(test_cycle_num, display_name)
            return
        if self.is_ping:
            self._execute_stage_cycle_with_optional_telnet(test_cycle_num, display_name)
            return

        for direction in self._selected_iperf_directions():
            self._run_single_test_stage(test_cycle_num, display_name, '原始', direction)
            if not self.telnet_config.get('enabled'):
                continue

            telnet_changed = False
            apply_failed = False
            try:
                telnet_changed = True
                try:
                    self._run_telnet_commands(self.telnet_config['apply_cmds'], f'{direction}配置')
                except Exception as e:
                    apply_failed = True
                    print2(f'Telnet配置失败: {e}')
                    self._write_telnet_failure_result('改参后', direction, f'Telnet配置失败: {e}')
                    return

                self._run_single_test_stage(test_cycle_num, display_name, '改参后', direction)
            finally:
                if telnet_changed:
                    try:
                        self._run_telnet_commands(self.telnet_config['restore_cmds'], f'{direction}还原')
                    except Exception as e:
                        print2(f'Telnet还原失败，设备参数可能未恢复: {e}')
                        if not apply_failed:
                            self._write_telnet_failure_result('改参后', direction, f'Telnet还原失败: {e}')
                        return

    def _execute_antenna_cycle(self, test_cycle_num, display_name):
        self._run_antenna_scheme_stage(
            test_cycle_num,
            display_name,
            stage_name='auto-初始',
            scheme_name='auto-初始',
            is_auto='是',
            commands=self.telnet_config['auto_initial_cmds'],
        )
        for scheme in self.telnet_config.get('antenna_schemes', []):
            self._run_antenna_scheme_stage(
                test_cycle_num,
                display_name,
                stage_name=scheme['name'],
                scheme_name=scheme['name'],
                is_auto='否',
                commands=scheme['cmds'],
            )
        self._run_antenna_scheme_stage(
            test_cycle_num,
            display_name,
            stage_name='auto-回切',
            scheme_name='auto-回切',
            is_auto='是',
            commands=self.telnet_config['auto_restore_cmds'],
        )
        self._finalize_antenna_scheme_records()

    def _run_antenna_scheme_stage(self, test_cycle_num, display_name, stage_name, scheme_name, is_auto, commands):
        command_ok = True
        try:
            self._run_telnet_commands(commands, f'{scheme_name}切换')
        except Exception as e:
            command_ok = False
            message = f'Telnet命令失败: {e}'
            print2(message)
            self._write_antenna_failure_result(test_cycle_num, display_name, stage_name, scheme_name, is_auto, message)

        if not command_ok:
            return
        try:
            self._run_single_test_stage(
                test_cycle_num,
                display_name,
                stage_name,
                antenna_scheme=scheme_name,
                is_auto_scheme=is_auto,
            )
        except Exception as e:
            message = f'{e}失败'
            print2(f'{scheme_name}测速失败: {e}')
            self._write_antenna_failure_result(test_cycle_num, display_name, stage_name, scheme_name, is_auto, message)

    def _write_antenna_failure_result(self, test_cycle_num, display_name, stage_name, scheme_name, is_auto, message):
        self.current_test_stage = stage_name
        self.current_test_direction = ''
        self.current_display_name = display_name
        self.current_test_cycle_num = test_cycle_num
        self.current_antenna_scheme = scheme_name
        self.current_is_auto_scheme = is_auto
        self.iperf_test_dic['测试阶段'] = stage_name
        self.iperf_test_dic['测试方向'] = ''
        self.iperf_test_dic['天线方案'] = scheme_name
        self.iperf_test_dic['是否Auto'] = is_auto
        self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = message
        self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = message
        self.iperf_test_dic['平均WIFI发送(下载)(Mbps)'] = ''
        self.iperf_test_dic['平均WIFI接收(上传)(Mbps)'] = ''
        self.iperf_test_dic['最大WIFI发送(下载)(Mbps)'] = ''
        self.iperf_test_dic['最大WIFI接收(上传)(Mbps)'] = ''
        self._write_xls()

    def _execute_stage_cycle_with_optional_telnet(self, test_cycle_num, display_name):
        self._run_single_test_stage(test_cycle_num, display_name, '原始')
        if not self.telnet_config.get('enabled'):
            return

        telnet_changed = False
        try:
            telnet_changed = True
            try:
                self._run_telnet_commands(self.telnet_config['apply_cmds'], '配置')
            except Exception as e:
                print2(f'Telnet配置失败: {e}')
                self.current_test_stage = '改参后'
                self.iperf_test_dic['测试阶段'] = '改参后'
                self.ping_test_dic['测试阶段'] = '改参后'
                if self.is_iperf:
                    self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = f'Telnet配置失败: {e}'
                    self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = f'Telnet配置失败: {e}'
                    self._write_xls()
                return
            self._run_single_test_stage(test_cycle_num, display_name, '改参后')
        finally:
            if telnet_changed:
                try:
                    self._run_telnet_commands(self.telnet_config['restore_cmds'], '还原')
                except Exception as e:
                    print2(f'Telnet还原失败，设备参数可能未恢复: {e}')
                    if self.is_iperf:
                        self.iperf_test_dic['测试阶段'] = '改参后'
                        self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = f'Telnet还原失败: {e}'
                        self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = f'Telnet还原失败: {e}'
                        self.exc.write_value(self.line, self.title_d['测试阶段'], '改参后')
                        self.exc.write_value(self.line, self.title_d['WIFI接收(上传)(Mbps)'],
                                             self.iperf_test_dic['WIFI接收(上传)(Mbps)'], True)
                        self.exc.write_value(self.line, self.title_d['WIFI发送(下载)(Mbps)'],
                                             self.iperf_test_dic['WIFI发送(下载)(Mbps)'], True)

    def _write_telnet_failure_result(self, stage_name, direction, message):
        self.current_test_stage = stage_name
        self.current_test_direction = direction
        self.iperf_test_dic['测试阶段'] = stage_name
        self.iperf_test_dic['测试方向'] = direction
        self.iperf_test_dic['天线方案'] = ''
        self.iperf_test_dic['是否Auto'] = ''
        self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = ''
        self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = ''
        if direction == 'rx':
            self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = message
        else:
            self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = message
        if self.is_iperf:
            self._write_xls()

    def _run_single_test_stage(self, test_cycle_num, display_name, stage_name, direction='',
                               antenna_scheme='', is_auto_scheme=''):
        self.current_test_stage = stage_name
        self.current_test_direction = direction
        self.current_display_name = display_name
        self.current_test_cycle_num = test_cycle_num
        self.current_antenna_scheme = antenna_scheme
        self.current_is_auto_scheme = is_auto_scheme
        self.stage_stats.setdefault(self.current_test_stage, {'send': [], 'recv': []})
        self.iperf_test_dic['测试阶段'] = stage_name
        self.iperf_test_dic['测试方向'] = direction
        self.iperf_test_dic['天线方案'] = antenna_scheme
        self.iperf_test_dic['是否Auto'] = is_auto_scheme
        self.ping_test_dic['测试阶段'] = stage_name
        self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = ''
        self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = ''
        self.iperf_test_dic['平均WIFI发送(下载)(Mbps)'] = ''
        self.iperf_test_dic['平均WIFI接收(上传)(Mbps)'] = ''
        self.iperf_test_dic['最大WIFI发送(下载)(Mbps)'] = ''
        self.iperf_test_dic['最大WIFI接收(上传)(Mbps)'] = ''
        self.iperf_test_dic['最优固定TX方案'] = ''
        self.iperf_test_dic['最优固定RX方案'] = ''
        self.iperf_test_dic['auto初始是否最优TX'] = ''
        self.iperf_test_dic['auto初始是否最优RX'] = ''
        self.iperf_test_dic['auto回切是否最优TX'] = ''
        self.iperf_test_dic['auto回切是否最优RX'] = ''

        if self.is_iperf and self.is_ping:
            print2(f'第{test_cycle_num}次：开始{stage_name}阶段 ping和iperf测试，频段: {self.iperf_test_dic.get("频段", "未知")}')
            self._execute_combined_iperf_ping(test_cycle_num, display_name)
        elif self.is_iperf:
            run_dirs = self._selected_iperf_directions(direction)
            direction_text = direction or direction_label(run_dirs)
            print2(f'第{test_cycle_num}次：开始{stage_name}阶段 {direction_text} 单独iperf测试，频段: {self.iperf_test_dic.get("频段", "未知")}')
            self._iperf_test(self.ssid_text, direction)
            self._update_stage_summary_if_needed(test_cycle_num)
        elif self.is_ping:
            print2(f'第{test_cycle_num}次：开始{stage_name}阶段单独ping测试，频段: {self.iperf_test_dic.get("频段", "未知")}')
            self._execute_ping_only_at_point(test_cycle_num, display_name)

    def _finalize_antenna_scheme_records(self):
        if not self.point_scheme_records:
            return
        fixed_records = [record for record in self.point_scheme_records if record['is_auto'] == '否']
        auto_initial = next((record for record in self.point_scheme_records if record['scheme'] == 'auto-初始'), None)
        auto_restore = next((record for record in self.point_scheme_records if record['scheme'] == 'auto-回切'), None)
        best_send_scheme = self._get_best_scheme_name(fixed_records, 'send')
        best_recv_scheme = self._get_best_scheme_name(fixed_records, 'recv')

        for record in self.point_scheme_records:
            updates = {
                '最优固定TX方案': best_send_scheme,
                '最优固定RX方案': best_recv_scheme,
                'auto初始是否最优TX': '',
                'auto初始是否最优RX': '',
                'auto回切是否最优TX': '',
                'auto回切是否最优RX': '',
            }
            if auto_initial and best_send_scheme:
                updates['auto初始是否最优TX'] = self._compare_scheme_result(auto_initial, fixed_records, 'send', best_send_scheme)
            if auto_initial and best_recv_scheme:
                updates['auto初始是否最优RX'] = self._compare_scheme_result(auto_initial, fixed_records, 'recv', best_recv_scheme)
            if auto_restore and best_send_scheme:
                updates['auto回切是否最优TX'] = self._compare_scheme_result(auto_restore, fixed_records, 'send', best_send_scheme)
            if auto_restore and best_recv_scheme:
                updates['auto回切是否最优RX'] = self._compare_scheme_result(auto_restore, fixed_records, 'recv', best_recv_scheme)
            for key, value in updates.items():
                self.iperf_test_dic[key] = value
                self.exc.write_value(record['row'], self.title_d[key], value)

    def _get_best_scheme_name(self, records, metric):
        candidates = [record for record in records if record.get(metric) is not None]
        if not candidates:
            return ''
        return max(candidates, key=lambda item: item[metric])['scheme']

    def _compare_scheme_result(self, auto_record, fixed_records, metric, best_scheme_name):
        auto_value = auto_record.get(metric)
        if auto_value is None:
            return '否'
        best_record = next((record for record in fixed_records if record['scheme'] == best_scheme_name), None)
        if not best_record or best_record.get(metric) is None:
            return ''
        return '是' if auto_value >= best_record[metric] else '否'

    def _update_stage_summary_if_needed(self, test_cycle_num):
        if not self.is_iperf or test_cycle_num != self.iperf_test_num:
            return

        stats = self.stage_stats.get(self.current_test_stage, {})
        send_values = stats.get('send', [])
        recv_values = stats.get('recv', [])

        if send_values:
            self.iperf_test_dic['平均WIFI发送(下载)(Mbps)'] = f"{sum(send_values) / len(send_values):0.2f}"
            self.iperf_test_dic['最大WIFI发送(下载)(Mbps)'] = max(send_values)
        if recv_values:
            self.iperf_test_dic['平均WIFI接收(上传)(Mbps)'] = f"{sum(recv_values) / len(recv_values):0.2f}"
            self.iperf_test_dic['最大WIFI接收(上传)(Mbps)'] = max(recv_values)

        for key in ['平均WIFI发送(下载)(Mbps)', '平均WIFI接收(上传)(Mbps)', '最大WIFI发送(下载)(Mbps)',
                    '最大WIFI接收(上传)(Mbps)']:
            value = self.iperf_test_dic.get(key)
            if not value:
                continue
            if float(value) < self.iperf_test_dic['网卡协商速率(Mbps)'] / 2:
                self.exc.write_value(self.line, self.title_d[key], value, True)
            else:
                self.exc.write_value(self.line, self.title_d[key], value)

    def _process_ping_result_for_cycle(self, ping_result, test_cycle_num):
        """处理单个测试周期的ping结果"""
        try:
            stats = ping_result['statistics']

            # 更新ping测试结果字典
            self.ping_test_dic.update({
                '发送包数': stats.get('packets_sent', 0),
                '接收包数': stats.get('packets_received', 0),
                '丢包率%': stats.get('packet_loss', '100.0'),
                '最小延迟(ms)': stats.get('min_rtt', 'N/A'),
                '最大延迟(ms)': stats.get('max_rtt', 'N/A'),
                '平均延迟(ms)': stats.get('avg_rtt', 'N/A'),
            })

            # 写入Excel
            self._write_ping_xls()

            # 打印结果
            print2(f"\n第{test_cycle_num}次ping测试结果:")
            print2(f"  开始时间: {self.ping_test_dic['ping开始时间']}")
            print2(f"  结束时间: {self.ping_test_dic['ping结束时间']}")
            print2(f"  发送包数: {self.ping_test_dic['发送包数']}")
            print2(f"  接收包数: {self.ping_test_dic['接收包数']}")
            print2(f"  丢包率: {self.ping_test_dic['丢包率%']}%")
            print2(f"  最小延迟: {self.ping_test_dic['最小延迟(ms)']}ms")
            print2(f"  最大延迟: {self.ping_test_dic['最大延迟(ms)']}ms")
            print2(f"  平均延迟: {self.ping_test_dic['平均延迟(ms)']}ms")

        except Exception as e:
            print2(f"处理ping结果时出错: {str(e)}")
            traceback.print_exc()

    def _write_ping_xls(self):
        '''将ping测试结果写入excel表'''
        if not self.is_ping:
            return
        self.ping_test_dic['写入时间'] = time.strftime('%y%m%d %H:%M:%S')
        try:
            self.ping_exc.set_file(self.ping_exc.file_name, sheetName)  # 不set的话获取不到最新的最多行
            line = self.ping_exc.get_max_lines()  # 获取下一行的索引
            self.ping_line = line

            # 写入各个字段
            for key, value in self.ping_test_dic.items():
                if key in self.ping_title_d:  # 需要定义ping_title_d
                    if key=='丢包率%':
                        if '失败' in str(value):
                            self.ping_exc.write_value(line, self.ping_title_d[key], value, red=True)
                        else:
                            try:
                                if float(value) > 0:
                                    self.ping_exc.write_value(line, self.ping_title_d[key], value, red=True)
                                else:
                                    self.ping_exc.write_value(line, self.ping_title_d[key], value)
                            except:
                                self.ping_exc.write_value(line, self.ping_title_d[key], value)
                    else:
                        self.ping_exc.write_value(line, self.ping_title_d[key], value)
            print2(f"Ping测试结果已写入Excel，行号: {line}")

        except Exception as e:
            print2(f"写入ping测试结果到Excel时出错: {str(e)}")
            traceback.print_exc()

    def _get_wifi_power(self, inter=3):
        'ssid24或ssid5'
        # s = time.time()
        # while time.time() - s < timeout:
        #     if not once:
        #         r_num = 50
        #         for i1 in range(r_num):
        #             try:
        #                 rs = self.han.get_wifi_power(text)
        #                 break
        #             except RuntimeError:
        #                 if i1 != r_num - 1:
        #                     print2(f'获取服务器WIFI功率超时，等待3秒后重新尝试，第{i1}次')
        #                     self.sleep1(3)
        #                 else:
        #                     raise Exception('Connection to remote server broken: timed out (%ss)' % (r_num * 3))
        #     else:
        #         rs = self.han.get_wifi_power(text)
        rs = self.han.get_wifi_power(self.ssid)
        if rs[0]:
            self.text_wireless_power.SetValue(str(rs[1]))
            self.ping_test_dic['WIFI MAC'] = rs[3]
        #     if self.ssid_text == 'ssid24':
        #         self.exc.write_value(0, 7, rs[1])
        #     else:
        #         self.exc.write_value(0, 9, rs[1])
            return True
        print2('查找wifi失败，等待%s秒后重新获取，已花费%2.f秒' % (inter, time.time() - s))
        self.sleep1(inter)
        print2('获取功率失败!!')
        return False

    def _set_wifi_pro(self, WirelessMode_l, IEEE11nMode_l, check_cur=True):
        if check_cur:
            cur_d = self.han.get_nic_curr_data()
            if cur_d['WirelessMode'][1] != WirelessMode_l[0] or cur_d['IEEE11nMode'][1] != IEEE11nMode_l[0]:
                self.han.set_wifi_pro('WirelessMode', WirelessMode_l)
                self.han.set_wifi_pro('IEEE11nMode', IEEE11nMode_l)
                self._rem_c_more('disable_nic')  # 因为没出现过禁用启用失败的情况，所以只做
                self._rem_c_more('check_nic_status', False)
                self._rem_c_more('enable_nic')
                self._rem_c_more('check_nic_status', True)
                print2('等待5秒')
                self.sleep1(5)
                self._check_wifi_pro(WirelessMode_l, IEEE11nMode_l)
            else:
                print2('当前网卡配置为%s,无需修改' % cur_d)
        else:
            self.rem_c.run_server('set_wifi_pro', 'WirelessMode', WirelessMode_l)
            self.rem_c.run_server('set_wifi_pro', 'IEEE11nMode', IEEE11nMode_l)
            self._rem_c_more('disable_nic')  # 因为没出现过禁用启用失败的情况，所以只做
            self._rem_c_more('check_nic_status', False)
            self._rem_c_more('enable_nic')
            self._rem_c_more('check_nic_status', True)
            print2('等待5秒')
            self.sleep1(5)
            self._check_wifi_pro(WirelessMode_l, IEEE11nMode_l)

    def _write_xls(self):
        '''结果写入excel表'''
        self.exc.set_file(self.exc.file_name, sheetName)  # 不set的话获取不到最新的最多行
        line = self.exc.get_max_lines()  # 获取下一行的索引
        self.line = line
        send_value = None
        recv_value = None
        self.iperf_test_dic['写入时间'] = time.strftime('%y%m%d %H:%M:%S')
        tmp_k = ['WIFI发送(下载)(Mbps)', 'WIFI接收(上传)(Mbps)']

        for k in self.iperf_test_dic.keys():
            if k in tmp_k:
                print2('llllld', k, type(self.iperf_test_dic[k]), self.iperf_test_dic[k])
                if self.iperf_test_dic[k] in ['', None]:
                    continue
                if isinstance(self.iperf_test_dic[k], str):
                    if '失败' in self.iperf_test_dic[k]:
                        self.exc.write_value(line, self.title_d[k], self.iperf_test_dic[k], True)
                        continue
                rate_value = float(self.iperf_test_dic[k])
                if k == 'WIFI发送(下载)(Mbps)':
                    send_value = rate_value
                    self.send_liu_list.append(rate_value)
                    self.stage_stats[self.current_test_stage]['send'].append(rate_value)
                elif k == 'WIFI接收(上传)(Mbps)':
                    recv_value = rate_value
                    self.recept_liu_list.append(rate_value)
                    self.stage_stats[self.current_test_stage]['recv'].append(rate_value)

                if self.iperf_test_dic['网卡协商速率(Mbps)']:
                    if rate_value < self.iperf_test_dic['网卡协商速率(Mbps)'] / 2:
                        self.exc.write_value(line, self.title_d[k], self.iperf_test_dic[k], True)
                    else:
                        self.exc.write_value(line, self.title_d[k], self.iperf_test_dic[k])
                else:
                    self.exc.write_value(line, self.title_d[k], self.iperf_test_dic[k])


            else:
                self.exc.write_value(line, self.title_d[k], self.iperf_test_dic[k])
        if hasattr(self, 'telnet_config') and self.telnet_config.get('mode') == 'antenna':
            self.point_scheme_records.append({
                'row': line,
                'scheme': self.iperf_test_dic.get('天线方案', ''),
                'is_auto': self.iperf_test_dic.get('是否Auto', ''),
                'send': send_value,
                'recv': recv_value,
            })

    def _get_server_ipeIp(self):
        self.iperf_s_ip = self.server_PC
        # self.iperf_s_ip = self.rem_c.run_server('get_sameSeg_ip', self.onu_ip)
        if not self.iperf_s_ip:
            t = '服务端网卡找不到和%s同网段的ip，请配置静态ip后再执行' % self.onu_ip
            raise Exception(t)

        print2(f'远程iperf_s_ip为{self.iperf_s_ip}')

    def _conn_wifi_fail(self):
        self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = '连接wifi失败'
        self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = '连接wifi失败'
        self.iperf_test_dic['网卡协商速率(Mbps)'] = ''
        self._write_xls()

    def _get_wifi_rs_num(self, rs, str1='wifi打流速率为'):
        mbps = parse_sum_receiver_mbps(rs)
        if mbps is None:
            raise ValueError('未解析到 SUM receiver 速率')
        if mbps >= 100:
            a = '%.f' % mbps
        else:
            a = '%.3f' % mbps
        print2(f'{str1} {a} Mbits/sec')
        return a

    def _check_option(self, new, arg, text='24', try_again=True):
        # 检查不同wifi参数是否设置正确
        # self.web.login_web(self.onu_user, self.onu_psw)
        if arg == 'channelWidth':
            if self.web.get_channelWidth(text)[0] == new:
                print2('修改channelWidth为%s成功' % new)
            else:
                if try_again:
                    print2('修改channelWidth为%s失败, 再次尝试' % new)
                    self.web.set_channelWidth(new, text)
                    print2('等待%s秒' % self.sleep_time)
                    self.sleep1(self.sleep_time)
                    self._check_option(new, 'channelWidth', text, False)
                else:
                    t = '修改channelWidth为%s失败(两次均失败),终止运行' % new
                    raise Exception(t)
        elif arg == 'channelNumber':
            if self.web.get_channelNumber(text)[0] == new:
                print2('修改channelNumber为%s成功' % new)
            else:
                if try_again:
                    print2('修改channelNumber为%s失败, 再次尝试' % new)
                    self.web.set_channelNumber(new, text)
                    print2('等待%s秒' % self.sleep_time)
                    self.sleep1(self.sleep_time)
                    self._check_option(new, 'channelNumber', text, False)
                else:
                    t = '修改channelNumber为%s失败(两次均失败),终止运行' % new
                    raise Exception(t)
        elif arg == 'ctlband':
            if self.web.get_ctlband(text)[0] == new:
                print2('修改ctlband为%s成功' % new)
            else:
                if try_again:
                    print2('修改ctlband为%s失败, 再次尝试' % new)
                    self.web.set_ctlband(new, text)
                    print2('等待%s秒' % self.sleep_time)
                    self.sleep1(self.sleep_time)
                    self._check_option(new, 'ctlband', text, False)
                else:
                    t = '修改ctlband为%s失败(两次均失败),终止运行' % new
                    raise Exception(t)
        else:
            if self.web.get_encrypt(text)[0] == new:
                print2('修改encrypt为%s成功' % new)
            else:
                if try_again:
                    print2('修改encrypt为%s失败, 再次尝试' % new)
                    self.web.set_encrypt(new, text)
                    print2('等待%s秒' % self.sleep_time)
                    self.sleep1(self.sleep_time)
                    self._check_option(new, 'encrypt', text, False)
                else:
                    t = '修改encrypt为%s失败(两次均失败),终止运行' % new
                    raise Exception(t)

    def _check_wifi_pro(self, WirelessMode_l, IEEE11nMode_l):
        cur_d = self.rem_c.run_server('get_nic_curr_data')  # ['WirelessMode', '34', 1]
        print2('cur_d', cur_d)
        d = {}
        for k in self.all_wireless_mode.keys():
            for i in self.all_wireless_mode[k]:
                if i[0] == cur_d[k][1]:
                    d[k] = i  # {'IEEE11nMode': ['2', '802.11ac', 1], 'WirelessMode': ['17', '1. 5GHz 802.11a', 1]}
        # print2(cur_d['WirelessMode'], WirelessMode_l)
        if cur_d['WirelessMode'][1] == WirelessMode_l[0]:
            print2('修改网卡配置1 为 %s 成功' % d['WirelessMode'][1])
            # self.text_WirelessMode.SetValue(d['WirelessMode'][1])
        else:
            t = '修改网卡配置1 为 %s 失败' % d['WirelessMode'][1]
            wx.MessageBox(t)
            raise Exception(t)
        if cur_d['IEEE11nMode'][1] == IEEE11nMode_l[0]:
            print2('修改网卡配置2 为 %s 成功' % d['IEEE11nMode'][1])  # 没有ax选项，所以d中获取不到文本，会报错
            # self.text_IEEE11nMode.SetValue(d['IEEE11nMode'][1])
        else:
            t = '修改网卡配置2 为 %s 失败' % d['IEEE11nMode'][1]
            wx.MessageBox(t)
            raise Exception(t)
        if 'iperf_test_dic' in dir(self):
            self.iperf_test_dic['wifi网卡配置1'] = d['WirelessMode'][1]
            self.iperf_test_dic['wifi网卡配置2'] = d['IEEE11nMode'][1]

    def get_nic_max_speed(self):
        try:
            self.han.get_cur_Bandwidth()
        except Exception as e:
            print2('dfsp', e)
        # self.sleep1(10)
        try:
            speed = self.han.get_max_speed()
            if speed>1000000:
                print2('速率错误，重新连接wifi')
                return False
        except Exception as e:
            print2('speed error', e)
            speed = self._rem_c_more1(self.han.get_max_speed, timeout=30)
        print2('最大的网卡协商速率为 %s Mbps' % speed)
        self.iperf_test_dic['网卡协商速率(Mbps)'] = speed
        return True

    def sleep1(self,sec):
        print2(f'等待{sec}秒')
        for i in range(sec):
            if not self.stop_tag:
                time.sleep(1)
            else:
                raise Exception('终止运行')

    def _conn_wifi_more(self, text, encrypt, timeout=120):
        '''text：ssid24或ssid5'''
        # tag = False  # 发现连接wifi失败的时候，即使连接上了，过几秒也会断开，tag为F的时候进行二次连接
        # self.han.delete_wifi_profile(self.ssid)  # 每次连接前，忘记w；z ifi
        # self.sleep1(5)
        print2('当前加密方式为', encrypt, 'wpa3' in encrypt.lower())
        s = time.time()
        s_data = self.han.get_data()
        a = self._get_wifi_power()
        if not a:
            print2(f'扫描不到SSID {self.ssid}，本轮不发起连接')
            return False
        status_timeout = self._get_wifi_status_wait_timeout()
        while time.time() - s < timeout:
            self.sleep1(5)
            if self.stop_tag:
                return
            try:
                if 'wpa3' in encrypt.lower():
                      self.han.connect_wifi_wpa3(self.ssid, self.psw, xml_name)
                else:
                    self.han.connect_wifi(self.ssid, self.psw, encrypt)
                # rs = self.rem_c.run_server('get_wifi_conn_status', text)
                if not self.han.conn_rs:
                    rs = self._rem_c_more1(self.han.get_wifi_conn_status, text, status_timeout, timeout=status_timeout + 5)
                    print2('120', rs)
                else:
                    rs=[True,'wpa3 conn success']
                if rs[0]:
                    self.sleep1(5)  # 等待5秒再获取速率
                    speed_rs = self.get_nic_max_speed()
                    if speed_rs:
                        return True
                    else:
                        raise RuntimeError('wifi speed error')
                else:
                    print2('wifi timeout 1')
                    raise RuntimeError('wifi timeout 1')
            except RuntimeError:
                try:

                    if 'wpa3' in encrypt.lower():
                        self.han.connect_wifi_wpa3(self.ssid, self.psw, xml_name)
                    else:
                        self.han.connect_wifi(self.ssid, self.psw, encrypt)
                    if not self.han.conn_rs:
                        rs = self._rem_c_more1(self.han.get_wifi_conn_status, text, status_timeout, timeout=status_timeout + 5)
                        # rs = self.rem_c.run_server('get_wifi_conn_status', text)
                        print2('121', rs)
                    else:
                        rs=[True,'wpa3 conn success']
                        self.sleep1(5)
                    if rs[0]:
                        print2(rs[1])
                        return True  # 上面报错，这里直接获取wifi状态，如果已连接，也返回True
                except RuntimeError:
                    print2('RuntimeError get_wifi_conn_status 2')
                except Exception as e:
                    print2(str(e))
                print2('连接wifi( %s %s )失败，状态等待%s秒，等待5秒后重新连接，已花费%2.f秒' % (
                    self.ssid, self.psw, status_timeout, time.time() - s))
                # tag = True
                self.sleep1(5)
            except Exception as e:
                print2(str(e))

        print2('连接wifi超时（%s），连接失败' % timeout)
        return False

    def _rem_c_more1(self, func, *args, timeout=16):
        # 没出现过禁用启用网卡失败的情况，所以这里计时超时了也没关系
        print2(f'执行{func.__name__} 参数{args} end')
        s = time.time()
        while time.time() - s < timeout:
            try:
                return func(*args)
                break
            except:
                print2(traceback.format_exc())
                print2('%s，重新连接，已花费%2.f秒' % (func, time.time() - s))
                self.sleep1(1.5)
                raise

    def _rem_c_more(self, text, *args, timeout=30):
        # 没出现过禁用启用网卡失败的情况，所以这里计时超时了也没关系
        s = time.time()

        while time.time() - s < timeout:
            try:
                return self.rem_c.run_server(text, *args)
            except:
                cur_conn_wifi_name = self.han.wi.get_wifi_conn_name()
                if cur_conn_wifi_name != self.ssid:
                    print2(f'wifi断开，尝试重连中{self.ssid_text} {self.start_encrypt}')
                    if self._conn_wifi_more(self.ssid_text, self.start_encrypt, timeout=120):
                        print2('连接wifi成功')
                    else:
                        t = '重连wifi失败(120s)，ssid: %s,停止运行，请检查' % self.ssid
                        print_txt(t)
                        raise Exception(t)
                else:
                    print2(f'wifi连接正常')
                    print2('%s，重新尝试远程，已花费%2.f秒' % (text, time.time() - s))
                    self.sleep1(2)

    def _iperf_test(self, text, direction=''):

        # if self.iperf_normal:
        print2('客户端作为 iperf 客户端 进行打流测试')
        self._iperf_test_normal(text, direction)

    def get_iperf_rs_list(self):
        return self.ipe_c.rs_list

    def check_value_stable(self, get_value_func, timeout=30):
        """等待本机 iperf 客户端真正结束，再取完整日志。"""
        timeout = max(5, int(timeout))
        print2(f'等待打流结束，最多{timeout}秒')
        th = getattr(self, 'iperf_c_th', None)
        if th is not None:
            th.join(timeout=float(timeout))
            # 再留 1 秒，避免最后几行还没进 rs_list
            self.sleep1(1)
            rows = len(get_value_func() or [])
            if th.is_alive():
                print2(f'等待 iperf 客户端超时，当前日志行数 {rows}')
                return False
            text = ''.join(get_value_func() or [])
            print2(f'iperf 客户端已结束，日志行数 {rows}')
            if not iperf_log_has_final_summary(text):
                print2('警告：日志中未见最终 receiver/sender 汇总')
            return True
        # 无客户端线程时，退化为等待最终汇总关键字
        start_time = time.time()
        while time.time() - start_time < timeout:
            text = ''.join(get_value_func() or [])
            if iperf_log_has_final_summary(text):
                print2('已捕获 iperf 最终汇总')
                return True
            self.sleep1(1)
        print2('等待打流超时')
        return False

    def _iperf_wifi_recept(self, cmd, str1='第一次', try_index=1):
        print2(f'开始{str1}WIFI接收(上传)方向打流')
        monitor = self._begin_iperf_monitor('rx', try_index=try_index)
        s_rs = ''
        try:
            try:
                self._rem_c_more('iperf_delete_s_process')
                self._rem_c_more('iperf_run_server', self.iperf_s_ip)  # 连接wifi后再开服务器
            except:
                print2(traceback.format_exc())
                raise Exception('远程电脑开启iperf服务端失败')
            print2('远程电脑已开启iperf服务端')

            self.iperf_c_th = threading.Thread(target=self.ipe_c.run_client, args=(
                self.iperf_c_ip, self.iperf_s_ip, cmd,))  # 正向，客户端向服务端打，服务端接收的流量就是WIFI接收(上传)的流量
            self.iperf_c_th.start()
            print2(f'{str1}正向（WIFI接收(上传)方向）打流中')
            self.check_value_stable(self.get_iperf_rs_list, timeout=int(self.stream_time) + 25)
            c_rs = self.ipe_c.get_rs()
            print2('iperf client:\n', c_rs)
            try:
                s_rs = self._rem_c_more('get_iperf_s_rs', timeout=100)
            except:
                print2(traceback.format_exc())
                raise Exception(f'{str1}WIFI接收(上传)方向打流，获取远程电脑iperf服务端打流结果失败')
            print2('iperf server:\n', s_rs)
            self._save_iperf_json_sidecar(
                s_rs,
                sym='SUM',
                mode='point',
                direction='rx',
                try_index=try_index,
                display_name=getattr(self, 'current_display_name', ''),
                stage_name=getattr(self, 'current_test_stage', ''),
                cycle_num=getattr(self, 'current_test_cycle_num', ''),
                source_side='server',
            )
            return s_rs
        finally:
            self._end_iperf_monitor(monitor, s_rs)

    def _iperf_wifi_send(self, cmd, str1='第一次', try_index=1):
        print2(f'开始{str1}WIFI发送(下载)方向打流')
        monitor = self._begin_iperf_monitor('tx', try_index=try_index)
        c_rs = ''
        try:
            try:
                self._rem_c_more('iperf_delete_s_process')
                self._rem_c_more('iperf_run_server', self.iperf_s_ip)
            except:
                print2(traceback.format_exc())
                raise Exception('远程电脑开启iperf服务端失败')
            print2('远程电脑已开启iperf服务端')
            self.iperf_c_th = threading.Thread(target=self.ipe_c.run_client,
                                               args=(self.iperf_c_ip, self.iperf_s_ip, cmd + ' -R',))
            self.iperf_c_th.start()
            print2(f'{str1}反向（WIFI发送(下载)方向）打流中')
            self.check_value_stable(self.get_iperf_rs_list, timeout=int(self.stream_time) + 25)
            c_rs = self.ipe_c.get_rs()  # 反向，服务端向客户端打，客户端发送的流量就是WIFI发送(下载)的流量
            print2('iperf client:\n', c_rs)
            s_rs = self._rem_c_more('get_iperf_s_rs', timeout=100)
            print2('iperf server:\n', s_rs)
            self._save_iperf_json_sidecar(
                c_rs,
                sym='SUM',
                mode='point',
                direction='tx',
                try_index=try_index,
                display_name=getattr(self, 'current_display_name', ''),
                stage_name=getattr(self, 'current_test_stage', ''),
                cycle_num=getattr(self, 'current_test_cycle_num', ''),
                source_side='client',
            )
            return c_rs
        finally:
            self._end_iperf_monitor(monitor, c_rs)

    def _iperf_test_normal(self, text, direction=''):
        cmd = '-t %s ' % self.stream_time + self.iperf_args
        directions = self._selected_iperf_directions(direction)
        if not directions:
            print2('未选择 iperf 打流方向，跳过')
            return
        if 'rx' in directions:
            s_rs = self._iperf_wifi_recept(cmd, try_index=1)
            try:
                wifi_recept = self._get_wifi_rs_num(s_rs, 'WIFI接收(上传)速率为')
            except Exception:
                print2('打流结果异常，开始检查并重试')
                cur_conn_wifi_name = self.check_cur_wifi_name()
                if cur_conn_wifi_name == self.ssid:
                    print2('wifi未断开，获取网卡协商速率后重新打流')
                    self.get_nic_max_speed()
                else:
                    print2('发现wifi断开，尝试重新连接wifi')
                    self._conn_wifi_more(text, self.start_encrypt)
                s_rs = self._iperf_wifi_recept(cmd, '第二次', try_index=2)
                try:
                    wifi_recept = self._get_wifi_rs_num(s_rs, 'WIFI接收(上传)速率为')
                except Exception:
                    print2('打流失败')
                    self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = f'打流失败{s_rs[-120:]}'
                    if 'tx' in directions:
                        self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = f'打流失败{s_rs[-120:]}'
                    self._write_xls()
                    return
            self.iperf_test_dic['WIFI接收(上传)(Mbps)'] = wifi_recept

        if 'tx' in directions:
            c_rs = self._iperf_wifi_send(cmd, try_index=1)
            try:
                wifi_send = self._get_wifi_rs_num(c_rs, 'WIFI发送(下载)速率为')
            except Exception:
                print2('打流结果异常，开始检查并重试')
                cur_conn_wifi_name = self.check_cur_wifi_name()
                if cur_conn_wifi_name == self.ssid:
                    print2('wifi未断开，获取网卡协商速率后重新打流')
                    self.get_nic_max_speed()
                else:
                    print2('发现wifi断开，尝试重新连接wifi')
                    self._conn_wifi_more(text, self.start_encrypt)

                c_rs = self._iperf_wifi_send(cmd, '第二次', try_index=2)
                try:
                    wifi_send = self._get_wifi_rs_num(c_rs, 'WIFI发送(下载)速率为')
                except Exception:
                    print2('打流失败')
                    self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = f'打流失败{c_rs[-120:]}'
                    self._write_xls()
                    return
            self.iperf_test_dic['WIFI发送(下载)(Mbps)'] = wifi_send

        self._write_xls()

    @start_thread()
    @_button_ctrl
    @err_print
    def conn_wifi(self, event):
        '''检查客户端输入的内容，并获取内容'''
        self.stop_tag = False
        self.han.wi.stop_tag=False

        if self.checkBox_24g.IsChecked():
            self.psw = self.text_psw24.GetValue()
            self.ssid = self.text_ssid24.GetValue()
            if not self._must_mess(['2.4g 密码','2.4g ssid'], [self.psw,self.ssid]):
                return
        elif self.checkBox_5g.IsChecked():
             self.psw = self.text_psw5.GetValue()
             self.ssid = self.text_ssid5.GetValue()
             if not self._must_mess(['5g 密码','5g ssid'], [self.psw,self.ssid]):
                 return
        elif self.checkBox_6g.IsChecked():
            self.psw = self.text_psw6.GetValue()
            self.ssid = self.text_ssid6.GetValue()
            if not self._must_mess(['6g 密码', '6g ssid'], [self.psw, self.ssid]):
                return
        else:
            raise Exception('2.4g / 5g / 6g 至少勾选一个')
        encry = self.text_encryption.GetValue()
        self.start_encrypt = encry
        if not self._must_mess(['加密方式'], [encry]):
            return
        self.client_nic_name = self.choice_nic_name_client.GetValue()
        self.han.data_d['desc'] = self.client_nic_name
        self.han.wi.set_nic(self.client_nic_name)
        self.han.connect_reg()
        cur_conn_wifi_name = self.han.wi.get_wifi_conn_name()
        if cur_conn_wifi_name and cur_conn_wifi_name != self.ssid:
            self.han.delete_wifi_profile(cur_conn_wifi_name)
        elif cur_conn_wifi_name==self.ssid:
            print2(f'已连接上{self.ssid}')
            return
        # print2(self.han.wi.get_wifi_power_with_retry(self.ssid))
        for i in range(5):
            if self.stop_tag:
                return
            if self.start_encrypt=='wpa3':
                if self.han.connect_wifi_wpa3(self.ssid, self.psw, xml_name):
                    break
            else:
                self.han.connect_wifi(self.ssid, self.psw, encry)
            try:
                if not self.han.conn_rs:
                    rs = self.han.wi.get_wifi_conn_status(self.ssid)
                else:
                    rs = [True, 'wpa3 conn success']
                    self.sleep1(5)
                if rs[0]:
                    break
            except:
                print2(f'连接{self.ssid}失败，{traceback.format_exc()}重试')
        if not self.han.conn_rs:
            cur_wifi = self.han.wi.get_wifi_conn_name()
            if cur_wifi!=self.ssid:
                raise Exception(f'连接{self.ssid}失败')
        self.refresh_nic_client()
        self.button_connect_server.Enable()
      
    @start_thread()
    @_button_ctrl
    def connect_server(self, event=''):
        if not is_admin():
            print2('需要以管理员权限打开')
            wx.MessageBox('需要以管理员权限打开')
            return
        self.server_PC = self.text_server_PC.GetValue()
        self.remote_port = self.text_remote_port.GetValue()
        if not self._must_mess(['server PC'], [self.server_PC], 'param'):
            return False
        print2('%s...\n' % self.button_connect_server.GetLabel())
        sys.stdout = self.text_log_client
        self.rem_c.connect_server(self.server_PC, self.remote_port)
        c_rs = self.rem_c.get_server_func()
        if not c_rs[0]:
            wx.MessageBox(str(c_rs[1]))
            print2(str(c_rs[1]) + '\n')
        else:
            print2('连接远程计算机%s:%s成功\n' % (self.server_PC, self.remote_port))
            self.connect_server_tag = True
            self.button_conn_wifi.Enable()
            # if self.args_tag:
        self.button_start_client.Enable()
        self.button_start_roaming.Enable()
            # print2(c_rs)

    def _ignore_error(self, func, *args, **kwargs):
        try:
            func(*args, **kwargs)
        except Exception as e:
            print2(e)

    @start_thread()
    @_button_ctrl
    def stop_client(self, event=''):
        if event:
            print2('%s...\n' % self.button_stop_client.GetLabel())
        else:
            sys.stdout = self.oldstdout
        self.stop_tag = True
        self.han.wi.stop_tag = True
        try:
            ping_obj2.controller.stop_ping()
        except:
            pass
        try:
            ping_obj1.controller.stop_ping()
        except:
            pass
        # if 'conn_wifi_thread' in dir(self):
        #     self._ignore_error(stop_thread, self.conn_wifi_thread)

        if 'start_client_thread' in dir(self):
            # stop_thread(self.start_client_thread)
            self._ignore_error(stop_thread, self.start_client_thread)

        if 'start_roaming_thread' in dir(self):
            # stop_thread(self.start_roaming_thread)
            self._ignore_error(stop_thread, self.start_roaming_thread)
        if not event:
            if 'connect_server_thread' in dir(self):
                self._ignore_error(stop_thread, self.connect_server_thread)
        if event:
            print2('客户端已终止运行\n')



    # @start_thread()
    # def show_all_args(self, event=''):
    #     print2('%s...\n' % self.button_show_all_args.GetLabel())
    #     self.button_show_all_args.Disable()
    #     # print2('\n基本测试参数如下:\n')
    #     # print2('onu ip: %s\n' % self.onu_ip)
    #     # print2('server PC: %s\n' % self.server_PC)
    #     # print2('stream time: %s\n' % self.stream_time)
    #     # print2('onu user: %s\n' % self.onu_user)
    #     # print2('onu psw: %s\n' % self.onu_psw)
    #     if self.test24:
    #         print2('\n2.4g wifi测试参数如下:')
    #         print2('wifi测试参数  频宽: %s, 信道: %s, 加密方式: %s' % (
    #             self.start_channelWidth24, self.start_channelNumber24, self.start_encrypt24))
    #         # print2('频宽: %s' % self.all_channelWidth24_l)
    #         # print2('20 HMz信道: %s' % self.all_channelNumber20_24_l)
    #         # print2('40 HMz信道: %s' % self.all_channelNumber40_24_l)
    #         # if 'ctlband_l' in dir(self):
    #         #     print2('上边带40 HMz信道: %s' % self.up_band_channelNumber)
    #         #     print2('下边带40 HMz信道: %s' % self.low_band_channelNumber)
    #         # print2('加密方式: %s' % self.all_encrypt24_l)
    #         # print2('ONU WiFi协议: %s' % self.onu_wifi_pro24)
    #         # print2('wifi协议测试参数:', self.wifi_pro24_dic)
    #     if self.test5:
    #         print2('\n5g wifi测试参数如下:')
    #         print2('wifi测试参数  频宽: %s, 信道: %s, 加密方式: %s' % (
    #             self.start_channelWidth5, self.start_channelNumber5, self.start_encrypt5))
    #         # print2('频宽: %s' % self.all_channelWidth5_l)
    #         # print2('40 HMz信道: %s' % self.all_channelNumber40_5_l)
    #         # print2('80 HMz信道: %s' % self.all_channelNumber80_5_l)
    #         # if self.all_channelNumber204080_5_l:
    #         #     print2('20/40/80 HMz信道: %s' % self.all_channelNumber204080_5_l)
    #         # if 'all_channelNumber160_5_l' in dir(self):
    #         #     print2('160 HMz信道: %s' % self.all_channelNumber160_5_l)
    #         # print2('加密方式: %s' % self.all_encrypt5_l)
    #         # print2('ONU WiFi协议: %s' % self.onu_wifi_pro5)
    #         # print2('wifi协议测试参数:', self.wifi_pro5_dic)
    #     # print2('\n网卡配置1: %s' % self.all_WirelessMode_l)
    #     # print2('\n网卡配置2: %s' % self.all_IEEE11nMode_l)
    #
    #     self.button_show_all_args.Enable()

    def nic_name_client_choice(self, event):
        event.Skip()

    def nic_name_client(self, event):
        event.Skip()

    def clear_log_client(self, event):
        self.text_log_client.SetValue('')
        # print2(self.rem_c.get_data())
        # try:
        #     self.exc.set_file(self.iperf_xlsName, sheetName)
        # except:
        #     self.exc.create_file(self.iperf_xlsName, sheetName)
        #     self.exc.set_file(self.iperf_xlsName, sheetName)
        # self.exc.get_write_obj()
        # self.rem_c.send_data({'iperf_port': '5005', 'ssid5': 'FTTH_8C2FB4_5G', 'psw5': '12345678',
        #               'nic_name_server': 'Intel(R) Dual Band Wireless-AC 3168'})
        # self.ssid5 = 'FTTH_8C2FB4_5G'
        # self.psw='12345678'
        # self.rem_c.run_server('set_nic')
        # self._conn_wifi_more('ssid5', 'WPA2')

        # self.rem_c.run_server('set_nic')
        # self._rem_c_more('disable_nic')  # 因为没出现过禁用启用失败的情况，所以只做
        # # self.rem_c.run_server('check_nic_status',False)
        # self._rem_c_more('check_nic_status', False)
        # self._rem_c_more('enable_nic')
        # self._rem_c_more('check_nic_status', True)

    # def refresh_nic_client(self, event=''):
    #     if event:
    #         print2('%s...\n' % self.button_refresh_nic_client.GetLabel())
    #     reg.get_nic_obj(NetEnabled=True)
    #     self.nic_name_client_l = reg.get_nic()
    #     # print2('self.nic_name_client_l',self.nic_name_client_l)
    #     self.choice_nic_name_client.Set(self.nic_name_client_l[::-1])
    #     for i,v in enumerate(self.nic_name_client_l):
    #         if 'usb' in v.lower():
    #             self.choice_nic_name_client.SetSelection(i)
    #             return
    #
    #     self.choice_nic_name_client.SetSelection(0)

def run_app():
    try:
        # 创建 wxPython 应用程序实例
        app = wx.App(False)
        # 创建主窗口实例
        frame = robot_wifi(None)
        # 显示主窗口
        frame.Show(True)
        # 启动应用程序的主事件循环
        app.MainLoop()
    except Exception as e:
        print2(f"应用程序启动失败: {e}")


if __name__ == "__main__":
    run_app()


