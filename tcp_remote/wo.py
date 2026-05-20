# #coding=utf-8
# import threading
# import time
#
#
# class wo:
#     def jj(self,cmd):
#         if cmd=='kkk':
#             time.sleep(3)
#             print2('等')
#             print2('cmd',cmd)
#         else:
#             print2('cmd', cmd)
#
#     def tt(self,cmd):
#         threading.Thread(target=self.jj,args=(cmd,),daemon=True).start()

a="(['距离测试点1', '距离测试点2', '距离测试点3', '距离测试点4', '距离测试点5'],)"
print2(eval(a))

