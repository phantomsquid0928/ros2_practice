#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
global_path_pub (ROS2 / rclpy)
- TXT 파일로 저장된 경로(x y [z])를 읽어 nav_msgs/Path로 퍼블리시

Parameters
----------
file : str = ""                # 절대경로/상대경로 파일 지정(우선)
pkg_name : str = "ssafy_2"     # 아래 방식 사용 시: 패키지 share/<path_dir>/<path_name>.txt
path_name : str = "kcity"
path_dir : str = "path"
frame_id : str = "map"
publish_hz : float = 10.0
latch : bool = True            # TRANSIENT_LOCAL(래치 유사) 퍼블리시
"""

import os
from typing import Optional

import rclpy
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile,
    QoSReliabilityPolicy,
    QoSDurabilityPolicy,
    QoSHistoryPolicy,
)

from nav_msgs.msg import Path
from geometry_msgs.msg import PoseStamped

try:
    from ament_index_python.packages import get_package_share_directory
except Exception:
    get_package_share_directory = None


class GlobalPathPub(Node):
    def __init__(self):
        super().__init__('global_path_pub')

        # ===== Parameters =====
        self.declare_parameter('file', '')
        self.declare_parameter('pkg_name', 'ssafy_2')
        self.declare_parameter('path_name', 'kcity')
        self.declare_parameter('path_dir', 'path')
        self.declare_parameter('frame_id', 'map')
        self.declare_parameter('publish_hz', 10.0)
        self.declare_parameter('latch', True)

        file_param: str = self.get_parameter('file').value
        pkg_name: str = self.get_parameter('pkg_name').value
        path_name: str = self.get_parameter('path_name').value
        path_dir: str = self.get_parameter('path_dir').value
        self.frame_id: str = self.get_parameter('frame_id').value
        publish_hz: float = float(self.get_parameter('publish_hz').value)
        latch: bool = bool(self.get_parameter('latch').value)

        # ===== Resolve input path =====
        if file_param:
            in_path = file_param
        else:
            # <share>/<path_dir>/<path_name>.txt
            if get_package_share_directory is not None:
                try:
                    share_dir = get_package_share_directory(pkg_name)
                except Exception as e:
                    self.get_logger().warn(f"[global_path_pub] get_package_share_directory failed: {e}")
                    share_dir = os.getcwd()
            else:
                share_dir = os.getcwd()
            in_path = os.path.join(share_dir, path_dir, f"{path_name}.txt")

        if not os.path.isfile(in_path):
            self.get_logger().error(f"[global_path_pub] file not found: {in_path}")
            raise FileNotFoundError(in_path)

        # ===== QoS (Path는 보통 Reliable; 전역경로는 late-join 보장 위해 TRANSIENT_LOCAL 권장) =====
        qos = QoSProfile(
            depth=1,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=(QoSDurabilityPolicy.TRANSIENT_LOCAL if latch else QoSDurabilityPolicy.VOLATILE),
            history=QoSHistoryPolicy.KEEP_LAST,
        )
        self.pub = self.create_publisher(Path, '/global_path', qos)

        # ===== Load file → Path =====
        self.path_msg = self._load_txt_to_path(in_path, self.frame_id)
        self.get_logger().info(
            f"[global_path_pub] loaded poses={len(self.path_msg.poses)} from '{in_path}', frame='{self.frame_id}', "
            f"hz={publish_hz}, latch={latch}"
        )

        # ===== Timer publish =====
        period = 1.0 / max(1e-3, publish_hz)
        self.create_timer(period, self._on_timer)

    # ---- helpers ----
    def _load_txt_to_path(self, filepath: str, frame_id: str) -> Path:
        msg = Path()
        msg.header.frame_id = frame_id
        msg.header.stamp = self.get_clock().now().to_msg()

        with open(filepath, 'r', encoding='utf-8') as f:
            for ln, line in enumerate(f, 1):
                s = line.strip()
                if not s or s.startswith('#'):
                    continue
                parts = s.split()  # 공백/탭 구분
                if len(parts) < 2:
                    self.get_logger().warn(f"[global_path_pub] skip line {ln}: need >=2 columns (x y [z])")
                    continue
                try:
                    x = float(parts[0])
                    y = float(parts[1])
                    z = float(parts[2]) if len(parts) >= 3 else 0.0
                except Exception as e:
                    self.get_logger().warn(f"[global_path_pub] parse fail line {ln}: {e} -> '{s}'")
                    continue

                ps = PoseStamped()
                ps.header.frame_id = frame_id
                ps.header.stamp = msg.header.stamp
                ps.pose.position.x = x
                ps.pose.position.y = y
                ps.pose.position.z = z
                ps.pose.orientation.w = 1.0  # 방향 미지정 → 단위 쿼터니언
                msg.poses.append(ps)

        if not msg.poses:
            self.get_logger().error("[global_path_pub] no valid points loaded from file.")
        return msg

    def _on_timer(self):
        # 타임스탬프만 갱신해서 재퍼블리시 (TRANSIENT_LOCAL로도 late-join 보장)
        self.path_msg.header.stamp = self.get_clock().now().to_msg()
        # 각 포즈의 stamp도 최신으로(선택)
        for ps in self.path_msg.poses:
            ps.header.stamp = self.path_msg.header.stamp
        self.pub.publish(self.path_msg)


def main(args: Optional[list] = None):
    rclpy.init(args=args)
    node = GlobalPathPub()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
