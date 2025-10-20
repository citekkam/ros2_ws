import sys
if sys.prefix == '/usr':
    sys.real_prefix = sys.prefix
    sys.prefix = sys.exec_prefix = '/home/kamil/Documents/bakalarka/ros2_ws/src/angle_visualition/install/angle_visualition'
