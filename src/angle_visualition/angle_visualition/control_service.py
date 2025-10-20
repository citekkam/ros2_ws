#!/usr/bin/env python3
# file: gyro_cal_srv/gyro_cal_server_wait.py

import threading
import rclpy
from rclpy.node import Node
from rclpy.executors import MultiThreadedExecutor
from rclpy.callback_groups import ReentrantCallbackGroup
from std_srvs.srv import Trigger
from mrs_modules_msgs.msg import Llcp


class CalibrationServerWait(Node):
    def __init__(self):
        super().__init__('calibration_server_wait')

        # ---------------- Parameters (override from CLI if needed) ----------------
        # Topics
        self.declare_parameter('out_topic', '/llcp_ros/llcp_out')  # where we publish the command
        self.declare_parameter('in_topic',  '/llcp_ros/llcp_in')   # where we listen for ACKs

        # Command to send when /calibrate is called
        self.declare_parameter('calib_cmd_id', 42)                 # uint16/uint8 per your message
        self.declare_parameter('payload_bytes', [42])              # example payload
        self.declare_parameter('set_checksum_matched', True)       # set flag in the cmd (synthetic)

        # What counts as a successful ACK?
        # default: same ID back and payload byte at index=1 equals 1
        self.declare_parameter('ack_expect_id', 42)
        self.declare_parameter('ack_byte_index', 1)
        self.declare_parameter('ack_success_byte', 1)

        # Timeout for waiting on ACK
        self.declare_parameter('ack_timeout_sec', 5.0)

        # ---------------- Resolve frequently used params ----------------
        self.out_topic = str(self.get_parameter('out_topic').value)
        self.in_topic  = str(self.get_parameter('in_topic').value)
        self.ack_timeout = float(self.get_parameter('ack_timeout_sec').value)

        # ---------------- Concurrency: reentrant callback group ----------------
        self.cb_group = ReentrantCallbackGroup()

        # Pub/Sub
        self.cmd_pub = self.create_publisher(Llcp, self.out_topic, 10)

        self.ack_event = threading.Event()
        self.last_ack_str = ''

        self.ack_sub = self.create_subscription(
            Llcp,
            self.in_topic,
            self._on_ack,
            10,
            callback_group=self.cb_group
        )

        # Service
        self.calib_srv = self.create_service(
            Trigger,
            'calibrate',
            self._on_calibrate,
            callback_group=self.cb_group
        )

        self.get_logger().info(
            f"Ready. Service: /calibrate -> publish to {self.out_topic}, "
            f"wait for ACK on {self.in_topic} (timeout {self.ack_timeout:.1f}s)"
        )

    # ---------------- Subscriber: handle ACKs ----------------
    def _on_ack(self, msg: Llcp):
        ack_expect_id    = int(self.get_parameter('ack_expect_id').value)
        ack_byte_index   = int(self.get_parameter('ack_byte_index').value)
        ack_success_byte = int(self.get_parameter('ack_success_byte').value)

        ok = False
        if msg.id == ack_expect_id:
            if 0 <= ack_byte_index < len(msg.payload):
                ok = (int(msg.payload[ack_byte_index]) & 0xFF) == (ack_success_byte & 0xFF)

        self.last_ack_str = (
            f"ACK(id={msg.id}, payload={list(msg.payload)}, "
            f"checksum_ok={bool(msg.checksum_matched)})"
        )

        if ok:
            self.get_logger().info(f"ACK success: {self.last_ack_str}")
            self.ack_event.set()
        else:
            # Not the one we’re waiting for – keep listening.
            self.get_logger().debug(f"Ignored ACK: {self.last_ack_str}")

    # ---------------- Service: send command and wait ----------------
    def _on_calibrate(self, _req, res):
        # Reset state for a fresh wait
        self.ack_event.clear()
        self.last_ack_str = ''

        # Build command from parameters
        msg = Llcp()
        msg.id = int(self.get_parameter('calib_cmd_id').value)
        msg.checksum_matched = bool(self.get_parameter('set_checksum_matched').value)
        payload_param = self.get_parameter('payload_bytes').value or []
        msg.payload = [int(b) & 0xFF for b in payload_param]

        # Publish command
        self.get_logger().info(
            f"Publishing calibration command -> id={msg.id}, payload={list(msg.payload)} "
            f"to {self.out_topic}"
        )
        self.cmd_pub.publish(msg)

        # Wait for success ACK (subscriber runs concurrently)
        ok = self.ack_event.wait(timeout=self.ack_timeout)

        if ok:
            res.success = True
            res.message = self.last_ack_str or 'SUCCESS'
            self.get_logger().info(f'Calibration completed: {res.message}')
        else:
            res.success = False
            res.message = f'timeout waiting for ACK ({self.ack_timeout:.1f}s)'
            self.get_logger().warn(res.message)
        return res


def main():
    rclpy.init()
    node = CalibrationServerWait()
    # At least 2 threads so service and subscription can run simultaneously
    executor = MultiThreadedExecutor(num_threads=2)
    executor.add_node(node)
    try:
        executor.spin()
    finally:
        executor.shutdown()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
