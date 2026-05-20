import requests
import copy

import warnings
from urllib3.exceptions import InsecureRequestWarning

# 步骤 2：按类别忽略（只忽略 InsecureRequestWarning）
warnings.filterwarnings("ignore", category=InsecureRequestWarning)
form_headers = {"Accept": "application/json, text/plain, */*",
                 "Connection": "keep-alive",
                 "User-Agent":
                     "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/128.0.0.0 Safari/537.36",
                 "Accept-Language": "en-US,en;q=0.9",
                 "Content-Type": "application/x-www-form-urlencoded"}
json = {"Content-Type": "application/json;chartset=utf-8"}

def update1(d1):
    a = copy.deepcopy(form_headers)
    a.update(d1)
    return a


class my_requests():
    def post(self, url, headers=form_headers, data='',timeout=10):
        rs = requests.post(url, verify=False, headers=headers, data=data,timeout=timeout)
        return rs.json()

    def get(self,url,headers=form_headers,timeout=10):
        rs = requests.get(url, verify=False, headers=headers,timeout=timeout)
        return rs.json()

    def post0(self, url, headers=form_headers, data='',timeout=10):
        rs = requests.post(url, verify=False, headers=headers, data=data,timeout=timeout)
        return rs

    def get0(self,url,headers=form_headers,timeout=10):
        rs = requests.get(url, verify=False,headers=headers,timeout=timeout)
        return rs

# m = my_requests()
# rs=m.get0(f'https://192.168.131.1/boafrm/getASPdata/FMask')
# print2(rs.text)
# rs=m.post0('https://192.168.131.1/boafrm/admin/formUserLogin',data={'username':'admin',
# 'password':'admin123','csrfMask':rs.text})
# print2(rs)
# print2(rs.text)


