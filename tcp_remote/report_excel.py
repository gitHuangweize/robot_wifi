#coding=utf-8
import os.path
import threading
import time
log_name = 'report/log/wifiLog.txt'
import traceback
from functools import wraps
# lock = threading.RLock()
# log_name = 'Log.txt'   #j记得删除

out_l = []
if not os.path.exists('report'):
    os.mkdir('report')
if not os.path.exists('report/log'):
    os.mkdir('report/log')
if not os.path.exists('report/report'):
    os.mkdir('report/report')

def print2(*args):
    args = print_txt(*args)
    out_l.append(args)
    # print2('我进来了', id(out_l))

def print_iter():
    while 1:
        if out_l:
            for i in range(10):
                try:
                    print(*out_l[0])
                    break
                except:
                    if i == 9:
                        raise
                    time.sleep(0.01)
            del out_l[0]
        time.sleep(0.003)


def print_txt(*args):
    now = time.strftime('%Y%m%d %H:%M:%S')
    args = (now,) + args
    # if not os.path.exists('/report'):
    #     os.mkdir('/report')
    # if not os.path.exists('/report/log'):
    #     os.mkdir('/report/log')
    with open(log_name.replace('.txt',f'{time.strftime("%y%m%d")}.txt'), 'a',encoding='utf-8') as f:
        print(*args, file=f)
    return args


# def print2(*args):
#     f = open(log_name.replace('.txt',f'{time.strftime("%y%m%d")}.txt'), 'a')
#     s = time.strftime('%Y%m%d %H:%M:%S')
#     args = (s,) + args
#     try:
#         print2(*args, file=f)
#     except:
#         pass
#     lock.acquire()
#     try:
#         print2(*args)
#     except:
#         try:
#             time.sleep(0.3)
#             print2(*args)
#         except:
#             pass
#     lock.release()
#     f.close()



def err_print(func):  # func接收body
    @wraps(func)
    def wrapper(self, *args, **kwargs):  # self,接收body里的self,也就是类实例
        try:
            return func(self, *args, **kwargs)
        except RuntimeError as e:  #连接wifi失败
            raise
        except Exception as e:
            # print2(traceback.format_exc())
            if 'HTTPConnectionPool' in str(e):
                # print2(traceback.format_exc())
                print2('告警信息: %s' % (e))
            else:
                if 'Request-sent' in str(e):
                    raise Exception('浏览器已关闭，请重新点击按钮开始测试。')
                # print2(traceback.format_exc())
                raise
    return wrapper


# def err_print2(func):  # func接收body
#     @wraps(func)
#     def wrapper(self, *args, **kwargs):  # self,接收body里的self,也就是类实例
#         try:
#             return func(self, *args, **kwargs)
#         except RuntimeError as e:  #连接wifi失败
#             raise
#         except Exception as e:
#             # print2(traceback.format_exc())
#             # if 'PermissionError' in str(e):
#             #     raise Exception('报错信息: %s' % (e) + '\n\n请使用管理员权限打开服务端的打流小工具。')
#             # else:
#             print2(traceback.format_exc())
#             raise

    return wrapper

def track_func():
    print2(__name__)
    a = traceback.extract_stack()
    for i in range(len(traceback.extract_stack())):
        print2('aaaa', i, a[i], type(i))
        for j in a[i]:
            print2('bbbb', j, type(j))

try:
    print('日志文件在',os.path.abspath('report/log'))
except:
    pass