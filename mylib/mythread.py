import inspect, ctypes
import threading
from tcp_remote.report_excel import *

def _async_raise(tid, exctype):
    """raises the exception, performs cleanup if needed"""
    tid = ctypes.c_long(tid)
    if not inspect.isclass(exctype):
        exctype = type(exctype)
    res = ctypes.pythonapi.PyThreadState_SetAsyncExc(tid, ctypes.py_object(exctype))
    if res == 0:
        # pass
        print2('thread id had closed')
        # raise ValueError("invalid thread id")
    elif res != 1:
        # """if it returns a number greater than one, you're in trouble,
        # and you should call it again with exc=NULL to revert the effect"""
        ctypes.pythonapi.PyThreadState_SetAsyncExc(tid, None)
        raise SystemError("PyThreadState_SetAsyncExc failed")
    else:
        print2(f'关闭线程res {res}')


def stop_thread(thread):
    # print2('thread.ident',thread.ident)
    _async_raise(thread.ident, SystemExit)

from functools import wraps


def start_thread(text=''):  # 多线程运行
    def wrapper(func):
        @wraps(func)   #使func.__name__返回的仍是传入的方法，而不是wrapper
        def run(self, *args, **kwargs):
            print2('start_thread:',func.__name__)
            if 'conn_wifi' == func.__name__: #获取客户端参数
                self.conn_wifi_thread = threading.Thread(target=func, args=(self,) + args, kwargs=kwargs, daemon=True)
                self.conn_wifi_thread.start()
            elif 'start_client' == func.__name__:  #开始测试
                self.start_client_thread = threading.Thread(target=func, args=(self,) + args, kwargs=kwargs, daemon=True)
                self.start_client_thread.start()
            elif 'start_roaming' == func.__name__:  #开始测试
                self.start_roaming_thread = threading.Thread(target=func, args=(self,) + args, kwargs=kwargs, daemon=True)
                self.start_roaming_thread.start()
            elif 'connect_server' == func.__name__:  #连接远程服务器
                self.connect_server_thread = threading.Thread(target=func, args=(self,) + args, kwargs=kwargs,
                                                            daemon=True)
                self.connect_server_thread.start()
            elif 'connect_server' == func.__name__:  #连接远程服务器
                self.start_server_thread = threading.Thread(target=func, args=(self,) + args, kwargs=kwargs,
                                                            daemon=True)
                self.start_server_thread.start()
            else:
                threading.Thread(target=func, args=(self,) + args, kwargs=kwargs, daemon=True).start()
        return run
    return wrapper


#
# if __name__ == '__main__':
#     tt = threading.Thread(target=gg)
#     tt.start()
#     print2(tt)
#     stop_thread(tt)
#     print2('dfzlsdkjflk')
