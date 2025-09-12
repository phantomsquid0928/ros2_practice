#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2 as pc2
import numpy as np

from itertools import islice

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

    def _first_xyz(self, msg):
        """
        read_points / read_points_list / numpy 경로를 모두 커버해서
        한 점(x,y,z)만 안전하게 뽑아낸다.
        """
        # 1) 먼저 read_points 시도 (문서 표준: 제너레이터)
        try:
            pts = pc2.read_points(msg, field_names=('x','y','z'), skip_nans=True)
            # a) 진짜 제너레이터면 islice 로 한 점만
            if hasattr(pts, '__next__'):
                return next(islice(pts, 1), None)
            # b) 혹시 넘파이 배열로 온다면
            if isinstance(pts, np.ndarray):
                return pts[0] if pts.size >= 3 else None
            # c) 리스트/튜플이라면
            if isinstance(pts, (list, tuple)) and len(pts) > 0:
                return pts[0]
        except Exception:
            pass

        # 2) 리스트 반환 API로 폴백
        try:
            pts_list = pc2.read_points_list(msg, field_names=('x','y','z'), skip_nans=True)
            return pts_list[0] if pts_list else None
        except Exception:
            return None
    def cb(self, msg):
        n_points = int(msg.width) * int(msg.height)
        stamp = f"{msg.header.stamp.sec}.{msg.header.stamp.nanosec:09d}"
        self.get_logger().info(f"cloud: {n_points} pts | frame={msg.header.frame_id} | stamp={stamp}")

        try:
            pt = self._first_xyz(msg)
            if pt is not None:
                # namedtuple/tuple/numpy 모두 커버
                x, y, z = float(pt[0]), float(pt[1]), float(pt[2])
                self.get_logger().info(f"sample xyz: {x:.3f}, {y:.3f}, {z:.3f}")
        except Exception as e:
            self.get_logger().info(f"read_points error: {e}")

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
