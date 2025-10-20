import rclpy
from rclpy.node import Node
from mrs_modules_msgs.msg import Llcp  

def bytes_to_hex(bseq):
    # e.g. [18, 52, 171, 205] -> "12 34 ab cd"
    return " ".join(f"{b:02x}" for b in bseq)

class MinimalSubscriber(Node):
    def __init__(self):
        super().__init__('MinimalSubscriber')

        self.subscription = self.create_subscription(
            Llcp,
            '/llcp_ros/llcp_in',          
            self.cb_llcp,
            10
        )
        self.get_logger().info('LLCP printer started. Waiting for messages...')

    def cb_llcp(self, msg: Llcp):
        self.get_logger().info(f"Received message with ID: {msg.payload}")
        #self.get_logger().info(f"Received message with ID: {msg.id}")


def main():
    rclpy.init()
    node = MinimalSubscriber()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

