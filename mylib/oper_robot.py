# coding=utf-8
import json
import time
from collections import defaultdict
from tcp_remote.report_excel import *
import requests

# 1、设置地图，虚拟墙
# 2、移动机器人到指定位置，检查位置
# 3、用wifi6网卡，搜索wifi，检查wifi功率，iperf正反向打流，记录结果
# 循环2-3

sess = requests.Session()
robot_url = 'http://192.168.11.1'
headers = {"Accept-Encoding": "gzip, deflate",
           "Accept-Language": "zh-CN,zh;q=0.9,en;q=0.8,en-GB;q=0.7,en-US;q=0.6",
           "Connection": "keep-alive",
           "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/144.0.0.0 Safari/537.36 Edg/144.0.0.0",
           "accept": "application/json"}


# 操作机器人
class oper_robot():
    def __init__(self, url=robot_url, port=1448):
        self.host = f'{url}:{port}'
        self.flag = []

    def set_host(self, url, port):
        self.host = f'{url}:{port}'

    def get1(self, url):
        url1 = f'{self.host}{url}'
        try:
            rs = sess.get(url1, headers=headers)
        except:
            print2('get',url1)
            raise
        rs = rs.json()
        return rs

    def post1(self,url,data):
        url1 = f'{self.host}{url}'
        try:
            rs = sess.post(url1, headers=headers,data=json.dumps(data))
        except:
            print2('post',url1,rs)
            raise
        rs = rs.json()
        return rs

    def robot_init(self):
        # 检查机器人能力值，如果为False会影响后续接口调用
        print2('机器人初始化')
        rs = self.get1('/api/core/system/v1/capabilities')
        normal_tag = True
        print2('初始化能力值：')
        for v in rs:
            print2(f"{v['name']} {v['version']}: {v['enabled']}")
            if not v["enabled"]:
                normal_tag = False
        if not normal_tag:
            raise Exception("机器人能力值异常")
        rs = self.get1('/api/core/system/v1/power/status')
        print2('机器人当前电量为', rs)
        rs = self.get1('/api/core/system/v1/robot/info')
        print2('机器人信息', rs)
        rs = self.get1('/api/core/system/v1/robot/health')  #后面加个循环，每秒调用一次
        print2('机器人健康状态信息', rs)
        rs = self.get1('/api/core/system/v1/parameter?param=base.max_moving_speed')
        print2('机器人最大线速度', rs)
        rs = self.get1('/api/core/system/v1/parameter?param=base.max_angular_speed')
        print2('机器人最大角速度速度', rs)
        rs = self.get1('/api/platform/v1/events')  #后面加个循环，每秒调用一次
        print2('机器人事件信息', rs)
        self.get_pois()
        # rs = self.get1('')

    def get_batteryPercentage(self):
        rs = self.get1('/api/core/system/v1/power/status')
        print2('机器人当前电量为', rs["batteryPercentage"])
        return rs["batteryPercentage"]

    def get_pois(self):
        #获取地图的星标信息，就是wifi的测试点
        rs = self.get1('/api/core/artifact/v1/pois')
        print_txt('机器人poi信息', rs)
        # print2('测试点坐标如下：')
        self.display_name_list=[]
        for d in rs:
            # print2(f"{d['metadata']['display_name']}：{d['pose']}")
            self.display_name_list.append(d['metadata']['display_name'])
        self.test_pois_rs = rs

    def move_robot(self,poi_dict,mode=0):
        #这是一个多线程
        if mode == 0:
            t = '自由导航'
        elif mode ==2:
            t = '轨道优先模式'
        elif mode ==1:
            t = '严格轨道模式'
        else:
            raise Exception(f'没有mode{mode}模式')
        print2(f"机器人开始移动（{t}），目标地址 {poi_dict['metadata']['display_name']}，坐标为{poi_dict['pose']}")

        data = {
            "action_name": "slamtec.agent.actions.MoveToAction",
            "options": {
                "target": {
                    "x": poi_dict['pose']['x'],
                    "y": poi_dict['pose']['y'],
                    "z": 0
                },
                "move_options": {
                    "mode": mode,
                    "flags": self.flag,
                    "yaw": 0,
                    "acceptable_precision": 0,
                    "fail_retry_count": 0
                }
            }
        }
        rs = self.post1('/api/core/motion/v1/actions',data)
        print2('移动结果',rs)
        self.action_dest = f"目的地{poi_dict['metadata']['display_name']}，坐标为{poi_dict['pose']}"
        self.action_id = rs['action_id']
        return rs


    def get_poi_by_names(self,poisName_list):
        #获取测试点位置信息
        #三个房间左上右下的测试
        #直线距离测试
        #角度测试
        poi_dics = []
        for v in poisName_list:
            for poi in self.test_pois_rs:
                if v ==poi['metadata']['display_name']:
                    poi_dics.append(poi)
        # print2('poi_dics',poi_dics)
        return poi_dics

    def get_robot_pose(self):
        rs = self.get1('/api/core/slam/v1/localization/pose')
        print2('当前位置',rs)

    def get_robot_statu(self):
        print2(f'获取任务{self.action_id}运行状态')
        s=time.time()
        while time.time()-s<180:
            rs = self.get1(f'/api/core/motion/v1/actions/{self.action_id}')
            print2('运行状态',rs)
            if rs['state']['result']!=0:
                raise Exception(f'运行状态异常，{self.action_dest} {rs}')
            if rs["state"]["status"]==4:
               print2('已到达位置，任务结束')
               break
            elif rs["state"]["status"]==1:
                print2(f'移动中，第{int(time.time()-s)}秒')
                time.sleep(3)
            else:
                print2('未知状态码，移动中',rs["state"]["status"],int(time.time()-s),'秒')
                time.sleep(3)
            self.get_robot_pose()

    def gohome(self):
        #回桩
        data = {
            "action_name": "slamtec.agent.actions.GoHomeAction",
            "options": {
                "target": {
                    "x": 0,
                    "y": 0,
                    "z": 0
                },
                "move_options": {
                    "mode": 0,
                    "flags": [],
                    "yaw": 0,
                    "acceptable_precision": 0,
                    "fail_retry_count": 0
                }
            }
        }
        rs = self.post1('/api/core/motion/v1/actions',data)
        print2(rs)
        self.action_id = rs['action_id']

    def group_by_prefix(self,items):
        """按相同前缀分组"""
        import re

        # 提取前缀（去掉数字部分）
        def get_prefix(item):
            # 找到第一个数字的位置
            match = re.search(r'\d', item)
            if match:
                return item[:match.start()]
            return item

        groups = defaultdict(list)

        for item in items:
            prefix = get_prefix(item)
            groups[prefix].append(item)

        # 在每个分组内排序
        result = {}
        for prefix, group_items in groups.items():
            # 按数字排序
            def extract_number(item):
                match = re.search(r'\d+', item)
                return int(match.group()) if match else 0

            sorted_items = sorted(group_items, key=lambda x: (extract_number(x), x))
            result[prefix] = sorted_items

        return result



if __name__ == '__main__':
    o = oper_robot()
    o.robot_init()
    # l1 = ['1001左上', '1001右下', '储物室2左上', '储物室2右下', '储物室3左上', '储物室3右下']
    l1=['虚拟点1']
    poi_dics = o.get_poi_by_names(l1)
    for d in poi_dics:
        o.move_robot(d,2)
        o.get_robot_statu()
        print2('已到达位置，三秒后下一个')
        time.sleep(3)
    # l1 = ['距离测试点1', '距离测试点2', '距离测试点3', '距离测试点4', '距离测试点5']
    # poi_dics = o.get_poi_by_names(l1)
    # for d in poi_dics:
    #     o.move_robot(d)
    #     o.get_robot_statu()
    #     print2('已到达位置，三秒后下一个')
    #     time.sleep(3)

    o.gohome()
    o.get_robot_statu()


