#coding=utf-8
import os
import time
import sys

def add_path(dir):
    try:
        list1 = os.listdir(dir)
        for p in list1:
            a_path = dir + os.sep + p
            if p == '__pycache__':
                pass
            elif os.path.isdir(a_path):
                if a_path not in sys.path:
                    sys.path.append(a_path)
                    add_path(a_path)
    except:
        pass

s=time.time()
add_path(os.getcwd())

from myiperf import myiperf
from mythread import *
from oper_excel import oper_excel
from oper_reg import *
from oper_wifi import oper_wifi
from remote_client import remote_client
from remote_server import remote_server
from tcp_remote.report_excel import *
# from webRun_onu import webRun_onu
from handy_func import handy_func
from oper_robot import oper_robot
from oper_telnet import oper_telnet
from oper_ping import SimplePingTester
from oper_charts import *
from check_battery import *
reg = oper_reg()
print2('%2.fs'%(time.time() - s))








