#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
pure_pursuit (ROS2 / rclpy)
- /local_path(nav_msgs/Path), /odom(nav_msgs/Odometry) → MORAI CtrlCmd 퍼블리시
- 좌표계: 입력 Path/odom 프레임이 서로 일치해야 합니다(보통 map 또는 utm)
- 제어: 횡방향(조향각) = Pure Pursuit, 종방향 = 등속(longlCmdType=2)

Parameters
----------
local_path_topic : str = "/local_path"
odom_topic       : str = "/odom"
ctrl_topic       : str = "/ctrl_cmd"
vehicle_length   : float = 1.0      # 자전거 모델 휠베이스 L
lfd              : float = 1.0      # 전방주시거리 (look-forward distance)
target_velocity  : float = 20.0     # m/s
publish_hz       : float = 30.0
"""

import math
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy

from nav_msgs.msg import Path, Odometry
from geometry_msgs.msg import Point
from morai_msgs.msg import CtrlCmd  # ROS2 MORAI 패키지

def yaw_from_quaternion(x, y, z, w) -> float:
    """Z-Y-X(Euler) 중 Yaw만 추출."""
    # yaw = atan2(2(wz + xy), 1 - 2(y^2 + z^2))
    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    return math.atan2(siny_cosp, cosy_cosp)

class PurePursuit(Node):
    def __init__(self):
        super().__init__('pure_pursuit')

        # ----- Parameters -----
        self.declare_parameter('local_path_topic', '/local_path')
        self.declare_parameter('odom_topic', '/odom')
        self.declare_parameter('ctrl_topic', '/ctrl_cmd')
        self.declare_parameter('vehicle_length', 1.0)
        self.declare_parameter('lfd', 1.0)
        self.declare_parameter('target_velocity', 20.0)
        self.declare_parameter('publish_hz', 30.0)

        self.local_path_topic = self.get_parameter('local_path_topic').value
        self.odom_topic = self.get_parameter('odom_topic').value
        self.ctrl_topic = self.get_parameter('ctrl_topic').value
        self.vehicle_length = float(self.get_parameter('vehicle_length').value)
        self.lfd = float(self.get_parameter('lfd').value)
        self.target_velocity = float(self.get_parameter('target_velocity').value)
        publish_hz = float(self.get_parameter('publish_hz').value)

        # ----- QoS -----
        qos_sub = QoSProfile(
            depth=10,
            history=QoSHistoryPolicy.KEEP_LAST,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE,
        )
        qos_pub = QoSProfile(
            depth=1,
            history=QoSHistoryPolicy.KEEP_LAST,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE,
        )

        # ----- Pub/Sub -----
        self.sub_path = self.create_subscription(Path, self.local_path_topic, self.path_callback, qos_sub)
        self.sub_odom = self.create_subscription(Odometry, self.odom_topic, self.odom_callback, qos_sub)
        self.pub_cmd = self.create_publisher(CtrlCmd, self.ctrl_topic, qos_pub)

        # ----- State -----
        self.is_path = False
        self.is_odom = False
        self.path_msg = Path()
        self.vehicle_yaw = 0.0
        self.current_position = Point()

        # CtrlCmd 준비
        self.cmd = CtrlCmd()
        # longlCmdType(ROS1 스타일)와 longl_cmd_type(ROS2 스타일) 모두 대응
        if hasattr(self.cmd, 'longlCmdType'):
            setattr(self.cmd, 'longlCmdType', 2)
        elif hasattr(self.cmd, 'longl_cmd_type'):
            setattr(self.cmd, 'longl_cmd_type', 2)

        if hasattr(self.cmd, 'gear'):
            self.cmd.gear = 4  # Drive
        if hasattr(self.cmd, 'ctrl_mode'):
            self.cmd.ctrl_mode = 2  # 필요 빌드만: 1=accel/brake, 2=velocity 등

        # Timer 루프
        period = 1.0 / max(1e-3, publish_hz)
        self.create_timer(period, self.on_timer)

        self.get_logger().info(
            f"[pure_pursuit] subs: {self.local_path_topic}, {self.odom_topic} | pub: {self.ctrl_topic} | "
            f"L={self.vehicle_length}, LFD={self.lfd}, V={self.target_velocity} m/s"
        )

    # ====================== Callbacks ======================
    def path_callback(self, msg: Path):
        self.path_msg = msg
        self.is_path = True

    def odom_callback(self, msg: Odometry):
        self.is_odom = True
        # 자세 → yaw
        q = msg.pose.pose.orientation
        self.vehicle_yaw = yaw_from_quaternion(q.x, q.y, q.z, q.w)
        # 위치
        p = msg.pose.pose.position
        self.current_position.x = float(p.x)
        self.current_position.y = float(p.y)
        self.current_position.z = float(p.z)

    # ====================== Control Loop ======================
    def on_timer(self):
        if not (self.is_path and self.is_odom):
            return

        ok, steering = self.calc_pure_pursuit()
        # 종/횡 방향 명령 구성
        try:
            self.cmd.steering = float(steering if ok else 0.0)
        except AttributeError:
            # 일부 MORAI 버전은 steering 대신 steering_cmd 사용 가능성 → 필요 시 매핑
            setattr(self.cmd, 'steering', float(steering if ok else 0.0))

        try:
            self.cmd.velocity = float(self.target_velocity if ok else 0.0)
        except AttributeError:
            setattr(self.cmd, 'velocity', float(self.target_velocity if ok else 0.0))

        self.pub_cmd.publish(self.cmd)

    # ====================== Core Pure Pursuit ======================
    def calc_pure_pursuit(self):
        """
        - 전역 Path → 차량기준(local)으로 변환
        - x>0 이고 거리>=lfd 인 첫 점을 forward point로 선택
        - theta=atan2(y_local, x_local)
        - steering=atan2(2*L*sin(theta), lfd)
        반환: (found: bool, steering: float[rad])
        """
        poses = self.path_msg.poses
        if not poses:
            self.get_logger().warn("Path empty.")
            return (False, 0.0)

        # 차량 pose → 동차변환행렬 (vehicle→world)
        x = self.current_position.x
        y = self.current_position.y
        yaw = self.vehicle_yaw
        c, s = math.cos(yaw), math.sin(yaw)
        T_vw = np.array([
            [ c, -s, x],
            [ s,  c, y],
            [ 0., 0., 1.]
        ])
        # world→vehicle
        T_wv = np.linalg.inv(T_vw)

        # 전방점 탐색
        forward_local = None
        for ps in poses:
            gx = float(ps.pose.position.x)
            gy = float(ps.pose.position.y)
            pw = np.array([gx, gy, 1.0])
            pv = T_wv.dot(pw)                # [x_local, y_local, 1]
            lx, ly = pv[0], pv[1]
            if lx <= 0.0:
                continue
            dist = math.hypot(lx, ly)
            if dist >= self.lfd:
                forward_local = (lx, ly)
                break

        # 못 찾으면 마지막 점(가능하면 x>0) 사용
        if forward_local is None:
            for ps in reversed(poses):
                gx = float(ps.pose.position.x)
                gy = float(ps.pose.position.y)
                pv = T_wv.dot(np.array([gx, gy, 1.0]))
                if pv[0] > 0.0:
                    forward_local = (pv[0], pv[1])
                    break

        if forward_local is None:
            self.get_logger().warn("No forward point found.")
            return (False, 0.0)

        lx, ly = forward_local
        theta = math.atan2(ly, lx)
        L = self.vehicle_length
        lfd = max(1e-3, self.lfd)
        steering = math.atan2(2.0 * L * math.sin(theta), lfd)

        # (선택) 스티어 제한이 필요하면 파라미터화 가능
        return (True, steering)


def main():
    rclpy.init()
    node = PurePursuit()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
