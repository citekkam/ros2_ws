import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/kamil/Documents/bakalarka/ros2_ws/install/angle_visualition'
