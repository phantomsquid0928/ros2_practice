#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
dijkstra_path_pub (ROS2 / rclpy)
- MGeo JSON을 읽어 노드/링크 그래프 구성
- 시작 노드 idx → 종료 노드 idx 최단 경로(Dijkstra)
- 링크 포인트들을 이어 nav_msgs/Path로 /global_path 퍼블리시

Params (ros2):
  mgeo_path   : str = "<this_file>/lib/mgeo_data/R_KR_PG_K-City"
  start_node  : str = "A119BS010184"
  end_node    : str = "A119BS010148"
  frame_id    : str = "map"      # mgeo_pub과 동일 좌표계 라벨 권장
  publish_hz  : float = 10.0
  latch       : bool  = True     # TRANSIENT_LOCAL (신규 구독자도 즉시 수신)
"""

import os
import math
import copy
from typing import Dict, Tuple, Optional, List

import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile,
    QoSHistoryPolicy,
    QoSReliabilityPolicy,
    QoSDurabilityPolicy,
)

from nav_msgs.msg import Path
from geometry_msgs.msg import PoseStamped

# --- MGeo import (현재 파일 기준 상대 경로 추가) ---
_CURRENT_DIR = os.path.dirname(os.path.realpath(__file__))
import sys
sys.path.append(_CURRENT_DIR)
from lib.mgeo.class_defs import MGeo  # noqa: E402


# ---------- helpers ----------
def _link_length_m(link) -> float:
    """링크 포인트들로 길이(m) 계산 (robust)"""
    pts = getattr(link, 'points', None)
    if pts is None:
        for attr in ('point_list', 'shape_points', 'shape', 'geom', 'geometry'):
            if hasattr(link, attr):
                pts = getattr(link, attr)
                break
    if pts is None:
        return float('inf')

    # numpy ndarray (N,3) 우선 시도
    try:
        arr = np.asarray(list(pts))
        if arr.ndim == 2 and arr.shape[1] >= 2 and arr.shape[0] >= 2:
            diffs = arr[1:, :2] - arr[:-1, :2]
            return float(np.linalg.norm(diffs, axis=1).sum())
    except Exception:
        pass

    # 폴백: 순회
    prev = None
    total = 0.0
    for p in pts:
        try:
            if hasattr(p, '__iter__'):
                x, y = float(p[0]), float(p[1])
            elif hasattr(p, 'x') and hasattr(p, 'y'):
                x, y = float(p.x), float(p.y)
            elif hasattr(p, 'point'):
                x, y = float(p.point[0]), float(p.point[1])
            else:
                continue
            if prev is not None:
                total += math.hypot(x - prev[0], y - prev[1])
            prev = (x, y)
        except Exception:
            continue
    return total if total > 0 else float('inf')


class Dijkstra:
    def __init__(self, nodes, links):
        # nodes, links: dict[str, Node/Link]
        self.nodes = nodes
        self.links = links
        self.weight: Dict[str, Dict[str, float]] = self._build_weight_matrix()

    def _build_weight_matrix(self) -> Dict[str, Dict[str, float]]:
        node_ids = list(self.nodes.keys())
        weight: Dict[str, Dict[str, float]] = {i: {j: float('inf') for j in node_ids} for i in node_ids}
        for i in node_ids:
            weight[i][i] = 0.0

        for from_id, from_node in self.nodes.items():
            for to_node in from_node.get_to_nodes():
                link, cost = self._shortest_link_to(from_node, to_node)
                weight[from_id][to_node.idx] = cost
        return weight

    def _shortest_link_to(self, from_node, to_node) -> Tuple[Optional[object], float]:
        best_link = None
        best_cost = float('inf')

        to_links = []
        if hasattr(from_node, 'get_to_links'):
            to_links = list(from_node.get_to_links())
        elif hasattr(from_node, 'to_links'):
            to_links = list(from_node.to_links)

        for link in to_links:
            try:
                dest = link.get_to_node() if hasattr(link, 'get_to_node') else getattr(link, 'to_node', None)
                if dest is None or dest.idx != to_node.idx:
                    continue
            except Exception:
                continue
            cost = _link_length_m(link)
            if cost < best_cost:
                best_cost = cost
                best_link = link

        return best_link, best_cost

    def find_shortest_path(self, start_node_idx: str, end_node_idx: str):
        node_ids = list(self.nodes.keys())
        if start_node_idx not in self.nodes or end_node_idx not in self.nodes:
            return False, {'node_path': [], 'link_path': [], 'point_path': []}

        visited = {nid: False for nid in node_ids}
        prev_of = {nid: start_node_idx for nid in node_ids}
        dist = copy.deepcopy(self.weight[start_node_idx])
        visited[start_node_idx] = True

        for _ in range(len(node_ids) - 1):
            cur = None
            cur_val = float('inf')
            for nid in node_ids:
                if not visited[nid] and dist[nid] < cur_val:
                    cur, cur_val = nid, dist[nid]
            if cur is None:
                break
            visited[cur] = True

            for nid in node_ids:
                if visited[nid]:
                    continue
                cand = dist[cur] + self.weight[cur][nid]
                if cand < dist[nid]:
                    dist[nid] = cand
                    prev_of[nid] = cur

        if not visited[end_node_idx] and dist[end_node_idx] == float('inf'):
            return False, {'node_path': [], 'link_path': [], 'point_path': []}

        node_path: List[str] = [end_node_idx]
        t = end_node_idx
        while t != start_node_idx:
            t = prev_of[t]
            node_path.append(t)
        node_path.reverse()

        link_path: List[str] = []
        for i in range(len(node_path) - 1):
            f_id, t_id = node_path[i], node_path[i + 1]
            f_node, t_node = self.nodes[f_id], self.nodes[t_id]
            best_link, _ = self._shortest_link_to(f_node, t_node)
            if best_link is not None:
                link_path.append(best_link.idx)

        if not link_path:
            return False, {'node_path': node_path, 'link_path': [], 'point_path': []}

        point_path: List[List[float]] = []
        for lid in link_path:
            link = self.links[lid]
            pts = getattr(link, 'points', None)
            if pts is None:
                continue
            arr = np.asarray(list(pts))
            if arr.ndim == 2 and arr.shape[1] >= 2:
                for p in arr:
                    point_path.append([float(p[0]), float(p[1]), 0.0])
            else:
                for p in pts:
                    try:
                        if hasattr(p, '__iter__'):
                            x, y = float(p[0]), float(p[1])
                        elif hasattr(p, 'x') and hasattr(p, 'y'):
                            x, y = float(p.x), float(p.y)
                        elif hasattr(p, 'point'):
                            x, y = float(p.point[0]), float(p.point[1])
                        else:
                            continue
                        point_path.append([x, y, 0.0])
                    except Exception:
                        continue

        return True, {'node_path': node_path, 'link_path': link_path, 'point_path': point_path}


class DijkstraPathPub(Node):
    def __init__(self):
        super().__init__('dijkstra_path_pub')

        # ----- Parameters -----
        self.declare_parameter(
            'mgeo_path',
            os.path.normpath(os.path.join(_CURRENT_DIR, 'lib/mgeo_data/R_KR_PG_K-City'))
        )
        self.declare_parameter('start_node', 'A119BS010184')
        self.declare_parameter('end_node',   'A119BS010148')
        self.declare_parameter('frame_id',   'map')
        self.declare_parameter('publish_hz', 10.0)
        self.declare_parameter('latch', True)

        mgeo_path  = self.get_parameter('mgeo_path').value
        start_node = self.get_parameter('start_node').value
        end_node   = self.get_parameter('end_node').value
        self.frame_id = self.get_parameter('frame_id').value
        publish_hz = float(self.get_parameter('publish_hz').value)
        latch = bool(self.get_parameter('latch').value)

        # ----- QoS -----
        qos = QoSProfile(
            depth=1,
            history=QoSHistoryPolicy.KEEP_LAST,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=(QoSDurabilityPolicy.TRANSIENT_LOCAL if latch else QoSDurabilityPolicy.VOLATILE),
        )
        self.pub = self.create_publisher(Path, '/global_path', qos)

        # ----- Load MGeo -----
        if not os.path.isdir(mgeo_path):
            self.get_logger().error(f"MGeo path not found: {mgeo_path}")
            raise FileNotFoundError(mgeo_path)

        self.get_logger().info(f"Loading MGeo from: {mgeo_path}")
        mgeo_map = MGeo.create_instance_from_json(mgeo_path)
        node_set = mgeo_map.node_set
        link_set = mgeo_map.link_set
        self.nodes = node_set.nodes  # dict[str, Node]
        self.links = link_set.lines  # dict[str, Link]
        self.get_logger().info(f"#nodes={len(self.nodes)}  #links={len(self.links)}")

        # ----- Plan once -----
        self.planner = Dijkstra(self.nodes, self.links)
        ok, result = self.planner.find_shortest_path(start_node, end_node)
        if not ok or not result['point_path']:
            self.get_logger().error("Dijkstra failed or empty path.")
            self.path_msg = Path()
            self.path_msg.header.frame_id = self.frame_id
        else:
            self.path_msg = self._points_to_path(result['point_path'])
            self.get_logger().info(
                f"Dijkstra OK: nodes={len(result['node_path'])}, links={len(result['link_path'])}, points={len(result['point_path'])}"
            )

        # ----- Timer publish -----
        period = 1.0 / max(1e-3, publish_hz)
        self.create_timer(period, self._on_timer)

    def _points_to_path(self, pts_xyz: List[List[float]]) -> Path:
        msg = Path()
        msg.header.frame_id = self.frame_id
        stamp = self.get_clock().now().to_msg()
        msg.header.stamp = stamp
        for x, y, z in pts_xyz:
            ps = PoseStamped()
            ps.header.frame_id = self.frame_id
            ps.header.stamp = stamp
            ps.pose.position.x = float(x)
            ps.pose.position.y = float(y)
            ps.pose.position.z = float(z)
            ps.pose.orientation.w = 1.0
            msg.poses.append(ps)
        return msg

    def _on_timer(self):
        stamp = self.get_clock().now().to_msg()
        self.path_msg.header.stamp = stamp
        for ps in self.path_msg.poses:
            ps.header.stamp = stamp
        self.pub.publish(self.path_msg)


def main():
    rclpy.init()
    node = DijkstraPathPub()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
