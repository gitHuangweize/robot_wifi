import time

import psutil
from tcp_remote.report_excel import print2

def get_battery_info_psutil():
    battery = psutil.sensors_battery()

    if battery is None:
        return "未检测到电池"

    percent = battery.percent
    plugged = battery.power_plugged
    time_left = battery.secsleft if battery.secsleft != psutil.POWER_TIME_UNLIMITED else "正在充电"

    return {
        "电量百分比": percent,
        "是否接通电源": "是" if plugged else "否",
        "剩余时间（秒）": time_left if isinstance(time_left, str) else f"{time_left}秒"
    }

import requests
import json
from flask import Flask

# http://flask.pocoo.org/docs/0.12/api/#flask.Flask
app = Flask(__name__)

def send_ding_msg_deco(func):
    def wrapper(*args, **kwargs):
        if len(args) == 2:
            if args[1] == '0':
                return
        elif 'mobile' in kwargs.keys():
            if kwargs['mobile'] == '0':
                return
        func(*args, **kwargs)
    return wrapper

@send_ding_msg_deco
def send_ding_msg(msg, mobile=None):
    '''发送自定义信息到钉钉'''
    if msg:
        from datetime import datetime
        now_time=str(datetime.now()).split('.')[0]+'\n'
        msg = 'dd:%s%s' % (now_time,msg)  # 设置了dd为关键字，只有带dd的才能发送
        # 请求的URL，WebHook地址
        webhook = "https://oapi.dingtalk.com/robot/send?access_token=cef643b93b25a05ace43f29a57bb883cb5b32348cf18fe92a54ae649bf8b954a"
        header = {"Content-Type": "application/json", "Charset": "UTF-8"}  # 构建请求头部
        message = {"msgtype": "text", "text": {"content": msg},
                   "at": {"isAtAll": False, "atMobiles": [mobile]}}  # 构建请求数据
        message_json = json.dumps(message)  # 对请求的数据进行json封装
        requests.post(url=webhook, data=message_json, headers=header)  # 发送请求

def check_pc_battery():
    info = get_battery_info_psutil()
    print2(time.strftime('%y%m%d %H%M%S'),'笔记本电量信息：', info)
    # for key, value in info.items():
    #     print2(f"{key}: {value} {type(value)}")
    if info['电量百分比'] <= 95 and info['是否接通电源'] == '否':
        # if info['电量百分比'] <= 100:
        send_ding_msg(f'请为机器人笔记本电脑更换充电宝 {info}')


# 使用
if __name__ == "__main__":
    while True:
        check_pc_battery()
        time.sleep(120)
