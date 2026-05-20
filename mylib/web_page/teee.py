import logging
import os
import time
import traceback
from selenium import webdriver
from base_page import base_page
from selenium.common.exceptions import UnexpectedAlertPresentException
from base_method import base_method
from report_excel import *
options = webdriver.ChromeOptions()
options.add_argument('lang=en_US')
# options.add_argument('--headless')  # 后台运行
options.add_argument('--ignore-certificate-errors')  # 忽略证书告警
options.add_argument('--disable-dev-shm-usage')
# # 下面四行供调试时使用
# path = r'D:\auto_chrome1'
# options.add_argument("--remote-debugging-port=9223")
# options.add_argument(r"--user-data-dir={}".format(path))
options.add_experimental_option("debuggerAddress", "127.0.0.1:9223")
print2('ddf')
DRIVER_PATH = r'..\..\chromedriver.exe'
driver = webdriver.Chrome(executable_path=DRIVER_PATH, options=options)
print2('d11df')
bp = base_page(driver)
onu_web=base_method(driver)
# driver.get('192.168.1.1')
# bp.switch_in_iframe('contentIframe')
# ele = bp.find_element('//*[@value="ciphersuite_t" and @class="justhover"]')
# bp.click_ele(ele)  #wpa的tkip选项,wpa2的加密方式选项不选也能提交

wlan_d = {
    'ssid': '//*[@name="ssid"]',
    # 选项已打开的时候
    # div下拉框已显示选项，此时不能再点击该项
    'encrypt_s': '//select[@id="security_method"]',  # now,同时作 点击项
    'encrypt_a': '//select[@id="security_method"]/option',  # 加密方式all_option
    'channelWidth_s': '',
    'channelWidth_a': '',
    'channelNumber_s': '',
    'channelNumber_a': '',
    'name': '/../../th',  # 在加密方式、频宽、信道后面加，可get 名字
    'channel': ''
}

onu_web.in_leftFrame()
# onu_web.in_mainFrame()
# bp.click( '//*[@href="boaform/formWlanRedirect?redirect-url=/wlwpa.asp&wlan_idx=0"]')  #进入安全设置
bp.click('//*[contains(@href,"wlwpa.asp&wlan_idx")]')
onu_web.in_mainFrame()
print2('get %sg %s' % ('text', bp.get_attribute(wlan_d['encrypt_s'] + wlan_d['name'], name='innerHTML')))
encrypt_now = bp.get_select_text(wlan_d['encrypt_s'])
channel_l = bp.get_attributes(wlan_d['encrypt_a'], name='innerHTML')
print2('now:', encrypt_now, 'all_option:', channel_l)


# def _try_again(func):
#     def run():
#         try:
#             return func()
#         except:
#             print2('fail,sleep 5s and retry')
#             time.sleep(5)
#             bp.reload_in_frame()
#             return func()
#
#     return run
#
# @_try_again
# def get_onu_count():
#     '''获取onu的在线数量和注册数量'''
#     bp.switch_in_iframe('mainFrame')
#     bp.click('xpath', '//input[@id="refresh"]')
#     aa = bp.execute_script('return document.form.onuCount.value;')
#     print2('onucount', aa.split('/'))
#     return aa.split('/')
#
#
# print2(get_onu_count())
# import re
# d='onu web获取结果'
# a=bp.get_attributes("xpath", '//msg[contains(text(),"%s")]'%d, 'innerHTML')
# print2(len(a))
# for i in a:
#     print2(re.findall('%s：(.*)'%d,i)[0]+',')
#
# print2('1111111111111111111111111111111111')
#
# d='olt web获取结果'
# a=bp.get_attributes("xpath", '//msg[contains(text(),"%s")]'%d, 'innerHTML')
# print2(len(a))
# for i in a:
#     print2(re.findall('%s：(.*)'%d,i)[0]+',')

# innerHTML 会返回元素的内部 HTML， 包含所有的HTML标签。
# textContent 和 innerText 只会得到文本内容，而不会包含 HTML 标签。

# eles=driver.find_elements("xpath",'//msg[contains(text(),"onu web获取结果")]')
# print2(len(eles))
# for ele in eles:
#
#     print2(ele.innerHTML)
#     print2(ele.text)

    # print2(ele)
# bp.switch_in_iframe('mainFrame')
# bp.switch_in_iframe0('mainFrame2')
# print2('dkfsldkfsldf')
# time.sleep(5)
# from selenium.common.exceptions import UnexpectedAlertPresentException
# try:
#     bp.click('xpath', '//div/input[@value="Submit" and @class="btn"]')
# except UnexpectedAlertPresentException as e:
#     print2('dofpdfopdfo65465')
# driver.get('https://192.168.6.25')

#
from selenium.webdriver.support.ui import Select

# p=bp.get_select_text('xpath', '//*[@id="Frm_ServList"]')
# print2(p,type(p),len(p))



# print2(bp.execute_script('return mnobj.names;'))
#
#
# try:
#     d = bp.get_text('xpath', '//input[@id="B_ssid"]').strip().lower()
#     print2('123',d,len(d))
#     if d == '':
#         d = bp.get_attribute('xpath', '//input[@id="B_ssid"]', 'value')
#         print2('dd',d)
# except Exception as e:
#     pass
# driver.get('http://192.168.100.2')
# print2(driver.current_url)
# bp.find_element('xpath','//*[contains(text(),"ERR_")]')

# # print2(driver.get_cookies())
# bp.switch_in_iframe('mainFrame')
# bp.switch_in_iframe0('mainFrame2')
#
# bp.select_by_value('xpath', '//select[@id="selectonuport"]','2')
#
# driver.switch_to.frame()
#
# driver.switch_to.frame(driver.find_element_by_xpath('//*[@id="2_189_page_wrapper"]/iframe'))
# driver.switch_to.frame(driver.find_element_by_xpath('//*[@id="frameID1"]/frame[2]'))
# driver.switch_to.frame(driver.find_element_by_xpath('//*[@id="issueList"]'))
# driver.switch_to.frame(driver.find_element_by_xpath('/html/body/table/tbody/tr[2]/td/iframe[1]'))
# print2(bp.get_text('xpath','//*[@class="table_oddrow_td_hand"]'))
#
# bp.click('xpath','//a[contains(@href,"onuWan")]/li')
#
# driver.execute_script('''$('font:contains("Authentication")').click()''')
# driver.execute_script('''$('li:contains("WAN")').click();'''
#
#
# '''获取onu_mode:2801rd'''
# '''veip透传模板，打流onu 桥wan'''
# '''配置srv veip模板 auto_veip'''
# ''' run keyword if    '${d}[${onu类型}]'=='hgu'    write and sleep1    onu 1-${onu数量} profile srv name auto_veip'''
