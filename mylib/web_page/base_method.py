import base_page
"""
定义8种定位方式，简洁代码输入
"""
xpath = 'xpath'
id = 'id'
name = 'name'
class_name = 'class name'
link_text = 'link text'
partial_link_text = 'partial link text'
css = 'css selector'
tag_name = "tag name"

'''放置onu的一些公用功能'''
class base_method:
    def __init__(self, driver):
        self.bp = base_page.base_page(driver)

    '''frame框架'''

    def in_topFrame(self):
        '''进入topFrame，一般是一级目录'''
        self.bp.switch_in_iframe('topFrame')

    def in_leftFrame(self):
        '''进入leftFrame，一般是耳机目录'''
        self.bp.switch_in_iframe('leftFrame')

    def in_mainFrame(self):
        '''进入mainFrame，获取内容一般用这个'''
        self.bp.switch_in_iframe('mainFrame')

    def in_mainFrame2(self):
        '''进入mainFrame，获取内容一般用这个'''
        self.bp.switch_in_iframe('mainFrame2')

    def in_codeFrame(self):
        '''进入code'''
        self.bp.switch_in_iframe('code')

    def in_viewFrame(self):
        '''进入view'''
        self.bp.switch_in_iframe('view')

    def in_contentIframe(self):
        '''进入view'''
        self.bp.switch_in_iframe('contentIframe')
