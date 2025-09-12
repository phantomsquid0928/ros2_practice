#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
MGeo -> PointCloud2 (ROS2 rclpy, robust)
- MGeo JSON을 읽어 Link/Node를 PointCloud2(XYZ32)로 퍼블리시
- 좌표 추출 실패 방어(None 스킵), 빈 리스트 방어
- NumPy 배열(node.point: (3,), link.points: (N,3)) 안전 처리
"""

import os
import sys
import math
from typing import Iterable, Tuple, List, Optional
from collections.abc import Mapping

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy

from std_msgs.msg import Header
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2  # create_cloud_xyz32

# --- NumPy (있으면 사용, 없으면 graceful degrade) ---
try:
    import numpy as np
except Exception:
    np = None

# --- MGeo 라이브러리 로드 (패키지 내부 lib/ 경로 추가) ---
current_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(current_path)
from lib.mgeo.class_defs import MGeo  # noqa: E402


def _xyz_of(p) -> Optional[Tuple[float, float, float]]:
    """
    MGeo 포인트 객체에서 (x, y, z)를 안전하게 추출.
    실패하면 None 반환 (호출측에서 스킵).
    """
    if p is None:
        return None

    # ---- numpy.ndarray: (3,) / (N,3) 등 ----
    if (np is not None) and isinstance(p, np.ndarray):
        try:
            # 1D/2D 모두 flat으로 앞 3개만 취함
            if p.size >= 3:
                x, y, z = map(float, p.flat[:3])
                if all(math.isfinite(v) for v in (x, y, z)):
                    return (x, y, z)
        except Exception:
            pass
        return None

    # ---- dict / 매핑 ----
    if isinstance(p, Mapping):
        for keys in (('x', 'y', 'z'), ('X', 'Y', 'Z'), ('utm_x', 'utm_y', 'utm_z')):
            if all(k in p and p[k] is not None for k in keys):
                try:
                    x = float(p[keys[0]]); y = float(p[keys[1]]); z = float(p[keys[2]])
                    if all(math.isfinite(v) for v in (x, y, z)):
                        return (x, y, z)
                except Exception:
                    pass
        # 중첩 포인터 방어
        for subkey in ('point', 'position', 'pos'):
            if subkey in p and p[subkey] is not None:
                return _xyz_of(p[subkey])
        return None

    # ---- 객체 속성 ----
    if hasattr(p, 'x') and hasattr(p, 'y') and hasattr(p, 'z'):
        try:
            x = float(p.x); y = float(p.y); z = float(p.z)
            if all(math.isfinite(v) for v in (x, y, z)):
                return (x, y, z)
        except Exception:
            pass

    # ---- node.point 같은 중첩 ----
    if hasattr(p, 'point') and getattr(p, 'point') is not None:
        return _xyz_of(getattr(p, 'point'))

    # ---- list/tuple ----
    if isinstance(p, (list, tuple)) and len(p) >= 3:
        try:
            x = float(p[0]); y = float(p[1]); z = float(p[2])
            if all(math.isfinite(v) for v in (x, y, z)):
                return (x, y, z)
        except Exception:
            pass

    return None


class MGeoPC2Publisher(Node):
    def __init__(self):
        super().__init__('mgeo_pub')

        # ---------- Parameters ----------
        self.declare_parameter(
            'mgeo_path',
            os.path.normpath(os.path.join(current_path, 'lib/mgeo_data/R_KR_PG_K-City'))
        )
        self.declare_parameter('frame_id', 'map')
        self.declare_parameter('link_topic', 'link')
        self.declare_parameter('node_topic', 'node')
        self.declare_parameter('publish_rate_hz', 1.0)

        mgeo_path = self.get_parameter('mgeo_path').value
        self.frame_id = self.get_parameter('frame_id').value
        link_topic = self.get_parameter('link_topic').value
        node_topic = self.get_parameter('node_topic').value
        rate_hz = float(self.get_parameter('publish_rate_hz').value)

        # ---------- QoS ----------
        qos = QoSProfile(
            depth=1,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE,
        )

        # ---------- Publishers ----------
        self.link_pub = self.create_publisher(PointCloud2, link_topic, qos)
        self.node_pub = self.create_publisher(PointCloud2, node_topic, qos)

        # ---------- (1) MGeo 로드 ----------
        if not os.path.isdir(mgeo_path):
            self.get_logger().error(f"MGeo path not found: {mgeo_path}")
            raise FileNotFoundError(mgeo_path)

        self.get_logger().info(f"Loading MGeo from: {mgeo_path}")
        mgeo_map = MGeo.create_instance_from_json(mgeo_path)

        node_set = mgeo_map.node_set
        link_set = mgeo_map.link_set

        raw_nodes = getattr(node_set, 'nodes', None)
        raw_links = getattr(link_set, 'lines', None)
        self.nodes = list(raw_nodes.values()) if isinstance(raw_nodes, dict) else list(raw_nodes or [])
        self.links = list(raw_links.values()) if isinstance(raw_links, dict) else list(raw_links or [])

        self.get_logger().info(f"# of nodes: {len(self.nodes)}  |  # of links: {len(self.links)}")

        # ---------- (2/3) 포인트 수집 ----------
        self.link_points_xyz: List[Tuple[float, float, float]] = self._collect_link_points(self.links)
        self.node_points_xyz: List[Tuple[float, float, float]] = self._collect_node_points(self.nodes)

        self.get_logger().info(
            f"Collected points — link: {len(self.link_points_xyz)}, node: {len(self.node_points_xyz)}"
        )
        self._log_bbox("link", self.link_points_xyz)
        self._log_bbox("node", self.node_points_xyz)

        # (디버그: 샘플 속성/길이—NumPy 진리값 오류 방지)
        if self.nodes:
            n0 = self.nodes[0]
            self.get_logger().info(f"[dbg] node0 type={type(n0)} attrs={[a for a in dir(n0) if not a.startswith('_')][:30]}")
            p0 = getattr(n0, 'point', None)
            if p0 is not None:
                try:
                    p0len = p0.shape[0] if (np is not None and isinstance(p0, np.ndarray) and p0.ndim >= 1) else (len(p0) if hasattr(p0, '__len__') else 'N/A')
                except Exception:
                    p0len = 'N/A'
                self.get_logger().info(f"[dbg] node0.point type={type(p0)} len={p0len}")
        if self.links:
            l0 = self.links[0]
            pts = getattr(l0, 'points', None)
            try:
                if (np is not None) and isinstance(pts, np.ndarray):
                    length = pts.shape[0]
                else:
                    length = len(pts) if pts is not None else 0
            except Exception:
                length = 'N/A'
            self.get_logger().info(f"[dbg] link0.points type={type(pts)} len={length}")

        # ---------- (4) Publish 주기 ----------
        period = 1.0 / max(0.1, rate_hz)
        self.timer = self.create_timer(period, self._on_timer)

    # ------ Helpers ------
    def _collect_link_points(self, links: Iterable) -> List[Tuple[float, float, float]]:
        xyz_list: List[Tuple[float, float, float]] = []
        for link in links:
            # MORAI MGeo 표준: 'points' (대개 np.ndarray (N,3))
            pts = None
            for attr in ('points', 'point_list', 'shape_points', 'shape', 'geom', 'geometry', 'centerline'):
                if hasattr(link, attr):
                    pts = getattr(link, attr)
                    if pts is not None:
                        break
            if pts is None:
                continue

            # numpy 배열이면 행 단위 순회
            if (np is not None) and isinstance(pts, np.ndarray):
                # 보통 (N,3)
                for row in pts:
                    xyz = _xyz_of(row)
                    if xyz is not None:
                        xyz_list.append(xyz)
                continue

            # dict 또는 일반 시퀀스
            pts_iter = pts.values() if isinstance(pts, dict) else pts
            for p in pts_iter:
                xyz = _xyz_of(p)
                if xyz is not None:
                    xyz_list.append(xyz)
        return xyz_list

    def _collect_node_points(self, nodes: Iterable) -> List[Tuple[float, float, float]]:
        xyz_list: List[Tuple[float, float, float]] = []
        for node in nodes:
            # ✨ NumPy 배열을 or로 평가하지 말 것!
            base = getattr(node, 'point', None)
            if base is None:
                base = node
            xyz = _xyz_of(base)
            if xyz is not None:
                xyz_list.append(xyz)
        return xyz_list

    def _log_bbox(self, name: str, xyz_list: List[Tuple[float, float, float]]):
        if not xyz_list:
            self.get_logger().warn(f"{name}: no points collected")
            return
        xs, ys, zs = zip(*xyz_list)
        self.get_logger().info(
            f"{name} bbox: x[{min(xs):.2f},{max(xs):.2f}] "
            f"y[{min(ys):.2f},{max(ys):.2f}] z[{min(zs):.2f},{max(zs):.2f}] "
            f"count={len(xyz_list)}"
        )

    # ------ Timer: Publish ------
    def _on_timer(self):
        header = Header()
        header.stamp = self.get_clock().now().to_msg()
        header.frame_id = self.frame_id

        link_pts = self.link_points_xyz or []
        node_pts = self.node_points_xyz or []

        pc2_link = point_cloud2.create_cloud_xyz32(header, link_pts)
        pc2_node = point_cloud2.create_cloud_xyz32(header, node_pts)

        self.link_pub.publish(pc2_link)
        self.node_pub.publish(pc2_node)


def main():
    rclpy.init()
    node = MGeoPC2Publisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
