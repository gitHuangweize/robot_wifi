# -*- coding: utf-8 -*-

###########################################################################
## Python code generated with wxFormBuilder (version Oct 26 2018)
## http://www.wxformbuilder.org/
##
## PLEASE DO *NOT* EDIT THIS FILE!
###########################################################################

import wx
import wx.xrc
import time

###########################################################################
## Class MyFrame
###########################################################################
init_txt = 'Tools\\init.txt'


def _read_init_text(path):
    raw = open(path, 'rb').read()
    for enc in ('utf-8-sig', 'utf-8', 'gbk', 'cp936'):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        text = raw.decode('utf-8', errors='replace')
    # 丢失 # 的注释行（如「默认值」）会令 exec 报 NameError
    fixed = []
    for line in text.splitlines():
        stripped = line.strip()
        if (
            stripped
            and not stripped.startswith('#')
            and '=' not in stripped
            and not stripped.startswith(('import ', 'from ', 'def ', 'class ', '@'))
        ):
            fixed.append('#' + stripped)
        else:
            fixed.append(line.rstrip('\r'))
    return '\n'.join(fixed).strip() + '\n'


a = _read_init_text(init_txt)
exec(a)

# Backward-compatible defaults for older init.txt files that may miss newer keys.
_init_defaults = {
    'iperf_args': '',
    'save_iperf_json': '0',
    'compare_onu_ip': '',
    'compare_test_enable': '1',
    'compare_ssid24': '',
    'compare_psw24': '',
    'compare_ssid5': '',
    'compare_psw5': '',
    'compare_ssid6': '',
    'compare_psw6': '',
    'telnet_enable': '0',
    'telnet_host': '',
    'telnet_port': '23',
    'telnet_username': '',
    'telnet_password': '',
    'telnet_prompt': '#',
    'telnet_apply_cmds': '',
    'telnet_restore_cmds': '',
    'telnet_auto_initial_cmds': '',
    'telnet_auto_restore_cmds': '',
    'antenna1_enable': '0',
    'antenna1_cmds': '',
    'antenna2_enable': '0',
    'antenna2_cmds': '',
    'antenna3_enable': '0',
    'antenna3_cmds': '',
    'antenna4_enable': '0',
    'antenna4_cmds': '',
    'roaming_speed': '10M',
    'skip_robot': '0',
    'skip_robot_point': '工位点',
    'iperf_rx': '1',
    'iperf_tx': '1',
}
for _key, _value in _init_defaults.items():
    globals().setdefault(_key, _value)


class MyFrame(wx.Frame):

    def __init__(self, parent):
        from mylib.app_version import get_window_title
        wx.Frame.__init__(self, parent, id=wx.ID_ANY, title=get_window_title(), pos=wx.DefaultPosition,
                          size=wx.Size(1000, 750), style=wx.DEFAULT_FRAME_STYLE | wx.TAB_TRAVERSAL)

        self.SetSizeHints(wx.DefaultSize, wx.DefaultSize)

        bSizer19 = wx.BoxSizer(wx.VERTICAL)

        self.wifi = wx.Notebook(self, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, 0)
        self.m_panel72 = wx.Panel(self.wifi, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL)
        bSizer391 = wx.BoxSizer(wx.HORIZONTAL)

        bSizer4721 = wx.BoxSizer(wx.VERTICAL)

        bSizer4721.SetMinSize(wx.Size(200, -1))
        bSizer411 = wx.BoxSizer(wx.VERTICAL)

        bSizer411.SetMinSize(wx.Size(300, -1))
        bSizer45222 = wx.BoxSizer(wx.VERTICAL)

        self.m_staticText152161 = wx.StaticText(self.m_panel72, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition,
                                                wx.Size(-1, 25), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText152161.Wrap(-1)

        self.m_staticText152161.SetFont(
            wx.Font(11, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL, False, "宋体"))

        bSizer45222.Add(self.m_staticText152161, 0, wx.ALL | wx.ALIGN_CENTER_HORIZONTAL, 5)

        bSizer411.Add(bSizer45222, 0, wx.ALIGN_CENTER_HORIZONTAL, 5)

        bSizer521 = wx.BoxSizer(wx.HORIZONTAL)

        self.button_start_server = wx.Button(self.m_panel72, wx.ID_ANY, u"开启服务器", wx.DefaultPosition,
                                             wx.Size(85, -1), 0)
        bSizer521.Add(self.button_start_server, 0, wx.ALL, 5)

        self.button_stop_server = wx.Button(self.m_panel72, wx.ID_ANY, u"关闭服务器", wx.DefaultPosition,
                                            wx.Size(85, -1), 0)
        self.button_stop_server.Enable(False)

        bSizer521.Add(self.button_stop_server, 0, wx.TOP | wx.BOTTOM | wx.RIGHT, 5)

        bSizer411.Add(bSizer521, 1, wx.ALIGN_CENTER_HORIZONTAL, 5)

        bSizer831 = wx.BoxSizer(wx.HORIZONTAL)

        bSizer831.SetMinSize(wx.Size(-1, 150))

        bSizer411.Add(bSizer831, 1, wx.EXPAND, 5)

        bSizer4721.Add(bSizer411, 1, wx.EXPAND, 5)

        bSizer391.Add(bSizer4721, 0, wx.EXPAND, 5)

        bSizer401 = wx.BoxSizer(wx.VERTICAL)

        bSizer901111 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText152122 = wx.StaticText(self.m_panel72, wx.ID_ANY, u"测试网卡", wx.DefaultPosition,
                                                wx.Size(60, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText152122.Wrap(-1)

        bSizer901111.Add(self.m_staticText152122, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)

        choice_nic_name_serverChoices = []
        self.choice_nic_name_server = wx.ComboBox(self.m_panel72, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition,
                                                  wx.Size(-1, -1), choice_nic_name_serverChoices, wx.CB_READONLY)
        self.choice_nic_name_server.SetSelection(0)
        bSizer901111.Add(self.choice_nic_name_server, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.button_refresh_nic_server = wx.Button(self.m_panel72, wx.ID_ANY, u"刷新网卡", wx.DefaultPosition,
                                                   wx.DefaultSize, 0)
        bSizer901111.Add(self.button_refresh_nic_server, 0, wx.ALL, 5)

        self.button_clear_log_server = wx.Button(self.m_panel72, wx.ID_ANY, u"Clear Log", wx.DefaultPosition,
                                                 wx.DefaultSize, 0)
        bSizer901111.Add(self.button_clear_log_server, 0, wx.ALL | wx.ALIGN_BOTTOM, 5)

        bSizer401.Add(bSizer901111, 0, wx.EXPAND, 5)

        bSizer351 = wx.BoxSizer(wx.VERTICAL)

        self.text_log_server = wx.TextCtrl(self.m_panel72, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition,
                                           wx.Size(300, -1), wx.TE_MULTILINE | wx.TE_READONLY)
        bSizer351.Add(self.text_log_server, 1, wx.ALL | wx.EXPAND, 5)

        bSizer401.Add(bSizer351, 1, wx.EXPAND, 5)

        bSizer391.Add(bSizer401, 1, wx.EXPAND, 5)

        self.m_panel72.SetSizer(bSizer391)
        self.m_panel72.Layout()
        bSizer391.Fit(self.m_panel72)
        self.wifi.AddPage(self.m_panel72, u"server", False)
        self.m_panel71 = wx.Panel(self.wifi, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, 0)
        bSizer39 = wx.BoxSizer(wx.HORIZONTAL)

        bSizer472 = wx.BoxSizer(wx.VERTICAL)

        bSizer472.SetMinSize(wx.Size(200, -1))
        self.client_left = wx.BoxSizer(wx.VERTICAL)

        self.client_left.SetMinSize(wx.Size(250, -1))

        bSizer45221 = wx.BoxSizer(wx.HORIZONTAL)

        self.checkBox_ping = wx.CheckBox(self.m_panel71, wx.ID_ANY, u"ping测试", wx.DefaultPosition, wx.DefaultSize, 0)
        tmp = [True if ping == '1' else False]
        self.checkBox_ping.SetValue(tmp[0])

        bSizer45221.Add(self.checkBox_ping, 0, wx.ALL, 5)

        self.checkBox_iperf = wx.CheckBox(self.m_panel71, wx.ID_ANY, u"iperf测试", wx.DefaultPosition, wx.DefaultSize,
                                          0)
        tmp = [True if iperf == '1' else False]
        self.checkBox_iperf.SetValue(tmp[0])
        bSizer45221.Add(self.checkBox_iperf, 0, wx.ALL, 5)

        self.client_left.Add(bSizer45221, 0, wx.ALIGN_CENTER_HORIZONTAL, 5)

        bSizer45221 = wx.BoxSizer(wx.HORIZONTAL)

        self.checkBox_24g = wx.CheckBox(self.m_panel71, wx.ID_ANY, u"2.4g", wx.DefaultPosition, wx.DefaultSize, 0)
        self.checkBox_24g.SetValue(True)
        bSizer45221.Add(self.checkBox_24g, 0, wx.ALL, 5)

        self.checkBox_5g = wx.CheckBox(self.m_panel71, wx.ID_ANY, u"5g", wx.DefaultPosition, wx.DefaultSize, 0)
        self.checkBox_5g.SetValue(True)

        bSizer45221.Add(self.checkBox_5g, 0, wx.ALL, 5)

        self.checkBox_6g = wx.CheckBox(self.m_panel71, wx.ID_ANY, u"6g", wx.DefaultPosition, wx.DefaultSize, 0)
        self.checkBox_6g.SetValue(False)
        bSizer45221.Add(self.checkBox_6g, 0, wx.ALL, 5)

        self.client_left.Add(bSizer45221, 0, wx.ALIGN_CENTER_HORIZONTAL, 5)

        bSizer4521 = wx.BoxSizer(wx.HORIZONTAL)

        self.staticText_ssid24 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"2.4g ssid", wx.DefaultPosition,
                                               wx.Size(80, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.staticText_ssid24.Wrap(-1)

        bSizer4521.Add(self.staticText_ssid24, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_ssid24 = wx.TextCtrl(self.m_panel71, wx.ID_ANY, f'{ssid24}', wx.DefaultPosition, wx.Size(-1, -1), 0)
        self.text_ssid24.Enable(True)

        bSizer4521.Add(self.text_ssid24, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.client_left.Add(bSizer4521, 0, wx.EXPAND, 5)

        bSizer45212 = wx.BoxSizer(wx.HORIZONTAL)

        self.staticText_psw24 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"2.4g 密码", wx.DefaultPosition,
                                              wx.Size(80, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.staticText_psw24.Wrap(-1)

        bSizer45212.Add(self.staticText_psw24, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_psw24 = wx.TextCtrl(self.m_panel71, wx.ID_ANY, u"%s" % psw24, wx.DefaultPosition, wx.Size(-1, -1), 0)
        bSizer45212.Add(self.text_psw24, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.client_left.Add(bSizer45212, 0, wx.EXPAND, 5)

        bSizer45211 = wx.BoxSizer(wx.HORIZONTAL)

        self.staticText_ssid5 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"5g ssid", wx.DefaultPosition,
                                              wx.Size(80, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.staticText_ssid5.Wrap(-1)

        bSizer45211.Add(self.staticText_ssid5, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_ssid5 = wx.TextCtrl(self.m_panel71, wx.ID_ANY, f'{ssid5}', wx.DefaultPosition, wx.Size(-1, -1), 0)
        self.text_ssid5.Enable(True)

        bSizer45211.Add(self.text_ssid5, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.client_left.Add(bSizer45211, 0, wx.EXPAND, 5)

        bSizer452121 = wx.BoxSizer(wx.HORIZONTAL)

        self.staticText_psw5 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"5g 密码", wx.DefaultPosition, wx.Size(80, -1),
                                             wx.ALIGN_CENTER_HORIZONTAL)
        self.staticText_psw5.Wrap(-1)

        bSizer452121.Add(self.staticText_psw5, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_psw5 = wx.TextCtrl(self.m_panel71, wx.ID_ANY, u"%s" % psw5, wx.DefaultPosition, wx.Size(-1, -1), 0)
        bSizer452121.Add(self.text_psw5, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.client_left.Add(bSizer452121, 0, wx.EXPAND, 5)

        bSizer4521 = wx.BoxSizer(wx.HORIZONTAL)

        self.staticText_ssid6 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"6g ssid", wx.DefaultPosition,
                                              wx.Size(80, -1),
                                              wx.ALIGN_CENTER_HORIZONTAL)
        self.staticText_ssid6.Wrap(-1)

        bSizer4521.Add(self.staticText_ssid6, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_ssid6 = wx.TextCtrl(self.m_panel71, wx.ID_ANY, f'{ssid6}', wx.DefaultPosition, wx.Size(-1, -1), 0)
        self.text_ssid6.Enable(True)

        bSizer4521.Add(self.text_ssid6, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.client_left.Add(bSizer4521, 0, wx.EXPAND, 5)

        bSizer45212 = wx.BoxSizer(wx.HORIZONTAL)

        self.staticText_psw6 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"6g 密码", wx.DefaultPosition, wx.Size(80, -1),
                                             wx.ALIGN_CENTER_HORIZONTAL)
        self.staticText_psw6.Wrap(-1)

        bSizer45212.Add(self.staticText_psw6, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_psw6 = wx.TextCtrl(self.m_panel71, wx.ID_ANY, u"%s" % psw6, wx.DefaultPosition, wx.Size(-1, -1), 0)
        bSizer45212.Add(self.text_psw6, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.client_left.Add(bSizer45212, 0, wx.EXPAND, 5)

        bSizer31 = wx.BoxSizer(wx.HORIZONTAL)

        bSizer31.SetMinSize(wx.Size(-1, 30))
        # bSizer36 = wx.BoxSizer( wx.VERTICAL )

        # bSizer36.SetMinSize( wx.Size( 90,30 ) )
        # self.radio_one = wx.RadioButton( self.m_panel71, wx.ID_ANY, u"one", wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
        # self.radio_one.SetMinSize( wx.Size( -1,20 ) )
        #
        # bSizer36.Add( self.radio_one, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_CENTER_HORIZONTAL, 5 )
        #
        #
        # bSizer31.Add( bSizer36, 1, wx.ALIGN_BOTTOM|wx.EXPAND, 5 )
        #
        # bSizer361 = wx.BoxSizer( wx.VERTICAL )
        #
        # bSizer361.SetMinSize( wx.Size( 90,30 ) )
        # self.radio_all = wx.RadioButton( self.m_panel71, wx.ID_ANY, u"all", wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
        # self.radio_all.SetValue( True )
        # self.radio_all.SetMinSize( wx.Size( -1,20 ) )
        #
        # bSizer361.Add( self.radio_all, 0, wx.ALL|wx.ALIGN_CENTER_VERTICAL|wx.ALIGN_CENTER_HORIZONTAL, 5 )
        #
        #
        # bSizer31.Add( bSizer361, 1, wx.ALIGN_BOTTOM|wx.EXPAND, 5 )
        #
        #
        # self.client_left.Add( bSizer31, 0, wx.ALIGN_CENTER_HORIZONTAL, 5 )

        bSizer45223 = wx.BoxSizer(wx.VERTICAL)

        self.m_staticText152162 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"---当前运行配置---", wx.DefaultPosition,
                                                wx.Size(-1, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText152162.Wrap(-1)

        self.m_staticText152162.SetFont(
            wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL, False, "宋体"))
        self.m_staticText152162.SetForegroundColour(wx.SystemSettings.GetColour(wx.SYS_COLOUR_GRAYTEXT))
        self.m_staticText152162.SetBackgroundColour(wx.SystemSettings.GetColour(wx.SYS_COLOUR_BTNHIGHLIGHT))

        bSizer45223.Add(self.m_staticText152162, 0, wx.ALL | wx.ALIGN_CENTER_HORIZONTAL, 5)

        self.client_left.Add(bSizer45223, 0, wx.EXPAND, 5)

        bSizer451 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText151 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"加密方式", wx.DefaultPosition,
                                             wx.Size(80, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText151.Wrap(-1)

        bSizer451.Add(self.m_staticText151, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_encryption = wx.TextCtrl(self.m_panel71, wx.ID_ANY, f'{encry}', wx.DefaultPosition, wx.Size(-1, -1),
                                           wx.TE_CENTER)
        self.text_encryption.Enable(True)

        bSizer451.Add(self.text_encryption, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.client_left.Add(bSizer451, 0, wx.EXPAND, 5)

        bSizer453 = wx.BoxSizer(wx.HORIZONTAL)

        self.text_bandwidth1 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"当前wifi", wx.DefaultPosition,
                                             wx.Size(80, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.text_bandwidth1.Wrap(-1)

        bSizer453.Add(self.text_bandwidth1, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_wifi = wx.TextCtrl(self.m_panel71, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size(-1, -1),
                                     wx.TE_CENTER)
        self.text_wifi.Enable(False)

        bSizer453.Add(self.text_wifi, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.client_left.Add(bSizer453, 0, wx.EXPAND, 5)

        bSizer452 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText152 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"功率(dBm)", wx.Point(-1, -1), wx.Size(80, -1),
                                             wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText152.Wrap(-1)

        bSizer452.Add(self.m_staticText152, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_wireless_power = wx.TextCtrl(self.m_panel71, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition,
                                               wx.Size(-1, -1), wx.TE_CENTER)
        self.text_wireless_power.Enable(False)

        bSizer452.Add(self.text_wireless_power, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.client_left.Add(bSizer452, 0, wx.EXPAND, 5)

        bSizer45 = wx.BoxSizer(wx.HORIZONTAL)

        self.text_bandwidth = wx.StaticText(self.m_panel71, wx.ID_ANY, u"测试点", wx.DefaultPosition, wx.Size(80, -1),
                                            wx.ALIGN_CENTER_HORIZONTAL)
        self.text_bandwidth.Wrap(-1)

        bSizer45.Add(self.text_bandwidth, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_poi = wx.TextCtrl(self.m_panel71, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size(-1, -1),
                                    wx.TE_CENTER)
        self.text_poi.Enable(False)

        bSizer45.Add(self.text_poi, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.client_left.Add(bSizer45, 0, wx.EXPAND, 5)

        bSizer9011 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText3511 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"打流次数", wx.DefaultPosition,
                                              wx.Size(80, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText3511.Wrap(-1)

        bSizer9011.Add(self.m_staticText3511, 0, wx.ALL | wx.ALIGN_CENTER_VERTICAL, 5)

        self.text_liu_num = wx.TextCtrl(self.m_panel71, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size(-1, -1),
                                        wx.TE_CENTER)
        self.text_liu_num.Enable(False)

        bSizer9011.Add(self.text_liu_num, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        #
        #
        self.client_left.Add(bSizer9011, 0, wx.EXPAND, 5)

        bSizer45214 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText15215 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"开始时间", wx.DefaultPosition,
                                               wx.Size(85, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText15215.Wrap(-1)

        bSizer45214.Add(self.m_staticText15215, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_start_time = wx.TextCtrl(self.m_panel71, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition,
                                           wx.Size(-1, -1), wx.TE_CENTER)
        self.text_start_time.Enable(False)

        bSizer45214.Add(self.text_start_time, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.client_left.Add(bSizer45214, 0, wx.EXPAND, 5)
        #
        # bSizer452141 = wx.BoxSizer( wx.HORIZONTAL )
        #
        # self.m_staticText152151 = wx.StaticText( self.m_panel71, wx.ID_ANY, u"网卡配置2", wx.DefaultPosition, wx.Size( 80,-1 ), wx.ALIGN_CENTER_HORIZONTAL )
        # self.m_staticText152151.Wrap( -1 )
        #
        # bSizer452141.Add( self.m_staticText152151, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
        #
        # self.text_IEEE11nMode = wx.TextCtrl( self.m_panel71, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition, wx.Size( -1,-1 ), wx.TE_CENTER )
        # self.text_IEEE11nMode.Enable( False )
        #
        # bSizer452141.Add( self.text_IEEE11nMode, 1, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )

        # self.client_left.Add( bSizer452141, 0, wx.ALIGN_CENTER_HORIZONTAL|wx.EXPAND, 5 )

        bSizer83 = wx.BoxSizer(wx.HORIZONTAL)

        self.button_conn_wifi = wx.Button(self.m_panel71, wx.ID_ANY, u"连接wifi", wx.DefaultPosition, wx.Size(-1, -1),
                                          0)
        self.button_conn_wifi.Enable(True)

        bSizer83.Add(self.button_conn_wifi, 0, wx.ALL, 5)

        self.button_connect_server = wx.Button(self.m_panel71, wx.ID_ANY, u"远程连接", wx.DefaultPosition,
                                               wx.Size(-1, -1), 0)

        bSizer83.Add(self.button_connect_server, 0, wx.ALL, 5)

        self.client_left.Add(bSizer83, 0, wx.ALIGN_CENTER_HORIZONTAL, 5)

        bSizer52 = wx.BoxSizer(wx.HORIZONTAL)

        self.button_start_client = wx.Button(self.m_panel71, wx.ID_ANY, u"定点打流", wx.DefaultPosition,
                                             wx.Size(85, -1), 0)
        self.button_start_client.Enable(False)

        bSizer52.Add(self.button_start_client, 0, wx.ALL, 5)

        self.button_start_roaming = wx.Button(self.m_panel71, wx.ID_ANY, u"漫游打流", wx.DefaultPosition,
                                              wx.Size(85, -1), 0)
        self.button_start_roaming.Enable(False)

        bSizer52.Add(self.button_start_roaming, 0, wx.TOP | wx.BOTTOM | wx.RIGHT, 5)

        self.client_left.Add(bSizer52, 0, wx.ALIGN_CENTER_HORIZONTAL, 5)

        bSizer52 = wx.BoxSizer(wx.HORIZONTAL)


        self.button_stop_client = wx.Button(self.m_panel71, wx.ID_ANY, u"终止运行", wx.DefaultPosition, wx.Size(85, -1),
                                            0)
        bSizer52.Add(self.button_stop_client, 0, wx.TOP | wx.BOTTOM | wx.RIGHT, 5)
        # self.button_stop_client = wx.Button(self.m_panel71, wx.ID_ANY, u"终止运行", wx.DefaultPosition, wx.Size(85, -1),
        #                                     0)
        # bSizer52.Add(self.button_stop_client, 0, wx.TOP | wx.BOTTOM | wx.RIGHT, 5)

        self.client_left.Add(bSizer52, 1, wx.ALIGN_CENTER_HORIZONTAL, 5)






        bSizer54 = wx.BoxSizer(wx.HORIZONTAL)

        self.button_test_args = wx.Button(self.m_panel71, wx.ID_ANY, u"机器人回桩", wx.DefaultPosition, wx.Size(85, -1),
                                          0)
        self.button_test_args.Enable()

        bSizer54.Add(self.button_test_args, 0, wx.ALL, 5)

        self.client_left.Add(bSizer54, 1, wx.EXPAND, 5)

        bSizer472.Add(self.client_left, 1, wx.EXPAND, 5)

        bSizer39.Add(bSizer472, 0, wx.EXPAND, 5)

        bSizer40 = wx.BoxSizer(wx.VERTICAL)

        bSizer47 = wx.BoxSizer(wx.HORIZONTAL)

        bSizer40.Add(bSizer47, 0, wx.EXPAND, 5)

        bSizer90111 = wx.BoxSizer(wx.HORIZONTAL)

        # self.button_show_all_args = wx.Button( self.m_panel71, wx.ID_ANY, u"参数总览", wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
        # self.button_show_all_args.Enable( False )
        #
        # bSizer90111.Add( self.button_show_all_args, 0, wx.ALL, 5 )

        self.m_staticText15212 = wx.StaticText(self.m_panel71, wx.ID_ANY, u"测试网卡", wx.DefaultPosition,
                                               wx.Size(50, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText15212.Wrap(-1)

        bSizer90111.Add(self.m_staticText15212, 0, wx.ALIGN_CENTER_VERTICAL | wx.TOP | wx.BOTTOM, 5)

        choice_nic_name_clientChoices = []
        self.choice_nic_name_client = wx.ComboBox(self.m_panel71, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition,
                                                  wx.Size(-1, -1), choice_nic_name_clientChoices, wx.CB_READONLY)
        self.choice_nic_name_client.SetSelection(0)
        bSizer90111.Add(self.choice_nic_name_client, 1, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.button_refresh_nic_client = wx.Button(self.m_panel71, wx.ID_ANY, u"刷新网卡", wx.DefaultPosition,
                                                   wx.DefaultSize, 0)
        bSizer90111.Add(self.button_refresh_nic_client, 0, wx.ALL, 5)

        self.button_clear_log_client = wx.Button(self.m_panel71, wx.ID_ANY, u"Clear Log", wx.DefaultPosition,
                                                 wx.DefaultSize, 0)
        bSizer90111.Add(self.button_clear_log_client, 0, wx.ALL | wx.ALIGN_BOTTOM, 5)

        bSizer40.Add(bSizer90111, 0, wx.EXPAND, 5)

        bSizer35 = wx.BoxSizer(wx.VERTICAL)

        self.text_log_client = wx.TextCtrl(self.m_panel71, wx.ID_ANY, wx.EmptyString, wx.DefaultPosition,
                                           wx.Size(300, -1), wx.TE_MULTILINE | wx.TE_READONLY)
        bSizer35.Add(self.text_log_client, 1, wx.ALL | wx.EXPAND, 5)

        bSizer40.Add(bSizer35, 1, wx.EXPAND, 5)

        bSizer39.Add(bSizer40, 1, wx.EXPAND, 5)

        self.m_panel71.SetSizer(bSizer39)
        self.m_panel71.Layout()
        bSizer39.Fit(self.m_panel71)
        self.wifi.AddPage(self.m_panel71, u"client", False)
        self.m_panel4 = wx.ScrolledWindow(self.wifi, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize,
                                          wx.HSCROLL | wx.VSCROLL | wx.TAB_TRAVERSAL)
        self.m_panel4.SetScrollRate(5, 5)
        bSizer44 = wx.BoxSizer(wx.VERTICAL)

        bSizer455 = wx.BoxSizer(wx.VERTICAL)
        bSizer455.SetMinSize(wx.Size(700, -1))

        section_title_font = wx.Font(10, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_BOLD)
        note_font = wx.Font(9, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_NORMAL, wx.FONTWEIGHT_NORMAL)

        def create_section(title, note=''):
            box = wx.StaticBox(self.m_panel4, wx.ID_ANY, title)
            box.SetFont(section_title_font)
            sizer = wx.StaticBoxSizer(box, wx.VERTICAL)
            if note:
                note_text = wx.StaticText(self.m_panel4, wx.ID_ANY, note, wx.DefaultPosition, wx.DefaultSize, 0)
                note_text.Wrap(-1)
                note_text.SetFont(note_font)
                note_text.SetForegroundColour(wx.Colour(110, 110, 110))
                sizer.Add(note_text, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
            return sizer

        def create_form_grid(cols):
            grid = wx.FlexGridSizer(0, cols, 8, 10)
            for col in range(1, cols, 2):
                grid.AddGrowableCol(col, 1)
            return grid

        def add_field(grid, label_text, ctrl, label_width=110):
            label = wx.StaticText(self.m_panel4, wx.ID_ANY, label_text, wx.DefaultPosition, wx.Size(label_width, -1), 0)
            label.Wrap(-1)
            grid.Add(label, 0, wx.ALIGN_CENTER_VERTICAL, 0)
            grid.Add(ctrl, 1, wx.EXPAND, 0)

        self.text_onu_ip = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % onu_ip, wx.DefaultPosition, wx.Size(160, -1), 0)
        self.text_compare_onu_ip = wx.TextCtrl(
            self.m_panel4, wx.ID_ANY, u"%s" % compare_onu_ip, wx.DefaultPosition, wx.Size(160, -1), 0
        )
        self.text_stream_time = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % stream_time, wx.DefaultPosition,
                                            wx.Size(90, -1), 0)
        self.text_iperf_port = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % iperf_port, wx.DefaultPosition,
                                           wx.Size(90, -1), 0)
        self.text_server_PC = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % server_pc, wx.DefaultPosition,
                                          wx.Size(220, -1), 0)
        self.text_remote_port = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % server_port, wx.DefaultPosition,
                                            wx.Size(90, -1), 0)

        self.text_compare_ssid24 = wx.TextCtrl(
            self.m_panel4, wx.ID_ANY, u"%s" % compare_ssid24, wx.DefaultPosition, wx.Size(180, -1), 0
        )
        self.text_compare_psw24 = wx.TextCtrl(
            self.m_panel4, wx.ID_ANY, u"%s" % compare_psw24, wx.DefaultPosition, wx.Size(180, -1), 0
        )
        self.text_compare_ssid5 = wx.TextCtrl(
            self.m_panel4, wx.ID_ANY, u"%s" % compare_ssid5, wx.DefaultPosition, wx.Size(180, -1), 0
        )
        self.text_compare_psw5 = wx.TextCtrl(
            self.m_panel4, wx.ID_ANY, u"%s" % compare_psw5, wx.DefaultPosition, wx.Size(180, -1), 0
        )
        self.text_compare_ssid6 = wx.TextCtrl(
            self.m_panel4, wx.ID_ANY, u"%s" % compare_ssid6, wx.DefaultPosition, wx.Size(180, -1), 0
        )
        self.text_compare_psw6 = wx.TextCtrl(
            self.m_panel4, wx.ID_ANY, u"%s" % compare_psw6, wx.DefaultPosition, wx.Size(180, -1), 0
        )
        self.checkBox_compare_test_enable = wx.CheckBox(
            self.m_panel4, wx.ID_ANY, u"启用对比设备B测试", wx.DefaultPosition, wx.DefaultSize, 0
        )
        self.checkBox_compare_test_enable.SetValue(True if compare_test_enable == '1' else False)

        connection_section = create_section(u"基础连接", u"服务端和客户端共用的连接参数集中放在这里。")
        connection_grid = create_form_grid(6)
        add_field(connection_grid, u"设备A ONU IP", self.text_onu_ip)
        add_field(connection_grid, u"设备B ONU IP", self.text_compare_onu_ip)
        add_field(connection_grid, u"server PC*", self.text_server_PC)
        add_field(connection_grid, u"远程端口*", self.text_remote_port)
        connection_section.Add(connection_grid, 0, wx.EXPAND | wx.ALL, 10)
        bSizer455.Add(connection_section, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)

        compare_section = create_section(u"对比设备 B", u"同一点位同一次数下，设备 A 测完后立即切到设备 B 测 tx/rx。")
        compare_section.Add(self.checkBox_compare_test_enable, 0, wx.LEFT | wx.RIGHT | wx.TOP, 10)
        compare_grid = create_form_grid(4)
        add_field(compare_grid, u"2.4G SSID", self.text_compare_ssid24)
        add_field(compare_grid, u"2.4G 密码", self.text_compare_psw24)
        add_field(compare_grid, u"5G SSID", self.text_compare_ssid5)
        add_field(compare_grid, u"5G 密码", self.text_compare_psw5)
        add_field(compare_grid, u"6G SSID", self.text_compare_ssid6)
        add_field(compare_grid, u"6G 密码", self.text_compare_psw6)
        compare_section.Add(compare_grid, 0, wx.EXPAND | wx.ALL, 10)
        bSizer455.Add(compare_section, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)

        self.text_iperf_args = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % iperf_args, wx.DefaultPosition,
                                           wx.Size(420, -1), 0)
        self.text_roaming_speed = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % roaming_speed, wx.DefaultPosition,
                                              wx.Size(120, -1), 0)
        self.text_iperf_test_num = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % iperf_test_num, wx.DefaultPosition,
                                               wx.Size(90, -1), 0)
        self.checkBox_save_iperf_json = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"保存 iperf JSON", wx.DefaultPosition,
                                                    wx.DefaultSize, 0)
        tmp = [True if save_iperf_json == '1' else False]
        self.checkBox_save_iperf_json.SetValue(tmp[0])
        self.checkBox_iperf_rx = wx.CheckBox(
            self.m_panel4, wx.ID_ANY, u"RX 接收(上传)", wx.DefaultPosition, wx.DefaultSize, 0)
        self.checkBox_iperf_rx.SetValue(True if str(iperf_rx) == '1' else False)
        self.checkBox_iperf_tx = wx.CheckBox(
            self.m_panel4, wx.ID_ANY, u"TX 发送(下载)", wx.DefaultPosition, wx.DefaultSize, 0)
        self.checkBox_iperf_tx.SetValue(True if str(iperf_tx) == '1' else False)
        self.text_ping_time = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"30", wx.DefaultPosition, wx.Size(90, -1), 0)
        self.text_ping_time.SetHint('仅单独 ping 时使用')
        self.text_segment_ping_params = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % segment_ping_params,
                                                    wx.DefaultPosition, wx.Size(320, -1), 0)
        self.text_full_ping_params = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % full_ping_params, wx.DefaultPosition,
                                                 wx.Size(320, -1), 0)

        strategy_section = create_section(u"打流策略")
        strategy_grid = create_form_grid(4)
        add_field(strategy_grid, u"打流时间(s)", self.text_stream_time)
        add_field(strategy_grid, u"iperf 端口", self.text_iperf_port)
        add_field(strategy_grid, u"iperf 额外参数", self.text_iperf_args)
        add_field(strategy_grid, u"漫游打流速率", self.text_roaming_speed)
        add_field(strategy_grid, u"测试点打流次数", self.text_iperf_test_num)
        strategy_section.Add(strategy_grid, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)
        direction_row = wx.BoxSizer(wx.HORIZONTAL)
        direction_row.Add(wx.StaticText(self.m_panel4, wx.ID_ANY, u"打流方向"), 0,
                          wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        direction_row.Add(self.checkBox_iperf_rx, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 12)
        direction_row.Add(self.checkBox_iperf_tx, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 12)
        direction_row.Add(self.checkBox_save_iperf_json, 0, wx.ALIGN_CENTER_VERTICAL, 0)
        strategy_section.Add(direction_row, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        self.m_staticText_ping_time = wx.StaticText(self.m_panel4, wx.ID_ANY, u"单独 ping 时间(s)",
                                                    wx.DefaultPosition, wx.Size(110, -1), 0)
        self.m_staticText_ping_time.Wrap(-1)
        self.m_staticText_ping_note = wx.StaticText(self.m_panel4, wx.ID_ANY,
                                                    u"与 iperf 同时测试时，ping 时间跟随 iperf。",
                                                    wx.DefaultPosition, wx.DefaultSize, 0)
        self.m_staticText_ping_note.Wrap(-1)
        self.m_staticText_ping_note.SetFont(note_font)
        self.m_staticText_ping_note.SetForegroundColour(wx.Colour(110, 110, 110))
        ping_time_row = wx.BoxSizer(wx.HORIZONTAL)
        ping_time_row.Add(self.m_staticText_ping_time, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        ping_time_row.Add(self.text_ping_time, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
        ping_time_row.Add(self.m_staticText_ping_note, 0, wx.ALIGN_CENTER_VERTICAL, 0)
        strategy_section.Add(ping_time_row, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        ping_param_grid = create_form_grid(4)
        add_field(ping_param_grid, u"分段 ping 参数", self.text_segment_ping_params)
        add_field(ping_param_grid, u"全程 ping 参数", self.text_full_ping_params)
        strategy_section.Add(ping_param_grid, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        bSizer455.Add(strategy_section, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)

        self.checkBox_telnet_enable = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"启用 Telnet 二阶段测试", wx.DefaultPosition,
                                                  wx.DefaultSize, 0)
        tmp = [True if telnet_enable == '1' else False]
        self.checkBox_telnet_enable.SetValue(tmp[0])
        self.button_test_telnet = wx.Button(self.m_panel4, wx.ID_ANY, u"测试 Telnet", wx.DefaultPosition,
                                            wx.DefaultSize, 0)
        self.text_telnet_host = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_host, wx.DefaultPosition,
                                            wx.Size(180, -1), 0)
        self.text_telnet_port = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_port, wx.DefaultPosition,
                                            wx.Size(90, -1), 0)
        self.text_telnet_prompt = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_prompt, wx.DefaultPosition,
                                              wx.Size(120, -1), 0)
        self.text_telnet_username = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_username, wx.DefaultPosition,
                                                wx.Size(180, -1), 0)
        self.text_telnet_password = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_password, wx.DefaultPosition,
                                                wx.Size(180, -1), wx.TE_PASSWORD)
        self.text_telnet_apply_cmds = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_apply_cmds,
                                                  wx.DefaultPosition, wx.Size(520, 72), wx.TE_MULTILINE)
        self.text_telnet_apply_cmds.SetHint('一行一条命令')
        self.text_telnet_restore_cmds = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_restore_cmds,
                                                    wx.DefaultPosition, wx.Size(520, 72), wx.TE_MULTILINE)
        self.text_telnet_restore_cmds.SetHint('一行一条命令')
        self.text_telnet_auto_initial_cmds = wx.TextCtrl(
            self.m_panel4, wx.ID_ANY, u"%s" % telnet_auto_initial_cmds,
            wx.DefaultPosition, wx.Size(520, 72), wx.TE_MULTILINE
        )
        self.text_telnet_auto_initial_cmds.SetHint('一行一条命令')
        self.text_telnet_auto_restore_cmds = wx.TextCtrl(
            self.m_panel4, wx.ID_ANY, u"%s" % telnet_auto_restore_cmds,
            wx.DefaultPosition, wx.Size(520, 72), wx.TE_MULTILINE
        )
        self.text_telnet_auto_restore_cmds.SetHint('一行一条命令')
        self.checkBox_antenna1 = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"天线1", wx.DefaultPosition, wx.DefaultSize, 0)
        self.checkBox_antenna1.SetValue(True if antenna1_enable == '1' else False)
        self.text_antenna1_cmds = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % antenna1_cmds,
                                              wx.DefaultPosition, wx.Size(520, 60), wx.TE_MULTILINE)
        self.text_antenna1_cmds.SetHint('一行一条命令')
        self.checkBox_antenna2 = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"天线2", wx.DefaultPosition, wx.DefaultSize, 0)
        self.checkBox_antenna2.SetValue(True if antenna2_enable == '1' else False)
        self.text_antenna2_cmds = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % antenna2_cmds,
                                              wx.DefaultPosition, wx.Size(520, 60), wx.TE_MULTILINE)
        self.text_antenna2_cmds.SetHint('一行一条命令')
        self.checkBox_antenna3 = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"天线3", wx.DefaultPosition, wx.DefaultSize, 0)
        self.checkBox_antenna3.SetValue(True if antenna3_enable == '1' else False)
        self.text_antenna3_cmds = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % antenna3_cmds,
                                              wx.DefaultPosition, wx.Size(520, 60), wx.TE_MULTILINE)
        self.text_antenna3_cmds.SetHint('一行一条命令')
        self.checkBox_antenna4 = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"天线4", wx.DefaultPosition, wx.DefaultSize, 0)
        self.checkBox_antenna4.SetValue(True if antenna4_enable == '1' else False)
        self.text_antenna4_cmds = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % antenna4_cmds,
                                              wx.DefaultPosition, wx.Size(520, 60), wx.TE_MULTILINE)
        self.text_antenna4_cmds.SetHint('一行一条命令')

        telnet_section = create_section(u"Telnet 二阶段", u"连接信息、测试入口和配置命令集中管理。")
        telnet_toolbar = wx.BoxSizer(wx.HORIZONTAL)
        telnet_toolbar.Add(self.checkBox_telnet_enable, 0, wx.RIGHT | wx.ALIGN_CENTER_VERTICAL, 12)
        telnet_toolbar.Add(self.button_test_telnet, 0, wx.ALIGN_CENTER_VERTICAL, 0)
        telnet_section.Add(telnet_toolbar, 0, wx.ALL, 10)

        telnet_conn_grid = create_form_grid(6)
        add_field(telnet_conn_grid, u"Telnet IP", self.text_telnet_host)
        add_field(telnet_conn_grid, u"端口", self.text_telnet_port)
        add_field(telnet_conn_grid, u"提示符", self.text_telnet_prompt)
        telnet_section.Add(telnet_conn_grid, 0, wx.EXPAND | wx.LEFT | wx.RIGHT, 10)

        telnet_auth_grid = create_form_grid(4)
        add_field(telnet_auth_grid, u"用户名", self.text_telnet_username)
        add_field(telnet_auth_grid, u"密码", self.text_telnet_password)
        telnet_section.Add(telnet_auth_grid, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)

        self.m_staticText_telnet_apply = wx.StaticText(self.m_panel4, wx.ID_ANY, u"配置命令", wx.DefaultPosition,
                                                       wx.Size(110, -1), 0)
        self.m_staticText_telnet_apply.Wrap(-1)
        telnet_apply_row = wx.BoxSizer(wx.HORIZONTAL)
        telnet_apply_row.Add(self.m_staticText_telnet_apply, 0, wx.TOP | wx.RIGHT, 4)
        telnet_apply_row.Add(self.text_telnet_apply_cmds, 1, wx.EXPAND, 0)
        telnet_section.Add(telnet_apply_row, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)

        self.m_staticText_telnet_restore = wx.StaticText(self.m_panel4, wx.ID_ANY, u"还原命令", wx.DefaultPosition,
                                                         wx.Size(110, -1), 0)
        self.m_staticText_telnet_restore.Wrap(-1)
        telnet_restore_row = wx.BoxSizer(wx.HORIZONTAL)
        telnet_restore_row.Add(self.m_staticText_telnet_restore, 0, wx.TOP | wx.RIGHT, 4)
        telnet_restore_row.Add(self.text_telnet_restore_cmds, 1, wx.EXPAND, 0)
        telnet_section.Add(telnet_restore_row, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)

        self.m_staticText_telnet_auto_initial = wx.StaticText(
            self.m_panel4, wx.ID_ANY, u"Auto-初始命令", wx.DefaultPosition, wx.Size(110, -1), 0
        )
        self.m_staticText_telnet_auto_initial.Wrap(-1)
        telnet_auto_initial_row = wx.BoxSizer(wx.HORIZONTAL)
        telnet_auto_initial_row.Add(self.m_staticText_telnet_auto_initial, 0, wx.TOP | wx.RIGHT, 4)
        telnet_auto_initial_row.Add(self.text_telnet_auto_initial_cmds, 1, wx.EXPAND, 0)
        telnet_section.Add(telnet_auto_initial_row, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)

        self.m_staticText_telnet_auto_restore = wx.StaticText(
            self.m_panel4, wx.ID_ANY, u"Auto-回切命令", wx.DefaultPosition, wx.Size(110, -1), 0
        )
        self.m_staticText_telnet_auto_restore.Wrap(-1)
        telnet_auto_restore_row = wx.BoxSizer(wx.HORIZONTAL)
        telnet_auto_restore_row.Add(self.m_staticText_telnet_auto_restore, 0, wx.TOP | wx.RIGHT, 4)
        telnet_auto_restore_row.Add(self.text_telnet_auto_restore_cmds, 1, wx.EXPAND, 0)
        telnet_section.Add(telnet_auto_restore_row, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)

        for checkbox, text_ctrl in [
            (self.checkBox_antenna1, self.text_antenna1_cmds),
            (self.checkBox_antenna2, self.text_antenna2_cmds),
            (self.checkBox_antenna3, self.text_antenna3_cmds),
            (self.checkBox_antenna4, self.text_antenna4_cmds),
        ]:
            row = wx.BoxSizer(wx.HORIZONTAL)
            row.Add(checkbox, 0, wx.TOP | wx.RIGHT, 10)
            row.Add(text_ctrl, 1, wx.EXPAND, 0)
            telnet_section.Add(row, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)

        telnet_section.AddSpacer(10)

        self.checkBox_gohome = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"测试结束后机器人回桩", wx.DefaultPosition,
                                           wx.DefaultSize, 0)
        tmp = [True if end_gohome == '1' else False]
        self.checkBox_gohome.SetValue(tmp[0])
        self.checkBox_angle_fixed = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"机器人角度控制", wx.DefaultPosition,
                                                wx.DefaultSize, 0)
        tmp = [True if angle_fixed == '1' else False]
        self.checkBox_angle_fixed.SetValue(tmp[0])
        self.checkBox_infinite_loop = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"测试点无限循环", wx.DefaultPosition,
                                                  wx.DefaultSize, 0)
        tmp = [True if infinite_loop == '1' else False]
        self.checkBox_infinite_loop.SetValue(tmp[0])
        self.checkBox_skip_robot = wx.CheckBox(
            self.m_panel4, wx.ID_ANY, u"无机器人(按点位模拟)", wx.DefaultPosition, wx.DefaultSize, 0)
        self.checkBox_skip_robot.SetValue(True if str(skip_robot) == '1' else False)
        self.text_skip_robot_point = wx.TextCtrl(
            self.m_panel4, wx.ID_ANY, u"%s" % skip_robot_point, wx.DefaultPosition, wx.Size(120, -1), 0)
        self.text_skip_robot_point.SetToolTip(u"仅当穿墙/长距离/拐角点位都为空时，才用该名称作为单点回退")
        self.text_returnBatteryPercentage = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % returnBatteryPercentage,
                                                        wx.DefaultPosition, wx.Size(90, -1), 0)
        self.text_leaveBatteryPercentage = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % leaveBatteryPercentage,
                                                       wx.DefaultPosition, wx.Size(90, -1), 0)

        robot_section = create_section(u"机器人与测试控制")
        robot_switches = wx.BoxSizer(wx.HORIZONTAL)
        robot_switches.Add(self.checkBox_gohome, 0, wx.RIGHT, 14)
        robot_switches.Add(self.checkBox_angle_fixed, 0, wx.RIGHT, 14)
        robot_switches.Add(self.checkBox_infinite_loop, 0, wx.RIGHT, 14)
        robot_switches.Add(self.checkBox_skip_robot, 0, 0, 0)
        robot_section.Add(robot_switches, 0, wx.ALL, 10)
        skip_row = wx.BoxSizer(wx.HORIZONTAL)
        skip_row.Add(
            wx.StaticText(self.m_panel4, wx.ID_ANY, u"空列表回退点", wx.DefaultPosition, wx.DefaultSize, 0),
            0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 8,
        )
        skip_row.Add(self.text_skip_robot_point, 0, wx.ALIGN_CENTER_VERTICAL, 0)
        robot_section.Add(skip_row, 0, wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)

        battery_grid = create_form_grid(4)
        add_field(battery_grid, u"回桩电量", self.text_returnBatteryPercentage)
        add_field(battery_grid, u"离桩电量", self.text_leaveBatteryPercentage)
        robot_section.Add(battery_grid, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)
        bSizer455.Add(robot_section, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)

        self.text_room_test_pois = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % room_test_pois, wx.DefaultPosition,
                                               wx.Size(620, -1), 0)
        self.text_distance_test_pois = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % distance_test_pois,
                                                   wx.DefaultPosition, wx.Size(620, -1), 0)
        self.text_circle_test_pois = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % circle_test_pois, wx.DefaultPosition,
                                                 wx.Size(620, -1), 0)
        self.text_roaming_test_pois = wx.TextCtrl(self.m_panel4, wx.ID_ANY, f'{roaming_test_pois}', wx.DefaultPosition,
                                                  wx.Size(620, -1), 0)
        self.text_roaming_test_pois.SetHint('例如：["起点","点1","点2","点3","终点"]')
        self.text_report_subdir = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % report_subdir, wx.DefaultPosition,
                                              wx.Size(260, -1), 0)

        archive_section = create_section(u"测试点与归档", u"测试点列表建议按当前脚本要求的格式填写。")
        for label_text, ctrl in [
            (u"穿墙测试点", self.text_room_test_pois),
            (u"长距离测试点", self.text_distance_test_pois),
            (u"拐角测试点", self.text_circle_test_pois),
            (u"漫游测试点", self.text_roaming_test_pois),
            (u"报告子目录", self.text_report_subdir),
        ]:
            row = wx.BoxSizer(wx.HORIZONTAL)
            label = wx.StaticText(self.m_panel4, wx.ID_ANY, label_text, wx.DefaultPosition, wx.Size(110, -1), 0)
            label.Wrap(-1)
            row.Add(label, 0, wx.ALIGN_CENTER_VERTICAL | wx.RIGHT, 10)
            row.Add(ctrl, 1, wx.EXPAND, 0)
            archive_section.Add(row, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.TOP, 10)
        bSizer455.Add(archive_section, 0, wx.EXPAND | wx.ALL, 10)
        bSizer455.Add(telnet_section, 0, wx.EXPAND | wx.LEFT | wx.RIGHT | wx.BOTTOM, 10)




        bSizer44.Add(bSizer455, 1, wx.EXPAND | wx.ALL, 5)

        self.m_panel4.SetSizer(bSizer44)
        self.m_panel4.Layout()
        bSizer44.Fit(self.m_panel4)
        self.m_panel4.FitInside()
        self.wifi.AddPage(self.m_panel4, u"param", True)
        # self.m_panel3 = wx.Panel( self.wifi, wx.ID_ANY, wx.DefaultPosition, wx.DefaultSize, wx.TAB_TRAVERSAL )
        # bSizer58 = wx.BoxSizer( wx.VERTICAL )
        #
        # self.m_textCtrl26 = wx.TextCtrl( self.m_panel3, wx.ID_ANY, u"%s"%message, wx.DefaultPosition, wx.DefaultSize, wx.TE_CENTER|wx.TE_MULTILINE|wx.TE_PROCESS_ENTER|wx.TE_PROCESS_TAB )
        # bSizer58.Add( self.m_textCtrl26, 1, wx.ALL|wx.EXPAND, 5 )
        #
        #
        # self.m_panel3.SetSizer( bSizer58 )
        # self.m_panel3.Layout()
        # bSizer58.Fit( self.m_panel3 )
        # self.wifi.AddPage( self.m_panel3, u"help", False )

        bSizer19.Add(self.wifi, 1, wx.ALL | wx.EXPAND, 5)

        bSizer59 = wx.BoxSizer(wx.VERTICAL)

        bSizer19.Add(bSizer59, 1, wx.EXPAND, 5)

        self.SetSizer(bSizer19)
        self.Layout()

        self.Centre(wx.BOTH)

        # Connect Events
        self.Bind(wx.EVT_CLOSE, self.close_support_tool)
        self.button_start_server.Bind(wx.EVT_BUTTON, self.start_server)
        self.button_stop_server.Bind(wx.EVT_BUTTON, self.stop_server)
        self.choice_nic_name_server.Bind(wx.EVT_COMBOBOX, self.nic_name_server_choice)
        self.button_refresh_nic_server.Bind(wx.EVT_BUTTON, self.refresh_nic_server)
        self.button_clear_log_server.Bind(wx.EVT_BUTTON, self.clear_log_server)
        self.checkBox_24g.Bind(wx.EVT_CHECKBOX, self.oncheckBox24)
        self.checkBox_5g.Bind(wx.EVT_CHECKBOX, self.oncheckBox5)
        self.checkBox_6g.Bind(wx.EVT_CHECKBOX, self.oncheckBox6)
        self.checkBox_compare_test_enable.Bind(wx.EVT_CHECKBOX, self.oncheckBoxCompareTest)
        # self.radio_one.Bind( wx.EVT_RADIOBUTTON, self.set_args_write )
        # self.radio_all.Bind( wx.EVT_RADIOBUTTON, self.set_args_onlyread )
        self.button_conn_wifi.Bind(wx.EVT_BUTTON, self.conn_wifi)
        self.button_connect_server.Bind(wx.EVT_BUTTON, self.connect_server)
        self.button_start_client.Bind(wx.EVT_BUTTON, self.start_client)
        self.button_start_roaming.Bind(wx.EVT_BUTTON, self.start_roaming)
        self.button_stop_client.Bind(wx.EVT_BUTTON, self.stop_client)
        self.button_test_args.Bind(wx.EVT_BUTTON, self.test_args)
        # self.button_show_all_args.Bind( wx.EVT_BUTTON, self.show_all_args )
        self.choice_nic_name_client.Bind(wx.EVT_COMBOBOX, self.nic_name_client_choice)
        self.button_refresh_nic_client.Bind(wx.EVT_BUTTON, self.refresh_nic_client)
        self.button_clear_log_client.Bind(wx.EVT_BUTTON, self.clear_log_client)

    def __del__(self):
        pass

    # Virtual event handlers, overide them in your derived class
    def close_support_tool(self, event):
        event.Skip()

    def start_server(self, event):
        event.Skip()

    def stop_server(self, event):
        event.Skip()

    def nic_name_server_choice(self, event):
        event.Skip()

    def refresh_nic_server(self, event):
        event.Skip()

    def clear_log_server(self, event):
        event.Skip()

    def oncheckBox24(self, event):
        event.Skip()

    def oncheckBox5(self, event):
        event.Skip()

    def oncheckBoxCompareTest(self, event):
        event.Skip()

    def set_args_write(self, event):
        event.Skip()

    def set_args_onlyread(self, event):
        event.Skip()

    def conn_wifi(self, event):
        event.Skip()

    def connect_server(self, event):
        event.Skip()

    def start_client(self, event):
        event.Skip()

    def start_roaming(self, event):
        event.Skip()

    def stop_client(self, event):
        event.Skip()

    def test_args(self, event):
        event.Skip()

    def show_all_args(self, event):
        event.Skip()

    def nic_name_client_choice(self, event):
        event.Skip()

    def refresh_nic_client(self, event):
        event.Skip()

    def clear_log_client(self, event):
        event.Skip()
