#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os, json
from typing import Iterable, List, Tuple

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy
from std_msgs.msg import Header
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2 as pc2

from ament_index_python.packages import get_package_share_directory

# (선택) 패키지 설치 후 공유 경로를 쓰고 싶다면 아래 주석 해제해서 사용하세요.
# from ament_index_python.packages import get_package_share_directory

# --- MGeo import ---
# current_path = os.path.dirname(os.path.realpath(__file__))
# # sys.path.append(current_path)
# from myproject.lib.mgeo.class_defs import MGeo  # 환경에 맞게 유지

share_dir = get_package_share_directory('myproject')   # …/install/share/myproject


try:
    import numpy as np
except Exception:
    np = None  # 옵션

def as_xyz(p) -> Tuple[float, float, float]:
    """리스트/튜플/ndarray/딕셔너리/객체 속성까지 모두 안전하게 (x,y,z) 추출."""
    # list/tuple/ndarray
    if isinstance(p, (list, tuple)) or (np is not None and isinstance(p, np.ndarray)):
        if len(p) >= 3:
            return float(p[0]), float(p[1]), float(p[2])
        if len(p) == 2:
            return float(p[0]), float(p[1]), 0.0
    # dict
    if isinstance(p, dict):
        x = p.get('x') or p.get('X')
        y = p.get('y') or p.get('Y')
        z = p.get('z') if 'z' in p else (p.get('Z') if 'Z' in p else 0.0)
        if x is not None and y is not None:
            return float(x), float(y), float(z)
    # object attrs
    if hasattr(p, 'x') and hasattr(p, 'y'):
        z = getattr(p, 'z', 0.0)
        return float(p.x), float(p.y), float(z)
    return 0.0, 0.0, 0.0

class MGeoJsonPointCloud(Node):
    def __init__(self):
        super().__init__('mgeo_json_pointcloud_pub')

        # 파라미터
        self.declare_parameter('mgeo_path', os.path.join(share_dir, 'mgeo_data', 'R_KR_PG_K-City') )
        # self.declare_parameter('fyy, '')  # 예: /.../mgeo_data/R_KR_PG_KATRI
        self.declare_parameter('frame_id', 'map')
        self.declare_parameter('rate_hz', 1.0)
        self.declare_parameter('reliability', 'best_effort')  # reliable|best_effort
        self.declare_parameter('depth', 5)

        mgeo_path   = self.get_parameter('mgeo_path').value
        self.frame  = self.get_parameter('frame_id').value
        rate_hz     = float(self.get_parameter('rate_hz').value)
        reliability = str(self.get_parameter('reliability').value).lower()
        depth       = int(self.get_parameter('depth').value)

        if not mgeo_path:
            raise RuntimeError("param 'mgeo_path'를 mgeo_data/<MAP> 폴더로 지정하세요.")

        qos = QoSProfile(depth=depth)
        qos.reliability = (QoSReliabilityPolicy.RELIABLE
                           if reliability == 'reliable'
                           else QoSReliabilityPolicy.BEST_EFFORT)
        qos.durability = QoSDurabilityPolicy.VOLATILE

        self.pub_links = self.create_publisher(PointCloud2, 'mgeo/links', qos)
        self.pub_nodes = self.create_publisher(PointCloud2, 'mgeo/nodes', qos)

        # JSON 로드
        node_file = os.path.join(mgeo_path, 'node_set.json')
        link_file = os.path.join(mgeo_path, 'link_set.json')
        self.get_logger().info(f"[MGeo] reading:\n  {node_file}\n  {link_file}")

        with open(node_file, 'r', encoding='utf-8') as f:
            raw_nodes = json.load(f)
        with open(link_file, 'r', encoding='utf-8') as f:
            raw_links = json.load(f)

        # 루트가 리스트가 아닐 수도 있으니 보수적으로
        if isinstance(raw_nodes, dict):
            raw_nodes = raw_nodes.get('nodes') or raw_nodes.get('data') or raw_nodes.get('node_set') or []
        if isinstance(raw_links, dict):
            raw_links = raw_links.get('links') or raw_links.get('data') or raw_links.get('link_set') or []

        # 노드 포인트 추출
        node_pts: List[Tuple[float, float, float]] = []
        for n in raw_nodes:
            p = n.get('point') if isinstance(n, dict) else None
            if p is None and isinstance(n, dict):
                # 혹시 다른 키를 쓰는 변종 보호
                p = n.get('pt') or n.get('center')
            if p is None:
                continue
            node_pts.append(as_xyz(p))

        # 링크 포인트 추출
        link_pts: List[Tuple[float, float, float]] = []
        for L in raw_links:
            pts = None
            if isinstance(L, dict):
                # 표준: points = [[x,y,z], ...]
                pts = L.get('points')
                # 혹시 다른 키를 쓰는 경우 (보호)
                if pts is None:
                    pts = L.get('point_list') or L.get('center_points') or L.get('geometry')
            if pts is None:
                continue

            # NumPy/리스트 모두 순회 가능하게
            try:
                iterable = pts.tolist() if (np is not None and hasattr(pts, 'dtype')) else pts
            except Exception:
                iterable = pts

            for p in iterable:
                link_pts.append(as_xyz(p))

        self.get_logger().info(f"[MGeo] #nodes={len(node_pts)} | #link points={len(link_pts)}")

        # 샘플 로깅(0만 나오는지 확인)
        self._debug_samples(node_pts, link_pts)

        # 미리 메시지 생성 (stamp는 타이머에서 새로 찍음)
        self.msg_nodes = pc2.create_cloud_xyz32(Header(frame_id=self.frame), node_pts)
        self.msg_links = pc2.create_cloud_xyz32(Header(frame_id=self.frame), link_pts)

        # 타이머 퍼블리시
        self.create_timer(1.0 / max(0.1, rate_hz), self._on_timer)

    def _hdr(self):
        h = Header()
        h.stamp = self.get_clock().now().to_msg()
        h.frame_id = self.frame
        return h

    def _on_timer(self):
        self.msg_nodes.header = self._hdr()
        self.msg_links.header = self._hdr()
        self.pub_nodes.publish(self.msg_nodes)
        self.pub_links.publish(self.msg_links)

    def _debug_samples(self, node_pts, link_pts, k=5):
        ns = ', '.join(f"({x:.2f},{y:.2f},{z:.2f})" for x,y,z in node_pts[:k])
        ls = ', '.join(f"({x:.2f},{y:.2f},{z:.2f})" for x,y,z in link_pts[:k])
        self.get_logger().info(f"[debug] node samples: {ns if ns else '(none)'}")
        self.get_logger().info(f"[debug] link samples: {ls if ls else '(none)'}")

def main():
    rclpy.init()
    n = MGeoJsonPointCloud()
    try:
        rclpy.spin(n)
    except KeyboardInterrupt:
        pass
    finally:
        n.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
