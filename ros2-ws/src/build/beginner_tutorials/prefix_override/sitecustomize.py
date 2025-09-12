import sys
if sys.prefix == '/home/b202/ros2-ws/.venv':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/b202/ros2-ws/src/install/beginner_tutorials'
