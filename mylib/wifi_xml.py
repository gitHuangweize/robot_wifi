import subprocess
import re
from tcp_remote.report_excel import *

xml_name = 'None.xml'
ssid = 'FTTH_8C2FB4_5G'
psw = '12345678'
interface = 'WLAN'

startupinfo = subprocess.STARTUPINFO()
startupinfo.dwFlags = subprocess.CREATE_NEW_CONSOLE | subprocess.STARTF_USESHOWWINDOW
startupinfo.wShowWindow = subprocess.SW_HIDE


def send_cmd(cmd):
    print2(cmd)
    process = subprocess.Popen(cmd,
                               stdout=subprocess.PIPE, startupinfo=startupinfo)
    outs = process.communicate()
    try:
        t = outs[0].decode('gbk')
    except:
        t = outs[0].decode('utf-8')
    print2(t)
    return t


def wifi_cmd(xml_name, ssid, psw, interface):
    with open(xml_name, 'r') as f:
        rr = f.read()

    def strtohex(a):
        t = ''
        for i in range(len(a)):
            b = hex(ord(a[i])).replace('0x', '')
            t += b
        return t.upper()

    ssid_hex = strtohex(ssid)
    rr = re.sub('<protected>(.*)</protected>', '<protected>false</protected>', rr)
    rr = re.sub('<keyMaterial>(.*)</keyMaterial>', '<keyMaterial>%s</keyMaterial>' % psw, rr)
    rr = re.sub('<name>(.*)</name>', '<name>%s</name>' % ssid, rr)
    rr = re.sub('<hex>(.*)</hex>', '<hex>%s</hex>' % ssid_hex, rr)

    with open(xml_name, 'w') as f:
        f.write(rr)

    send_cmd('netsh wlan disconnect interface="%s"' % interface)
    send_cmd(r'netsh wlan delete profile "%s"' % ssid)
    send_cmd(r'netsh wlan add profile "%s"' % xml_name)
    rs = send_cmd(r'netsh wlan connect name="%s" ssid="%s" interface="%s"' % (ssid, ssid, interface))
    print2('wpa3 conn rs0')
    print2(rs)
    print2('wpa3 conn rs1')
    return rs
# wifi_cmd(xml_name,ssid,psw,interface)