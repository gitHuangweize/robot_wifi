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
with open(init_txt, encoding='utf-8') as f:
    a = f.read()
    exec(a)

# Backward-compatible defaults for older init.txt files that may miss newer keys.
_init_defaults = {
    'iperf_args': '',
    'save_iperf_json': '0',
    'telnet_enable': '0',
    'telnet_host': '',
    'telnet_port': '23',
    'telnet_username': '',
    'telnet_password': '',
    'telnet_prompt': '#',
    'telnet_apply_cmds': '',
    'telnet_restore_cmds': '',
    'roaming_speed': '10M',
}
for _key, _value in _init_defaults.items():
    globals().setdefault(_key, _value)


class MyFrame(wx.Frame):

    def __init__(self, parent):
        wx.Frame.__init__(self, parent, id=wx.ID_ANY, title=u"robot wifi 260520 hhh", pos=wx.DefaultPosition,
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

        bSizer455.SetMinSize(wx.Size(250, -1))
        self.staticText_psw2412 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"---客户端参数---", wx.DefaultPosition,
                                                wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.staticText_psw2412.Wrap(-1)

        bSizer455.Add(self.staticText_psw2412, 0, wx.ALL | 0, 5)

        bSizer45216 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText15217 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"onu ip", wx.DefaultPosition, wx.Size(99, -1),
                                               wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText15217.Wrap(-1)

        bSizer45216.Add(self.m_staticText15217, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_onu_ip = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % onu_ip, wx.DefaultPosition, wx.Size(-1, -1), 0)
        bSizer45216.Add(self.text_onu_ip, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer45216, 0, 0, 5)

        # bSizer45288 = wx.BoxSizer( wx.HORIZONTAL )

        # self.m_staticText15288 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"iperf s ip", wx.DefaultPosition, wx.Size( 80,-1 ), wx.ALIGN_CENTER_HORIZONTAL )
        # self.m_staticText15288.Wrap( -1 )
        #
        # bSizer45288.Add( self.m_staticText15288, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
        #
        # self.text_iperf_s_ip0 = wx.TextCtrl( self.m_panel4, wx.ID_ANY, u"%s"%iperf_s_ip, wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
        # bSizer45288.Add( self.text_iperf_s_ip0, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
        #
        #
        # bSizer455.Add( bSizer45288, 0, wx.ALIGN_CENTER_HORIZONTAL|wx.ALIGN_CENTER_VERTICAL, 5 )

        # bSizer452122 = wx.BoxSizer( wx.HORIZONTAL )
        #
        # self.staticText_psw241 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"onu账号", wx.DefaultPosition, wx.Size( 80,-1 ), wx.ALIGN_CENTER_HORIZONTAL )
        # self.staticText_psw241.Wrap( -1 )
        #
        # bSizer452122.Add( self.staticText_psw241, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )

        # self.text_onu_user = wx.TextCtrl( self.m_panel4, wx.ID_ANY, u"%s"%onu_user, wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
        # bSizer452122.Add( self.text_onu_user, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
        #
        #
        # bSizer455.Add( bSizer452122, 0, wx.ALIGN_CENTER_HORIZONTAL, 5 )
        #
        # bSizer4521221 = wx.BoxSizer( wx.HORIZONTAL )
        #
        # self.staticText_psw2411 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"onu密码", wx.DefaultPosition, wx.Size( 80,-1 ), wx.ALIGN_CENTER_HORIZONTAL )
        # self.staticText_psw2411.Wrap( -1 )
        #
        # bSizer4521221.Add( self.staticText_psw2411, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
        #
        # self.text_onu_psw = wx.TextCtrl( self.m_panel4, wx.ID_ANY, u"%s"%onu_psw, wx.DefaultPosition, wx.Size( -1,-1 ), 0 )
        # bSizer4521221.Add( self.text_onu_psw, 0, wx.ALIGN_CENTER_VERTICAL|wx.ALL, 5 )
        #
        #
        # bSizer455.Add( bSizer4521221, 0, wx.ALIGN_CENTER_HORIZONTAL, 5 )

        bSizer4521611 = wx.BoxSizer(wx.HORIZONTAL)

        bSizer4521611.SetMinSize(wx.Size(200, -1))
        self.m_staticText1521711 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"打流时间(s)", wx.DefaultPosition,
                                                 wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText1521711.Wrap(-1)

        bSizer4521611.Add(self.m_staticText1521711, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_stream_time = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % stream_time, wx.DefaultPosition,
                                            wx.Size(-1, -1), 0)
        bSizer4521611.Add(self.text_stream_time, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer4521611, 0, 0, 5)

        bSizer452142 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText152152 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"iperf 端口", wx.DefaultPosition,
                                                wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText152152.Wrap(-1)

        bSizer452142.Add(self.m_staticText152152, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_iperf_port = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % iperf_port, wx.DefaultPosition,
                                           wx.Size(-1, -1), 0)
        bSizer452142.Add(self.text_iperf_port, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer452142, 0, 0, 5)


        #--------------
        bSizer4521422 = wx.BoxSizer(wx.HORIZONTAL)

        # 机器人回桩电量部分
        self.m_staticText1521522 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"iperf 额外参数", wx.DefaultPosition,
                                                 wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText1521522.Wrap(-1)

        bSizer4521422.Add(self.m_staticText1521522, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_iperf_args = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % iperf_args,
                                                        wx.DefaultPosition,
                                                        wx.Size(-1, -1), 0)
        bSizer4521422.Add(self.text_iperf_args, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.checkBox_save_iperf_json = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"保存iperf JSON", wx.DefaultPosition,
                                                    wx.DefaultSize, 0)
        tmp = [True if save_iperf_json == '1' else False]
        self.checkBox_save_iperf_json.SetValue(tmp[0])
        bSizer4521422.Add(self.checkBox_save_iperf_json, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        # 添加一些间距
        bSizer4521422.Add((20, 0), 0, wx.EXPAND, 5)  # 添加20像素的水平间距

        # 机器人离桩电量部分
        self.m_staticText1521523 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"漫游打流速率", wx.DefaultPosition,
                                                 wx.Size(130, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText1521523.Wrap(-1)

        bSizer4521422.Add(self.m_staticText1521523, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        # 这里假设你有一个变量叫做 leaveBatteryPercentage，如果没有请定义或使用默认值
        self.text_roaming_speed = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % roaming_speed,
                                                       wx.DefaultPosition,
                                                       wx.Size(-1, -1), 0)
        bSizer4521422.Add(self.text_roaming_speed, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer4521422, 0, 0, 5)

        bSizer_telnet_enable = wx.BoxSizer(wx.HORIZONTAL)

        self.checkBox_telnet_enable = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"启用Telnet二阶段测试", wx.DefaultPosition,
                                                  wx.DefaultSize, 0)
        tmp = [True if telnet_enable == '1' else False]
        self.checkBox_telnet_enable.SetValue(tmp[0])
        bSizer_telnet_enable.Add(self.checkBox_telnet_enable, 0, wx.ALL, 5)

        self.button_test_telnet = wx.Button(self.m_panel4, wx.ID_ANY, u"测试Telnet", wx.DefaultPosition,
                                            wx.DefaultSize, 0)
        bSizer_telnet_enable.Add(self.button_test_telnet, 0, wx.ALL, 5)

        bSizer455.Add(bSizer_telnet_enable, 0, 0, 5)

        bSizer_telnet_conn = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText_telnet_host = wx.StaticText(self.m_panel4, wx.ID_ANY, u"Telnet IP", wx.DefaultPosition,
                                                      wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText_telnet_host.Wrap(-1)
        bSizer_telnet_conn.Add(self.m_staticText_telnet_host, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_telnet_host = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_host, wx.DefaultPosition,
                                            wx.Size(120, -1), 0)
        bSizer_telnet_conn.Add(self.text_telnet_host, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.m_staticText_telnet_port = wx.StaticText(self.m_panel4, wx.ID_ANY, u"Port", wx.DefaultPosition,
                                                      wx.Size(50, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText_telnet_port.Wrap(-1)
        bSizer_telnet_conn.Add(self.m_staticText_telnet_port, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_telnet_port = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_port, wx.DefaultPosition,
                                            wx.Size(70, -1), 0)
        bSizer_telnet_conn.Add(self.text_telnet_port, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.m_staticText_telnet_prompt = wx.StaticText(self.m_panel4, wx.ID_ANY, u"提示符", wx.DefaultPosition,
                                                        wx.Size(60, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText_telnet_prompt.Wrap(-1)
        bSizer_telnet_conn.Add(self.m_staticText_telnet_prompt, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_telnet_prompt = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_prompt, wx.DefaultPosition,
                                              wx.Size(60, -1), 0)
        bSizer_telnet_conn.Add(self.text_telnet_prompt, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer_telnet_conn, 0, 0, 5)

        bSizer_telnet_auth = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText_telnet_username = wx.StaticText(self.m_panel4, wx.ID_ANY, u"用户名", wx.DefaultPosition,
                                                          wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText_telnet_username.Wrap(-1)
        bSizer_telnet_auth.Add(self.m_staticText_telnet_username, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_telnet_username = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_username, wx.DefaultPosition,
                                                wx.Size(120, -1), 0)
        bSizer_telnet_auth.Add(self.text_telnet_username, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.m_staticText_telnet_password = wx.StaticText(self.m_panel4, wx.ID_ANY, u"密码", wx.DefaultPosition,
                                                          wx.Size(60, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText_telnet_password.Wrap(-1)
        bSizer_telnet_auth.Add(self.m_staticText_telnet_password, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_telnet_password = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_password, wx.DefaultPosition,
                                                wx.Size(180, -1), wx.TE_PASSWORD)
        bSizer_telnet_auth.Add(self.text_telnet_password, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer_telnet_auth, 0, 0, 5)

        bSizer_telnet_apply = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText_telnet_apply = wx.StaticText(self.m_panel4, wx.ID_ANY, u"配置命令", wx.DefaultPosition,
                                                       wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText_telnet_apply.Wrap(-1)
        bSizer_telnet_apply.Add(self.m_staticText_telnet_apply, 0, wx.ALIGN_TOP | wx.ALL, 5)

        self.text_telnet_apply_cmds = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_apply_cmds,
                                                  wx.DefaultPosition, wx.Size(420, 70), wx.TE_MULTILINE)
        self.text_telnet_apply_cmds.SetHint('一行一条命令')
        bSizer_telnet_apply.Add(self.text_telnet_apply_cmds, 0, wx.ALL, 5)

        bSizer455.Add(bSizer_telnet_apply, 0, 0, 5)

        bSizer_telnet_restore = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText_telnet_restore = wx.StaticText(self.m_panel4, wx.ID_ANY, u"还原命令", wx.DefaultPosition,
                                                         wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText_telnet_restore.Wrap(-1)
        bSizer_telnet_restore.Add(self.m_staticText_telnet_restore, 0, wx.ALIGN_TOP | wx.ALL, 5)

        self.text_telnet_restore_cmds = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % telnet_restore_cmds,
                                                    wx.DefaultPosition, wx.Size(420, 70), wx.TE_MULTILINE)
        self.text_telnet_restore_cmds.SetHint('一行一条命令')
        bSizer_telnet_restore.Add(self.text_telnet_restore_cmds, 0, wx.ALL, 5)

        bSizer455.Add(bSizer_telnet_restore, 0, 0, 5)


        # bSizer45214221 = wx.BoxSizer(wx.HORIZONTAL)
        #
        # self.m_staticText15215221 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"iperf 额外参数", wx.DefaultPosition,
        #                                           wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        # self.m_staticText15215221.Wrap(-1)
        #
        # bSizer45214221.Add(self.m_staticText15215221, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        #
        # self.text_iperf_args = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % iperf_args, wx.DefaultPosition,
        #                                    wx.Size(-1, -1), 0)
        # bSizer45214221.Add(self.text_iperf_args, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        #
        # bSizer455.Add(bSizer45214221, 0, 0, 5)

        # ============== 修改：机器人回桩电量 & 机器人离桩电量水平排列 ==============
        bSizer4521422 = wx.BoxSizer(wx.HORIZONTAL)

        # 机器人回桩电量部分
        self.m_staticText1521522 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"机器人回桩电量", wx.DefaultPosition,
                                                 wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText1521522.Wrap(-1)

        bSizer4521422.Add(self.m_staticText1521522, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_returnBatteryPercentage = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % returnBatteryPercentage,
                                                        wx.DefaultPosition,
                                                        wx.Size(-1, -1), 0)
        bSizer4521422.Add(self.text_returnBatteryPercentage, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        # 添加一些间距
        bSizer4521422.Add((20, 0), 0, wx.EXPAND, 5)  # 添加20像素的水平间距

        # 机器人离桩电量部分
        self.m_staticText1521523 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"机器人离桩电量", wx.DefaultPosition,
                                                 wx.Size(130, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText1521523.Wrap(-1)

        bSizer4521422.Add(self.m_staticText1521523, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        # 这里假设你有一个变量叫做 leaveBatteryPercentage，如果没有请定义或使用默认值
        self.text_leaveBatteryPercentage = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % leaveBatteryPercentage,
                                                       wx.DefaultPosition,
                                                       wx.Size(-1, -1), 0)
        bSizer4521422.Add(self.text_leaveBatteryPercentage, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer4521422, 0, 0, 5)
        # ================================================

        bSizer4521422 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText1521522 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"测试点打流次数", wx.DefaultPosition,
                                                 wx.Size(99, -1),
                                                 wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText1521522.Wrap(-1)

        bSizer4521422.Add(self.m_staticText1521522, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_iperf_test_num = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % iperf_test_num, wx.DefaultPosition,
                                               wx.Size(-1, -1), 0)
        bSizer4521422.Add(self.text_iperf_test_num, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer4521422, 0, 0, 5)
        # ============== 修改：ping测试时间参数（仅单独ping测试时使用） ==============
        bSizer_ping_time = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText_ping_time = wx.StaticText(self.m_panel4, wx.ID_ANY, u"单独ping测试时间(s)",
                                                    wx.DefaultPosition,
                                                    wx.Size(120, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText_ping_time.Wrap(-1)

        bSizer_ping_time.Add(self.m_staticText_ping_time, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        # 添加提示文本说明
        self.text_ping_time = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"30", wx.DefaultPosition,
                                          wx.Size(60, -1), 0)
        self.text_ping_time.SetHint('仅单独ping时使用')
        bSizer_ping_time.Add(self.text_ping_time, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        # 添加说明文本
        self.m_staticText_ping_note = wx.StaticText(self.m_panel4, wx.ID_ANY,
                                                    u"（与iperf同时测试时，ping时间跟随iperf）",
                                                    wx.DefaultPosition, wx.Size(200, -1))
        self.m_staticText_ping_note.Wrap(-1)
        self.m_staticText_ping_note.SetFont(
            wx.Font(9, wx.FONTFAMILY_DEFAULT, wx.FONTSTYLE_ITALIC, wx.FONTWEIGHT_NORMAL))
        bSizer_ping_time.Add(self.m_staticText_ping_note, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer_ping_time, 0, 0, 5)
        # ============== 新增：分段ping参数 & 全程ping参数水平排列 ==============
        bSizer_ping_params = wx.BoxSizer(wx.HORIZONTAL)

        # # 分段ping参数部分
        # self.m_staticText_seg_ping = wx.StaticText(self.m_panel4, wx.ID_ANY, u"只测ping时间", wx.DefaultPosition,
        #                                            wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        # self.m_staticText_seg_ping.Wrap(-1)
        #
        # bSizer_ping_params.Add(self.m_staticText_seg_ping, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        #
        # # 这里假设你有一个变量叫做 segment_ping_params，如果没有请定义或使用默认值
        # # 例如：segment_ping_params = "默认值"
        # self.text_segment_ping_time = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % segment_ping_time,
        #                                             wx.DefaultPosition,
        #                                             wx.Size(-1, -1), 0)
        # bSizer_ping_params.Add(self.text_segment_ping_time, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        #
        # # 添加一些间距
        # bSizer_ping_params.Add((20, 0), 0, wx.EXPAND, 5)  # 添加20像素的水平间距

        # 分段ping参数部分
        self.m_staticText_seg_ping = wx.StaticText(self.m_panel4, wx.ID_ANY, u"分段ping参数", wx.DefaultPosition,
                                                   wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText_seg_ping.Wrap(-1)

        bSizer_ping_params.Add(self.m_staticText_seg_ping, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        # 这里假设你有一个变量叫做 segment_ping_params，如果没有请定义或使用默认值
        # 例如：segment_ping_params = "默认值"
        self.text_segment_ping_params = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % segment_ping_params,
                                                    wx.DefaultPosition,
                                                    wx.Size(-1, -1), 0)
        bSizer_ping_params.Add(self.text_segment_ping_params, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        # 添加一些间距
        bSizer_ping_params.Add((20, 0), 0, wx.EXPAND, 5)  # 添加20像素的水平间距

        # 全程ping参数部分
        self.m_staticText_full_ping = wx.StaticText(self.m_panel4, wx.ID_ANY, u"全程ping参数", wx.DefaultPosition,
                                                    wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText_full_ping.Wrap(-1)

        bSizer_ping_params.Add(self.m_staticText_full_ping, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        # 这里假设你有一个变量叫做 full_ping_params，如果没有请定义或使用默认值
        # 例如：full_ping_params = "默认值"
        self.text_full_ping_params = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % full_ping_params, wx.DefaultPosition,
                                                 wx.Size(-1, -1), 0)
        bSizer_ping_params.Add(self.text_full_ping_params, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer_ping_params, 0, 0, 5)
        # ================================================

        bSizer4521422 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText1521522 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"穿墙测试点", wx.DefaultPosition,
                                                 wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText1521522.Wrap(-1)

        bSizer4521422.Add(self.m_staticText1521522, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_room_test_pois = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % room_test_pois, wx.DefaultPosition,
                                               wx.Size(600, -1), 0)
        bSizer4521422.Add(self.text_room_test_pois, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer4521422, 0, 0, 5)

        bSizer4521422 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText1521522 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"长距离测试点", wx.DefaultPosition,
                                                 wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText1521522.Wrap(-1)

        bSizer4521422.Add(self.m_staticText1521522, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_distance_test_pois = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % distance_test_pois,
                                                   wx.DefaultPosition, wx.Size(600, -1), 0)
        bSizer4521422.Add(self.text_distance_test_pois, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer4521422, 0, 0, 5)

        bSizer4521422 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText1521522 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"拐角测试点", wx.DefaultPosition,
                                                 wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText1521522.Wrap(-1)

        bSizer4521422.Add(self.m_staticText1521522, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_circle_test_pois = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % circle_test_pois, wx.DefaultPosition,
                                                 wx.Size(600, -1), 0)
        bSizer4521422.Add(self.text_circle_test_pois, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer4521422, 0, 0, 5)

        # ... 在现有代码后面添加漫游测试点输入框
        bSizer_roaming = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText_roaming = wx.StaticText(self.m_panel4, wx.ID_ANY, u"漫游测试点", wx.DefaultPosition,
                                                  wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText_roaming.Wrap(-1)

        bSizer_roaming.Add(self.m_staticText_roaming, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_roaming_test_pois = wx.TextCtrl(self.m_panel4, wx.ID_ANY, f'{roaming_test_pois}', wx.DefaultPosition,
                                                  wx.Size(600, -1), 0)
        self.text_roaming_test_pois.SetHint('例如：["起点","点1","点2","点3","终点"]')
        bSizer_roaming.Add(self.text_roaming_test_pois, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer_roaming, 0, 0, 5)

        # 添加报告子目录输入框
        bSizer_report_subdir = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText_report_subdir = wx.StaticText(self.m_panel4, wx.ID_ANY, u"报告子目录", wx.DefaultPosition,
                                                        wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText_report_subdir.Wrap(-1)

        bSizer_report_subdir.Add(self.m_staticText_report_subdir, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_report_subdir = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % report_subdir, wx.DefaultPosition,
                                               wx.Size(200, -1), 0)
        bSizer_report_subdir.Add(self.text_report_subdir, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer_report_subdir, 0, 0, 5)

        # 添加漫游打流次数设置
        # bSizer_roaming_num = wx.BoxSizer(wx.HORIZONTAL)
        #
        # self.m_staticText_roaming_num = wx.StaticText(self.m_panel4, wx.ID_ANY, u"漫游打流次数", wx.DefaultPosition,
        #                                               wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        # self.m_staticText_roaming_num.Wrap(-1)
        #
        # bSizer_roaming_num.Add(self.m_staticText_roaming_num, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        #
        # self.text_roaming_test_num = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"3", wx.DefaultPosition,
        #                                          wx.Size(60, -1), 0)
        # bSizer_roaming_num.Add(self.text_roaming_test_num, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)
        #
        # bSizer455.Add(bSizer_roaming_num, 0, 0, 5)



        bSizer522 = wx.BoxSizer(wx.VERTICAL)

        self.checkBox_gohome = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"测试结束后机器人回桩", wx.DefaultPosition,
                                           wx.DefaultSize, 0)
        bSizer522.Add(self.checkBox_gohome, 0, wx.ALL | wx.ALIGN_RIGHT, 5)
        tmp = [True if end_gohome == '1' else False]
        self.checkBox_gohome.SetValue(tmp[0])

        bSizer455.Add(bSizer522, 0, wx.ALIGN_RIGHT, 5)

        bSizer5223 = wx.BoxSizer(wx.VERTICAL)

        self.checkBox_angle_fixed = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"机器人角度控制", wx.DefaultPosition,
                                                wx.DefaultSize, 0)
        bSizer5223.Add(self.checkBox_angle_fixed, 0, wx.ALL | wx.ALIGN_RIGHT, 5)
        tmp = [True if angle_fixed == '1' else False]
        self.checkBox_angle_fixed.SetValue(tmp[0])

        bSizer455.Add(bSizer5223, 0, wx.ALIGN_RIGHT, 5)

        bSizer5223 = wx.BoxSizer(wx.VERTICAL)

        self.checkBox_infinite_loop = wx.CheckBox(self.m_panel4, wx.ID_ANY, u"测试点无限循环", wx.DefaultPosition,
                                                  wx.DefaultSize, 0)
        bSizer5223.Add(self.checkBox_infinite_loop, 0, wx.ALL | wx.ALIGN_RIGHT, 5)
        tmp = [True if infinite_loop == '1' else False]
        self.checkBox_infinite_loop.SetValue(tmp[0])

        bSizer455.Add(bSizer5223, 0, wx.ALIGN_RIGHT, 5)

        # bSizer523 = wx.BoxSizer( wx.VERTICAL )
        #
        # self.checkBox_iperf_normal = wx.CheckBox( self.m_panel4, wx.ID_ANY, u"客户端作为iperf客户端", wx.DefaultPosition, wx.DefaultSize, 0 )
        # bSizer523.Add( self.checkBox_iperf_normal, 0, wx.ALL|wx.ALIGN_RIGHT, 5 )
        # tmp = [True if iperf_normal == '1' else False]
        # self.checkBox_iperf_normal.SetValue(tmp[0])

        # bSizer455.Add( bSizer523, 0, wx.ALIGN_RIGHT, 5 )

        # self.staticText_psw241212 = wx.StaticText( self.m_panel4, wx.ID_ANY, u"-----------------------------", wx.DefaultPosition, wx.Size( -1,-1 ), wx.ALIGN_CENTER_HORIZONTAL )
        # self.staticText_psw241212.Wrap( -1 )
        #
        # bSizer455.Add( self.staticText_psw241212, 0, wx.ALL|0, 5 )

        self.staticText_psw24121 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"---公共参数---", wx.DefaultPosition,
                                                 wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.staticText_psw24121.Wrap(-1)

        bSizer455.Add(self.staticText_psw24121, 0, 0 | wx.TOP | wx.RIGHT | wx.LEFT, 5)

        self.staticText_psw241211 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"（服务端客户端需保持一致）",
                                                  wx.DefaultPosition, wx.Size(-1, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.staticText_psw241211.Wrap(-1)

        bSizer455.Add(self.staticText_psw241211, 0, 0 | wx.BOTTOM | wx.RIGHT | wx.LEFT, 5)

        bSizer452161 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText152171 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"server PC*", wx.DefaultPosition,
                                                wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText152171.Wrap(-1)

        bSizer452161.Add(self.m_staticText152171, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_server_PC = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % server_pc, wx.DefaultPosition,
                                          wx.Size(-1, -1), 0)
        bSizer452161.Add(self.text_server_PC, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer452161, 0, 0, 5)

        bSizer4521421 = wx.BoxSizer(wx.HORIZONTAL)

        self.m_staticText1521521 = wx.StaticText(self.m_panel4, wx.ID_ANY, u"远程端口*", wx.DefaultPosition,
                                                 wx.Size(99, -1), wx.ALIGN_CENTER_HORIZONTAL)
        self.m_staticText1521521.Wrap(-1)

        bSizer4521421.Add(self.m_staticText1521521, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        self.text_remote_port = wx.TextCtrl(self.m_panel4, wx.ID_ANY, u"%s" % server_port, wx.DefaultPosition,
                                            wx.Size(-1, -1), 0)
        bSizer4521421.Add(self.text_remote_port, 0, wx.ALIGN_CENTER_VERTICAL | wx.ALL, 5)

        bSizer455.Add(bSizer4521421, 0, 0, 5)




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
