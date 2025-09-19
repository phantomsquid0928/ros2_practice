#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
dijkstra_path_pub_rviz (ROS2 / rclpy)
- RViz에서 클릭한 시작/도착 포즈로 MGeo 그래프 최단경로(Dijkstra) 생성
- 결과를 nav_msgs/Path로 /global_path 퍼블리시

Params:
  mgeo_path   : str = "<this_file>/lib/mgeo_data/R_KR_PG_K-City"
  frame_id    : str = "map"         # mgeo_pub과 동일 좌표계 라벨 권장
  publish_hz  : float = 10.0        # Path 재퍼블리시 주기
  latch       : bool  = True        # TRANSIENT_LOCAL (RViz 신규 구독자도 즉시 수신)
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
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped

# --- MGeo import (현재 파일 기준 상대 경로) ---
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


class DijkstraPathPubRViz(Node):
    def __init__(self):
        super().__init__('dijkstra_path_pub')

        # ----- Parameters -----
        self.declare_parameter(
            'mgeo_path',
            os.path.normpath(os.path.join(_CURRENT_DIR, 'lib/mgeo_data/R_KR_PG_K-City'))
        )
        self.declare_parameter('frame_id',   'map')
        self.declare_parameter('publish_hz', 10.0)
        self.declare_parameter('latch', True)

        mgeo_path  = self.get_parameter('mgeo_path').value
        self.frame_id = self.get_parameter('frame_id').value
        publish_hz = float(self.get_parameter('publish_hz').value)
        latch = bool(self.get_parameter('latch').value)

        # ----- QoS -----
        qos_path = QoSProfile(
            depth=1,
            history=QoSHistoryPolicy.KEEP_LAST,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=(QoSDurabilityPolicy.TRANSIENT_LOCAL if latch else QoSDurabilityPolicy.VOLATILE),
        )
        qos_sub = QoSProfile(
            depth=10,
            history=QoSHistoryPolicy.KEEP_LAST,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE,
        )

        # ----- Publisher -----
        self.pub = self.create_publisher(Path, '/global_path', qos_path)

        # ----- Subscribers (RViz) -----
        self.create_subscription(PoseStamped, '/move_base_simple/goal', self.goal_callback, qos_sub)
        self.create_subscription(PoseWithCovarianceStamped, '/initialpose', self.init_callback, qos_sub)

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

        # ----- Precompute node XY for nearest search -----
        self.node_ids: List[str] = list(self.nodes.keys())
        self.node_xy: np.ndarray = np.zeros((len(self.node_ids), 2), dtype=np.float64)
        for i, nid in enumerate(self.node_ids):
            n = self.nodes[nid]
            # n.point: numpy [x,y,z] (보통)
            try:
                p = getattr(n, 'point', None)
                if p is not None:
                    self.node_xy[i, 0] = float(p[0])
                    self.node_xy[i, 1] = float(p[1])
                else:
                    # 폴백
                    if hasattr(n, 'x') and hasattr(n, 'y'):
                        self.node_xy[i, 0] = float(n.x)
                        self.node_xy[i, 1] = float(n.y)
            except Exception:
                pass

        # ----- Planner -----
        self.planner = Dijkstra(self.nodes, self.links)

        # ----- State -----
        self.has_init = False
        self.has_goal = False
        self.start_node_id: Optional[str] = None
        self.end_node_id: Optional[str] = None

        # ----- Path buffer & timer -----
        self.path_msg: Path = Path()
        self.path_msg.header.frame_id = self.frame_id
        period = 1.0 / max(1e-3, publish_hz)
        self.create_timer(period, self._on_timer)

        self.get_logger().info("Waiting for /initialpose and /move_base_simple/goal ...")

    # ------- Callbacks -------
    def init_callback(self, msg: PoseWithCovarianceStamped):
        x = float(msg.pose.pose.position.x)
        y = float(msg.pose.pose.position.y)
        nid = self._nearest_node_id(x, y)
        if nid is None:
            self.get_logger().warn("No nearest node found for initial pose.")
            return
        self.start_node_id = nid
        self.has_init = True
        self.get_logger().info(f"Initial pose → start_node={nid} @ ({x:.2f},{y:.2f})")
        self._try_plan_and_update()

    def goal_callback(self, msg: PoseStamped):
        x = float(msg.pose.position.x)
        y = float(msg.pose.position.y)
        nid = self._nearest_node_id(x, y)
        if nid is None:
            self.get_logger().warn("No nearest node found for goal pose.")
            return
        self.end_node_id = nid
        self.has_goal = True
        self.get_logger().info(f"Goal pose → end_node={nid} @ ({x:.2f},{y:.2f})")
        self._try_plan_and_update()

    # ------- Core -------
    def _nearest_node_id(self, x: float, y: float) -> Optional[str]:
        if self.node_xy.shape[0] == 0:
            return None
        d2 = (self.node_xy[:, 0] - x) ** 2 + (self.node_xy[:, 1] - y) ** 2
        i = int(np.argmin(d2))
        return self.node_ids[i] if np.isfinite(d2[i]) else None

    def _try_plan_and_update(self):
        if not (self.has_init and self.has_goal):
            return
        ok, result = self.planner.find_shortest_path(self.start_node_id, self.end_node_id)
        if not ok or not result['point_path']:
            self.get_logger().error("Dijkstra failed or empty path.")
            # 빈 Path 유지
            self.path_msg = Path()
            self.path_msg.header.frame_id = self.frame_id
            return

        self.path_msg = self._points_to_path(result['point_path'])
        self.get_logger().info(
            f"Planned: nodes={len(result['node_path'])}, links={len(result['link_path'])}, points={len(result['point_path'])}"
        )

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
        # 최신 타임스탬프로 재퍼블리시
        stamp = self.get_clock().now().to_msg()
        self.path_msg.header.stamp = stamp
        for ps in self.path_msg.poses:
            ps.header.stamp = stamp
        self.pub.publish(self.path_msg)


def main():
    rclpy.init()
    node = DijkstraPathPubRViz()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
