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


def decode_cmd_output(raw):
    for encoding in ('utf-8', 'gbk', 'mbcs'):
        try:
            return raw.decode(encoding)
        except Exception:
            pass
    return raw.decode('utf-8', errors='replace')


def run_cmd_text(cmd, startupinfo_obj=None, shell=True):
    process = subprocess.Popen(
        cmd,
        shell=shell,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        startupinfo=startupinfo_obj or startupinfo,
    )
    stdout, stderr = process.communicate()
    return decode_cmd_output(stdout or b''), decode_cmd_output(stderr or b'')


def send_cmd(cmd):
    print2(cmd)
    t, err = run_cmd_text(cmd, startupinfo_obj=startupinfo)
    print2(t)
    if err.strip():
        print2(err)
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
