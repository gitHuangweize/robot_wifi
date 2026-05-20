import sys
import os


def add_path(dir):
    for p in os.listdir(dir):
        a_path = dir + os.sep + p
        if p == '__pycache__':
            pass
        elif os.path.isdir(a_path):
            if a_path not in sys.path:
                sys.path.append(a_path)
                add_path(a_path)


add_path(os.getcwd())

