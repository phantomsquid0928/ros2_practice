#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
local_path_pub (ROS2 / rclpy)
- Global Path(nav_msgs/Path)와 /odom(nav_msgs/Odometry)를 구독
- 차량 현재 위치에 가장 가까운 웨이포인트부터 local_path_size개를 잘라
  /local_path(nav_msgs/Path)로 퍼블리시

Parameters (ros2 param)
-----------------------
global_path_topic : str = "/global_path"
odom_topic        : str = "/odom"
local_path_topic  : str = "/local_path"
local_path_size   : int = 100        # 50~200 권장
frame_id          : str = "map"      # 출력 Path 헤더 프레임
publish_hz        : float = 20.0
"""

import math
from typing import Optional

import rclpy
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile,
    QoSReliabilityPolicy,
    QoSDurabilityPolicy,
    QoSHistoryPolicy,
)

from nav_msgs.msg import Odometry, Path
from geometry_msgs.msg import PoseStamped


class LocalPathPublisher(Node):
    def __init__(self):
        super().__init__('local_path_pub')

        # ===== Parameters =====
        self.declare_parameter('global_path_topic', '/global_path')
        self.declare_parameter('odom_topic', '/odom')
        self.declare_parameter('local_path_topic', '/local_path')
        self.declare_parameter('local_path_size', 100)
        self.declare_parameter('frame_id', 'map')
        self.declare_parameter('publish_hz', 20.0)

        self.global_path_topic: str = self.get_parameter('global_path_topic').value
        self.odom_topic: str = self.get_parameter('odom_topic').value
        self.local_path_topic: str = self.get_parameter('local_path_topic').value
        self.local_path_size: int = int(self.get_parameter('local_path_size').value)
        self.frame_id: str = self.get_parameter('frame_id').value
        publish_hz: float = float(self.get_parameter('publish_hz').value)

        # ===== QoS =====
        # Odometry는 센서 성격 → Best Effort/KeepLast
        qos_odom = QoSProfile(
            reliability=QoSReliabilityPolicy.BEST_EFFORT,
            durability=QoSDurabilityPolicy.VOLATILE,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=10,
        )
        # Path는 신뢰 위주 → Reliable/KeepLast
        qos_path = QoSProfile(
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=10,
        )

        # ===== Subscribers =====
        self.create_subscription(Odometry, self.odom_topic, self._odom_cb, qos_odom)
        self.create_subscription(Path, self.global_path_topic, self._global_path_cb, qos_path)

        # ===== Publisher =====
        self.local_pub = self.create_publisher(Path, self.local_path_topic, qos_path)

        # ===== State =====
        self._have_odom: bool = False
        self._have_path: bool = False
        self._x: float = 0.0
        self._y: float = 0.0
        self._last_idx: Optional[int] = None  # 성능 최적화용 마지막 인덱스(선택)

        self._global_path: Optional[Path] = None

        # ===== Timer =====
        self.create_timer(1.0 / max(1e-3, publish_hz), self._on_timer)

        self.get_logger().info(
            f"LocalPathPublisher: global='{self.global_path_topic}', odom='{self.odom_topic}', "
            f"local='{self.local_path_topic}', size={self.local_path_size}, frame='{self.frame_id}', "
            f"hz={publish_hz}"
        )

    # ===== Callbacks =====
    def _odom_cb(self, msg: Odometry):
        self._x = float(msg.pose.pose.position.x)
        self._y = float(msg.pose.pose.position.y)
        if not self._have_odom:
            self._have_odom = True

    def _global_path_cb(self, msg: Path):
        self._global_path = msg
        if not self._have_path:
            self._have_path = True
            self.get_logger().info(f"Global path received: poses={len(msg.poses)}")

    # ===== Main loop =====
    def _on_timer(self):
        if not (self._have_odom and self._have_path and self._global_path and self._global_path.poses):
            return

        poses = self._global_path.poses
        n = len(poses)
        if n == 0:
            return

        # (5) 현재 위치에 가장 가까운 웨이포인트 탐색
        # 최근 인덱스가 있으면 주변만 서치(성능↑), 없으면 전체
        start_i = 0
        end_i = n
        if self._last_idx is not None:
            win = max(20, self.local_path_size * 2)   # 탐색 윈도우
            start_i = max(0, self._last_idx - win)
            end_i = min(n, self._last_idx + win)

        min_dist = float('inf')
        current_idx = -1
        x, y = self._x, self._y

        for i in range(start_i, end_i):
            px = poses[i].pose.position.x
            py = poses[i].pose.position.y
            d = (px - x) * (px - x) + (py - y) * (py - y)  # sqrt 생략(비교만)
            if d < min_dist:
                min_dist = d
                current_idx = i

        if current_idx < 0:
            return
        self._last_idx = current_idx

        # (6) current_idx부터 local_path_size 개수만큼 슬라이스 (끝 예외 처리)
        s = current_idx
        e = min(n, current_idx + self.local_path_size)

        local_path = Path()
        local_path.header.stamp = self.get_clock().now().to_msg()
        local_path.header.frame_id = self.frame_id

        # Path 조각 복사 (PoseStamped 새로 생성하여 헤더 프레임 일관 유지)
        # orientation/position은 그대로 복사
        for i in range(s, e):
            src: PoseStamped = poses[i]
            dst = PoseStamped()
            dst.header.stamp = local_path.header.stamp
            # 출력 경로의 frame_id를 강제로 통일 (필요시 src.header.frame_id 사용 가능)
            dst.header.frame_id = self.frame_id
            dst.pose = src.pose
            local_path.poses.append(dst)

        # (7) Publish
        self.local_pub.publish(local_path)
        # self.get_logger().info(f"publish local_path: [{s}..{e}) / {n} (idx={current_idx})")

    def destroy_node(self):
        try:
            # 퍼블리셔/서브스크립션은 rclpy가 정리
            pass
        finally:
            super().destroy_node()


def main(args: Optional[list] = None):
    rclpy.init(args=args)
    node = LocalPathPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
