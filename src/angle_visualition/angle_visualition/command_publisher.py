# file: gyro_cal_pub/gyro_cal_pub.py
import rclpy
from rclpy.node import Node
from mrs_modules_msgs.msg import Llcp

class MinimalPublisher(Node):
    def __init__(self):
        super().__init__('MinimalPublisher')

    #     self.publisher_ = self.create_publisher(Llcp, '/llcp_ros/llcp_out', 10)
    #     timer_period = 1  # seconds
    #     self.timer = self.create_timer(timer_period, self.timer_callback)
    #     self.i = 0

    # def timer_callback(self):
    #     msg = Llcp()
    #     msg.id = 32
    #     msg.checksum_matched = True
    #     payload = [self.i]
    #     msg.payload = list(int(b) & 0xFF for b in payload)
    #     self.publisher_.publish(msg)
    #     self.get_logger().info('Publishing: "%s"' % msg.payload)
    #     self.i += 1


        # params you can override from CLI
        self.declare_parameter('out_topic', '/llcp_ros/llcp_out')
        self.declare_parameter('calib_cmd_id', 42)     # the ID you want to send
        self.declare_parameter('payload_bytes', [1])     # e.g. [1,2,3]

        out_topic = self.get_parameter('out_topic').value
        self.pub = self.create_publisher(
            Llcp, 
            out_topic, 
            10)

        self.get_logger().info(f"Publishing to {out_topic}. "
                               f"Type 'yes' to send calibration command.")

        # simple loop timer to read stdin without blocking ROS executor
        self.timer = self.create_timer(0.1, self.poll_stdin)

        # small, non-blocking input buffer
        self._buf = ''

    def poll_stdin(self):
        import sys, select
        if select.select([sys.stdin], [], [], 0)[0]:
            line = sys.stdin.readline().strip().lower()
            if line == 'yes':
                self.send_calibration()
            elif line:
                self.get_logger().info("Type 'yes' to send, or Ctrl+C to quit.")

    def send_calibration(self):
        msg = Llcp()
        msg.id = int(self.get_parameter('calib_cmd_id').value)
        msg.checksum_matched = True
        payload = self.get_parameter('payload_bytes').value or []
        msg.payload = list(int(b) & 0xFF for b in payload)
        self.pub.publish(msg)
        self.get_logger().info(f"Calibration command sent (id={msg.id}, payload={list(msg.payload)})")

def main():
    rclpy.init()
    node = MinimalPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
