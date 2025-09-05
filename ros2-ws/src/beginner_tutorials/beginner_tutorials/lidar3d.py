#!/usr/bin/env python3
# -*- coding: utf-8 -*-
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy, DurabilityPolicy
from rclpy.duration import Duration
from sensor_msgs.msg import PointCloud2

class LidarLatencyProbe(Node):
    def __init__(self):
        super().__init__('lidar_latency_probe')
        self.declare_parameter('topic', '/lidar3D')
        self.declare_parameter('log_every_sec', 1.0)

        self.topic = self.get_parameter('topic').get_parameter_value().string_value
        self.log_every = float(self.get_parameter('log_every_sec').get_parameter_value().double_value)

        qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=1,
        )
        self.sub = self.create_subscription(PointCloud2, self.topic, self.cb, qos)
        self._last_log = self.get_clock().now()
        self._cnt = 0
        self._age_sum_ms = 0.0
        self._age_max_ms = 0.0
        self.get_logger().info(f'Probing latency on {self.topic} (BEST_EFFORT, depth=1)')

    def cb(self, msg: PointCloud2):
        now_ns = int(self.get_clock().now().nanoseconds)
        stamp_ns = int(msg.header.stamp.sec) * 1_000_000_000 + int(msg.header.stamp.nanosec)
        age_ms = max(0.0, (now_ns - stamp_ns) / 1e6)

        self._cnt += 1
        self._age_sum_ms += age_ms
        if age_ms > self._age_max_ms:
            self._age_max_ms = age_ms

        if (self.get_clock().now() - self._last_log) > Duration(seconds=self.log_every):
            avg = self._age_sum_ms / max(1, self._cnt)
            self.get_logger().info(f'AGE avg={avg:.1f} ms  max={self._age_max_ms:.1f} ms  n={self._cnt}')
            self._cnt = 0
            self._age_sum_ms = 0.0
            self._age_max_ms = 0.0
            self._last_log = self.get_clock().now()

def main():
    rclpy.init()
    node = LidarLatencyProbe()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
