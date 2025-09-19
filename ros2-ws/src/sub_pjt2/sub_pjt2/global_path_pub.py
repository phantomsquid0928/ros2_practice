#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
global_path_pub (ROS2 / rclpy)
- TXT 파일로 저장된 경로(x y [z])를 읽어 nav_msgs/Path로 퍼블리시
- (추가) UTM → MAP 좌표로 쓰기 위해 east/north 오프셋을 '빼는' 기능 제공

Parameters
----------
file : str = ""                 # 절대/상대 경로 파일 지정(우선)
pkg_name : str = "sub_pjt2"     # 아래 방식 사용 시: 패키지 share/<path_dir>/<path_name>.txt
path_name : str = "kcity"
path_dir : str = "path"
frame_id : str = "map"
publish_hz : float = 10.0
latch : bool = True             # TRANSIENT_LOCAL(래치 유사) 퍼블리시

# === 오프셋 관련 ===
use_map_offset : bool = True    # 오프셋 적용 스위치
east_offset_override : float = 0.0
north_offset_override: float = 0.0
auto_anchor : bool = False      # override가 없을 때, 파일의 '첫 점'을 원점(오프셋)으로 사용
"""

import os
from typing import Optional, Tuple, List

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


_EPS = 1e-6


class GlobalPathPub(Node):
    def __init__(self):
        super().__init__('global_path_pub')

        # ===== Parameters =====
        self.declare_parameter('file', '')
        self.declare_parameter('pkg_name', 'sub_pjt2')
        self.declare_parameter('path_name', 'kcity')
        self.declare_parameter('path_dir', 'path')
        self.declare_parameter('frame_id', 'map')
        self.declare_parameter('publish_hz', 10.0)
        self.declare_parameter('latch', True)

        # offset params
        self.declare_parameter('use_map_offset', True)
        self.declare_parameter('east_offset_override', 0.0)
        self.declare_parameter('north_offset_override', 0.0)
        self.declare_parameter('auto_anchor', False)

        file_param: str = self.get_parameter('file').value
        pkg_name: str = self.get_parameter('pkg_name').value
        path_name: str = self.get_parameter('path_name').value
        path_dir: str = self.get_parameter('path_dir').value
        self.frame_id: str = self.get_parameter('frame_id').value
        publish_hz: float = float(self.get_parameter('publish_hz').value)
        latch: bool = bool(self.get_parameter('latch').value)

        # offset flags/values
        self.use_map_offset: bool = bool(self.get_parameter('use_map_offset').value)
        self.east_off_override: float = float(self.get_parameter('east_offset_override').value)
        self.north_off_override: float = float(self.get_parameter('north_offset_override').value)
        self.auto_anchor: bool = bool(self.get_parameter('auto_anchor').value)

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

        # ===== Load file → Path (with optional offset subtraction) =====
        poses_raw = self._load_txt_points(in_path)  # List[(x,y,z)]
        self.path_msg = self._points_to_path(poses_raw, self.frame_id)

        # 로그용: 오프셋 출처/적용 여부 표시
        applied, source, east_off, north_off = self._last_offset_info
        self.get_logger().info(
            f"[global_path_pub] loaded poses={len(self.path_msg.poses)} from '{in_path}', frame='{self.frame_id}', "
            f"hz={publish_hz}, latch={latch} | use_map_offset={self.use_map_offset} | "
            f"offset_applied={applied} source={source} "
            f"offset(east,north)=({east_off:.3f},{north_off:.3f})"
        )

        # ===== Timer publish =====
        period = 1.0 / max(1e-3, publish_hz)
        self.create_timer(period, self._on_timer)

    # ---- helpers ----
    def _load_txt_points(self, filepath: str) -> List[Tuple[float, float, float]]:
        """TXT 파일에서 (x, y, z) 점 목록을 읽어온다. (z 없으면 0.0)"""
        points = []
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
                points.append((x, y, z))
        if not points:
            self.get_logger().error("[global_path_pub] no valid points loaded from file.")
        return points

    def _decide_offset(self, points: List[Tuple[float, float, float]]) -> Tuple[bool, str, float, float]:
        """
        오프셋 결정: override 우선, 없으면 auto_anchor(첫 점) 사용, 둘 다 없으면 미적용.
        return: (applied, source, east_off, north_off)
        """
        if not self.use_map_offset:
            return False, 'disabled', 0.0, 0.0

        # 1) override 우선
        if abs(self.east_off_override) > _EPS or abs(self.north_off_override) > _EPS:
            return True, 'override', self.east_off_override, self.north_off_override

        # 2) auto_anchor: 파일의 첫 점을 원점(오프셋)으로
        if self.auto_anchor and points:
            e0, n0, _ = points[0]
            return True, 'auto_anchor', float(e0), float(n0)

        # 3) 둘 다 없으면 미적용
        return False, 'none', 0.0, 0.0

    def _points_to_path(self, points: List[Tuple[float, float, float]], frame_id: str) -> Path:
        """
        점 목록을 Path로 변환. 필요 시 (east_off, north_off)를 '빼서' MAP 기준으로 맞춤.
        """
        applied, source, east_off, north_off = self._decide_offset(points)
        self._last_offset_info = (applied, source, east_off, north_off)  # 로그용 저장

        msg = Path()
        msg.header.frame_id = frame_id
        msg.header.stamp = self.get_clock().now().to_msg()

        for (x, y, z) in points:
            if applied:
                x_out = x - east_off
                y_out = y - north_off
            else:
                x_out = x
                y_out = y

            ps = PoseStamped()
            ps.header.frame_id = frame_id
            ps.header.stamp = msg.header.stamp
            ps.pose.position.x = x_out
            ps.pose.position.y = y_out
            ps.pose.position.z = z
            ps.pose.orientation.w = 1.0  # 방향 미지정 → 단위 쿼터니언
            msg.poses.append(ps)

        return msg

    def _on_timer(self):
        # 타임스탬프만 갱신해서 재퍼블리시 (TRANSIENT_LOCAL로도 late-join 보장)
        self.path_msg.header.stamp = self.get_clock().now().to_msg()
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
