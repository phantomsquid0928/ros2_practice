import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/eunjee/ros2_ws/src/beginner_tutorials/install/beginner_tutorials'
