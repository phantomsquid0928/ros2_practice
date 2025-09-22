
#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import math
import copy
from typing import Dict, Tuple, List, Iterable, Optional

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy

from std_msgs.msg import Header
from geometry_msgs.msg import PoseStamped, PoseWithCovarianceStamped, Pose
from sensor_msgs.msg import NavSatFix, Imu
from nav_msgs.msg import Path

# --- MGeo import ---
current_path = os.path.dirname(os.path.realpath(__file__))
sys.path.append(current_path)  # lib/ 포함 경로
from lib.mgeo.class_defs import MGeo  # 환경에 맞게 유지


# --------- 유틸 ---------
def get_xyz(obj) -> Tuple[float, float, float]:
    """MGeo 포인트/노드/링크 점에서 (x,y,z) 튜플 안전 추출"""
    if isinstance(obj, (list, tuple)) and len(obj) >= 3:
        return float(obj[0]), float(obj[1]), float(obj[2])
    x = getattr(obj, 'x', 0.0)
    y = getattr(obj, 'y', 0.0)
    z = getattr(obj, 'z', 0.0)
    return float(x), float(y), float(z)


def polyline_length(points: Iterable) -> float:
    """링크 폴리라인 길이(유클리드 합)"""
    pts = [get_xyz(p) for p in points] if points else []
    if len(pts) < 2:
        return 0.0
    total = 0.0
    for i in range(1, len(pts)):
        x0, y0, z0 = pts[i - 1]
        x1, y1, z1 = pts[i]
        dx, dy, dz = x1 - x0, y1 - y0, z1 - z0
        total += math.sqrt(dx * dx + dy * dy + dz * dz)
    return float(total)


def yaw_from_two_points(p0: Tuple[float, float, float], p1: Tuple[float, float, float]) -> float:
    return math.atan2(p1[1] - p0[1], p1[0] - p0[0])


def quat_from_yaw(yaw: float) -> Tuple[float, float, float, float]:
    """Z-축 yaw만 있는 평면 회전 → 쿼터니언(x=0,y=0, z=?, w=?)"""
    half = 0.5 * yaw
    return (0.0, 0.0, math.sin(half), math.cos(half))


# --------- Dijkstra ---------
class Dijkstra:
    """
    nodes: Dict[node_id, node_obj]  (node_obj.point 등)
    links: Dict[link_id, link_obj]  (link_obj.from_node, to_node, points 등)
    """

    def __init__(self, nodes: Dict, links: Dict):
        self.nodes = nodes
        self.links = links
        # 인접 행렬(딕셔너리) 형태로 가중치 구성: weight[u][v] = 거리
        self.weight: Dict[int, Dict[int, float]] = self._build_weight_from_links()

    def _build_weight_from_links(self) -> Dict[int, Dict[int, float]]:
        node_ids = list(self.nodes.keys())
        weight: Dict[int, Dict[int, float]] = {nid: {tid: float('inf') for tid in node_ids} for nid in node_ids}
        for nid in node_ids:
            weight[nid][nid] = 0.0

        # 링크들을 훑어서 from_node → to_node 간 최단(길이 최소) 링크의 길이를 가중치로 등록
        for link in self.links.values():
            try:
                frm = link.from_node.idx if hasattr(link, 'from_node') else link.get_from_node().idx
                to = link.to_node.idx if hasattr(link, 'to_node') else link.get_to_node().idx
            except Exception:
                continue
            length = polyline_length(getattr(link, 'points', None) or getattr(link, 'point_list', None))
            if length <= 0:
                continue
            # 동일 방향에 여러 링크가 있으면 최소값 유지
            if length < weight[frm][to]:
                weight[frm][to] = length
        return weight

    def _nearest_node_id(self, x: float, y: float) -> int:
        """좌표 (x,y)에 가장 가까운 노드 ID 반환"""
        best_id = None
        best_d2 = float('inf')
        for nid, node in self.nodes.items():
            nx, ny, nz = get_xyz(getattr(node, 'point', None) or getattr(node, 'pt', None) or node)
            d2 = (nx - x) ** 2 + (ny - y) ** 2
            if d2 < best_d2:
                best_d2 = d2
                best_id = nid
        return best_id

    def nearest_node_from_pose(self, pose: Pose) -> int:
        return self._nearest_node_id(pose.position.x, pose.position.y)

    def shortest_path(self, start_id: int, goal_id: int) -> Tuple[bool, Dict]:
        """표준 Dijkstra → node_path, link_path, point_path 생성"""
        node_ids = list(self.nodes.keys())

        # 초기화
        visited: Dict[int, bool] = {nid: False for nid in node_ids}
        prev: Dict[int, int] = {nid: start_id for nid in node_ids}
        dist: Dict[int, float] = copy.deepcopy(self.weight[start_id])
        visited[start_id] = True

        # 본체
        for _ in range(len(node_ids) - 1):
            # 아직 방문 안 한 노드 중 dist 최소 선택
            cur = None
            cur_val = float('inf')
            for nid in node_ids:
                if not visited[nid] and dist[nid] < cur_val:
                    cur_val = dist[nid]
                    cur = nid
            if cur is None:
                break
            visited[cur] = True

            # 릴랙세이션
            for nid in node_ids:
                if not visited[nid]:
                    cand = dist[cur] + self.weight[cur][nid]
                    if cand < dist[nid]:
                        dist[nid] = cand
                        prev[nid] = cur

        # 경로 복원
        node_path: List[int] = []
        track = goal_id
        node_path.append(track)
        while track != start_id:
            track = prev[track]
            node_path.append(track)
        node_path.reverse()

        # node_path → link_path
        link_path: List[int] = []
        for i in range(len(node_path) - 1):
            frm = node_path[i]
            to = node_path[i + 1]
            # frm→to 사이의 최단 링크를 찾는다
            best_link_id = None
            best_len = float('inf')
            for link_id, link in self.links.items():
                try:
                    lfrm = link.from_node.idx if hasattr(link, 'from_node') else link.get_from_node().idx
                    lto = link.to_node.idx if hasattr(link, 'to_node') else link.get_to_node().idx
                except Exception:
                    continue
                if lfrm == frm and lto == to:
                    L = polyline_length(getattr(link, 'points', None) or getattr(link, 'point_list', None))
                    if L < best_len:
                        best_len = L
                        best_link_id = link_id
            if best_link_id is not None:
                link_path.append(best_link_id)

        if len(link_path) == 0:
            return False, {'node_path': node_path, 'link_path': link_path, 'point_path': []}

        # link_path → point_path
        point_path: List[Tuple[float, float, float]] = []
        for lid in link_path:
            link = self.links[lid]
            pts = getattr(link, 'points', None) or getattr(link, 'point_list', None) or []
            for p in pts:
                point_path.append(get_xyz(p))

        return True, {'node_path': node_path, 'link_path': link_path, 'point_path': point_path}


# --------- ROS2 노드 ---------
class MGeoDijkstraNode(Node):
    def __init__(self):
        super().__init__('mgeo_dijkstra')

        # ---- 파라미터 ----
        self.declare_parameter('mgeo_path', os.path.normpath(os.path.join(current_path, 'lib/mgeo_data/R_KR_PG_K-City')))
        self.declare_parameter('frame_id', 'map')
        self.declare_parameter('rate_hz', 5.0)
        self.declare_parameter('reliability', 'best_effort')  # best_effort | reliable
        self.declare_parameter('depth', 10)
        # RViz2 토픽 (필요시 변경)
        self.declare_parameter('initialpose_topic', '/initialpose')  # PoseWithCovarianceStamped (RViz2 2D Pose Estimate) :contentReference[oaicite:4]{index=4}
        self.declare_parameter('goalpose_topic', '/goal_pose')        # PoseStamped (RViz2 Goal Pose) :contentReference[oaicite:5]{index=5}

        mgeo_path = self.get_parameter('mgeo_path').value
        self.frame_id = self.get_parameter('frame_id').value
        rate_hz = float(self.get_parameter('rate_hz').value)
        reliability = self.get_parameter('reliability').value
        depth = int(self.get_parameter('depth').value)
        initialpose_topic = self.get_parameter('initialpose_topic').value
        goalpose_topic = self.get_parameter('goalpose_topic').value

        # QoS
        qos = QoSProfile(depth=depth)
        qos.reliability = (QoSReliabilityPolicy.RELIABLE
                           if str(reliability).lower() == 'reliable'
                           else QoSReliabilityPolicy.BEST_EFFORT)
        qos.durability = QoSDurabilityPolicy.VOLATILE

        # 퍼블리셔
        self.path_pub = self.create_publisher(Path, '/global_path', qos)  # nav_msgs/Path :contentReference[oaicite:6]{index=6}

        # 구독자 (시작/도착)
        self.create_subscription(PoseWithCovarianceStamped, initialpose_topic, self._on_initialpose, qos)
        self.create_subscription(PoseStamped, goalpose_topic, self._on_goalpose, qos)

        # 센서(옵션)
        self.create_subscription(NavSatFix, '/gps/fix', self._on_gps, qos)
        self.create_subscription(Imu, '/imu/data', self._on_imu, qos)

        # MGeo 로드
        self.get_logger().info(f'[MGeo] loading: {mgeo_path}')
        mp = MGeo.create_instance_from_json(mgeo_path)
        self.nodes: Dict = mp.node_set.nodes
        self.links: Dict = mp.link_set.lines
        self.get_logger().info(f'[MGeo] #nodes={len(self.nodes)} | #links={len(self.links)}')

        # 플래너
        self.planner = Dijkstra(self.nodes, self.links)

        # 상태
        self._start_pose: Optional[Pose] = None
        self._goal_pose: Optional[Pose] = None
        self._last_path: Optional[Path] = None

        # 타이머: 경로 주기 퍼블리시
        self.timer = self.create_timer(1.0 / max(rate_hz, 0.1), self._on_timer)

    # -------- 센서 콜백(옵션) --------
    def _on_gps(self, msg: NavSatFix):
        # 여기서는 로깅만. 나중에 robot_localization/navsat_transform로 융합 권장. :contentReference[oaicite:7]{index=7}
        # self.get_logger().debug(f'GPS: {msg.latitude:.6f}, {msg.longitude:.6f}, {msg.altitude:.2f}')
        pass

    def _on_imu(self, msg: Imu):
        # self.get_logger().debug(f'IMU recv t={self.get_clock().now().nanoseconds}')
        pass

    # -------- 시작/목표 콜백 --------
    def _on_initialpose(self, msg: PoseWithCovarianceStamped):
        self._start_pose = msg.pose.pose
        self.get_logger().info('[start] initialpose received')

        self._try_plan()

    def _on_goalpose(self, msg: PoseStamped):
        self._goal_pose = msg.pose
        self.get_logger().info('[goal] goal_pose received')

        self._try_plan()

    # -------- 경로계획 --------
    def _try_plan(self):
        if self._start_pose is None or self._goal_pose is None:
            return

        # 시작/목표에 가장 가까운 MGeo 노드 찾기
        s_id = self.planner.nearest_node_from_pose(self._start_pose)
        g_id = self.planner.nearest_node_from_pose(self._goal_pose)
        if s_id is None or g_id is None:
            self.get_logger().warn('nearest node not found')
            return

        ok, out = self.planner.shortest_path(s_id, g_id)
        if not ok:
            self.get_logger().warn('Dijkstra failed: empty link_path')
            return

        # Path 메시지 작성 (프레임: map) :contentReference[oaicite:8]{index=8}
        path = Path()
        path.header = Header()
        path.header.frame_id = self.frame_id
        path.header.stamp = self.get_clock().now().to_msg()

        pts = out['point_path']
        for i, p in enumerate(pts):
            ps = PoseStamped()
            ps.header = Header()
            ps.header.frame_id = self.frame_id
            ps.header.stamp = path.header.stamp
            ps.pose.position.x = float(p[0])
            ps.pose.position.y = float(p[1])
            ps.pose.position.z = float(p[2]) if len(p) > 2 else 0.0

            # 방향(orientation) 간단 설정: 다음 점 기준 yaw
            if i + 1 < len(pts):
                yaw = yaw_from_two_points(p, pts[i + 1])
            else:
                yaw = yaw_from_two_points(pts[max(i - 1, 0)], p) if i > 0 else 0.0
            qx, qy, qz, qw = quat_from_yaw(yaw)
            ps.pose.orientation.x = qx
            ps.pose.orientation.y = qy
            ps.pose.orientation.z = qz
            ps.pose.orientation.w = qw

            path.poses.append(ps)

        self._last_path = path
        self.get_logger().info(f'Global path computed: {len(path.poses)} poses (nodes={len(out["node_path"])}, links={len(out["link_path"])})')

    # -------- 주기 퍼블리시 --------
    def _on_timer(self):
        if self._last_path is not None:
            # 최신 스탬프로 갱신
            self._last_path.header.stamp = self.get_clock().now().to_msg()
            for ps in self._last_path.poses:
                ps.header.stamp = self._last_path.header.stamp
            self.path_pub.publish(self._last_path)


def main():
    rclpy.init()
    node = MGeoDijkstraNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
