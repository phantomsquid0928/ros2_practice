#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2 as pc2

class LidarListener(Node):
    def __init__(self):
        super().__init__('lidar_listener')
        topic = self.declare_parameter('topic', '/points_raw').value      # ← 실제 LiDAR 토픽으로 바꾸세요
        reliability = self.declare_parameter('reliability', 'best_effort').value  # 'best_effort'|'reliable'
        depth = int(self.declare_parameter('depth', 5).value)

        qos = QoSProfile(depth=depth)
        qos.reliability = (QoSReliabilityPolicy.RELIABLE
                           if str(reliability).lower() == 'reliable'
                           else QoSReliabilityPolicy.BEST_EFFORT)
        qos.durability = QoSDurabilityPolicy.VOLATILE

        self.create_subscription(PointCloud2, topic, self.cb, qos)
        self.get_logger().info(f"Subscribed to {topic} | {qos.reliability.name}, depth={depth}")

    def cb(self, msg: PointCloud2):
        # 포인트 개수(organized cloud면 width*height, 일반적으로 height=1)
        n_points = int(msg.width) * int(msg.height)
        stamp = f"{msg.header.stamp.sec}.{msg.header.stamp.nanosec:09d}"
        self.get_logger().info(f"cloud: {n_points} pts | frame={msg.header.frame_id} | stamp={stamp}")

        # 샘플 1개만 확인 (x,y,z). 전부 돌지 않도록 next()만 사용
        try:
            pt = next(pc2.read_points(msg, field_names=('x','y','z'), skip_nans=True), None)
            if pt is not None:
                x, y, z = pt
                self.get_logger().info(f"sample xyz: {x:.3f}, {y:.3f}, {z:.3f}")
        except Exception as e:
            self.get_logger().warn(f"read_points error: {e}")

def main():
    rclpy.init()
    node = LidarListener()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
