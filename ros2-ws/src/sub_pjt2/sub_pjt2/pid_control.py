#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
pid_pure_pursuit (ROS2 / rclpy)
- Lateral: Pure Pursuit (steering)
- Longitudinal: PID (throttle/brake), CtrlCmd.longlCmdType = 1

Parameters
----------
local_path_topic : str = "/local_path"
odom_topic       : str = "/odom"
ego_status_topic : str = "/Ego_topic"
ctrl_topic       : str = "/ctrl_cmd"
vehicle_length   : float = 1.0      # wheelbase L
lfd              : float = 5.0      # look-forward distance (m)
target_vel_kph   : float = 60.0     # target speed (km/h)
publish_hz       : float = 30.0
max_steer_rad    : float = 0.6      # steering clamp [rad] (optional safety)
pid_p            : float = 0.3
pid_i            : float = 0.00
pid_d            : float = 0.03
pid_dt           : float = 0.02
"""

import math
import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy
)
from nav_msgs.msg import Path, Odometry
from geometry_msgs.msg import Point
from morai_msgs.msg import CtrlCmd, EgoVehicleStatus


def yaw_from_quaternion(x, y, z, w) -> float:
    """Extract yaw (Z) from quaternion."""
    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    return math.atan2(siny_cosp, cosy_cosp)


class PIDControl:
    def __init__(self, p=0.3, i=0.00, d=0.03, dt=0.02):
        self.p_gain = float(p)
        self.i_gain = float(i)
        self.d_gain = float(d)
        self.dt = max(1e-3, float(dt))
        self.prev_error = 0.0
        self.i_term = 0.0

    def step(self, target_vel, current_vel):
        """
        target_vel, current_vel: km/h
        returns: control output (positive -> accel, negative -> brake)
        """
        error = float(target_vel - current_vel)
        p = self.p_gain * error
        self.i_term += error * self.dt
        i = self.i_gain * self.i_term
        d = self.d_gain * (error - self.prev_error) / self.dt
        self.prev_error = error
        return p + i + d


class PidPurePursuit(Node):
    def __init__(self):
        super().__init__('pid_pure_pursuit')

        # --------- Parameters ----------
        self.declare_parameter('local_path_topic', '/local_path')
        self.declare_parameter('odom_topic', '/odom')
        self.declare_parameter('ego_status_topic', '/Ego_topic')
        self.declare_parameter('ctrl_topic', '/ctrl_cmd')

        self.declare_parameter('vehicle_length', 1.0)
        self.declare_parameter('lfd', 5.0)
        self.declare_parameter('target_vel_kph', 60.0)
        self.declare_parameter('publish_hz', 30.0)
        self.declare_parameter('max_steer_rad', 0.6)

        self.declare_parameter('pid_p', 0.3)
        self.declare_parameter('pid_i', 0.00)
        self.declare_parameter('pid_d', 0.03)
        self.declare_parameter('pid_dt', 0.02)

        self.local_path_topic = self.get_parameter('local_path_topic').value
        self.odom_topic = self.get_parameter('odom_topic').value
        self.ego_status_topic = self.get_parameter('ego_status_topic').value
        self.ctrl_topic = self.get_parameter('ctrl_topic').value

        self.L = float(self.get_parameter('vehicle_length').value)
        self.lfd = float(self.get_parameter('lfd').value)
        self.target_vel_kph = float(self.get_parameter('target_vel_kph').value)
        publish_hz = float(self.get_parameter('publish_hz').value)
        self.max_steer = float(self.get_parameter('max_steer_rad').value)

        pid_p = float(self.get_parameter('pid_p').value)
        pid_i = float(self.get_parameter('pid_i').value)
        pid_d = float(self.get_parameter('pid_d').value)
        pid_dt = float(self.get_parameter('pid_dt').value)
        self.pid = PIDControl(pid_p, pid_i, pid_d, pid_dt)

        # --------- QoS ----------
        qos_sub = QoSProfile(
            depth=20,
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

        # --------- Pub/Sub ----------
        self.sub_path = self.create_subscription(Path, self.local_path_topic, self.path_cb, qos_sub)
        self.sub_odom = self.create_subscription(Odometry, self.odom_topic, self.odom_cb, qos_sub)
        self.sub_status = self.create_subscription(EgoVehicleStatus, self.ego_status_topic, self.status_cb, qos_sub)

        self.pub_cmd = self.create_publisher(CtrlCmd, self.ctrl_topic, qos_pub)

        # --------- State ----------
        self.is_path = False
        self.is_odom = False
        self.is_status = False

        self.path_msg = Path()
        self.vehicle_yaw = 0.0
        self.vehicle_pos = Point()
        self.status_msg = EgoVehicleStatus()

        self.cmd = CtrlCmd()
        # longlCmdType / longl_cmd_type 호환성 처리
        if hasattr(self.cmd, 'longlCmdType'):
            setattr(self.cmd, 'longlCmdType', 1)
        elif hasattr(self.cmd, 'longl_cmd_type'):
            setattr(self.cmd, 'longl_cmd_type', 1)

        # 타이머 루프
        period = 1.0 / max(1e-3, publish_hz)
        self.create_timer(period, self.loop)

        self.get_logger().info(
            f"[pid_pure_pursuit] subs: {self.local_path_topic}, {self.odom_topic}, {self.ego_status_topic} | "
            f"pub: {self.ctrl_topic} | L={self.L}, LFD={self.lfd}, Vtgt={self.target_vel_kph} km/h"
        )

    # ================== Callbacks ==================
    def path_cb(self, msg: Path):
        self.path_msg = msg
        self.is_path = True

    def odom_cb(self, msg: Odometry):
        self.is_odom = True
        q = msg.pose.pose.orientation
        self.vehicle_yaw = yaw_from_quaternion(q.x, q.y, q.z, q.w)
        p = msg.pose.pose.position
        self.vehicle_pos.x = float(p.x)
        self.vehicle_pos.y = float(p.y)
        self.vehicle_pos.z = float(p.z)

    def status_cb(self, msg: EgoVehicleStatus):
        self.status_msg = msg
        self.is_status = True

    # ================== Control Loop ==================
    def loop(self):
        if not (self.is_path and self.is_odom and self.is_status):
            return

        found, steer = self.pure_pursuit_steer()
        if not found:
            steer = 0.0

        # Clamp steering for safety
        steer = max(-self.max_steer, min(self.max_steer, steer))

        # Compute speed (km/h) from Ego status
        cur_kph = self.current_speed_kph(self.status_msg)

        # PID longitudinal control (output: + -> accel, - -> brake)
        out = self.pid.step(self.target_vel_kph, cur_kph)

        accel = max(0.0, min(1.0, out))
        brake = max(0.0, min(1.0, -out))

        # Fill CtrlCmd (steering, accel, brake)
        try:
            self.cmd.steering = float(steer)
        except AttributeError:
            setattr(self.cmd, 'steering', float(steer))

        # MORAI CtrlCmd에선 accel/brake 이름이 버전에 따라 다를 수 있어 두 가지 모두 시도
        if hasattr(self.cmd, 'accel'):
            self.cmd.accel = float(accel)
        elif hasattr(self.cmd, 'acceleration'):
            self.cmd.acceleration = float(accel)

        if hasattr(self.cmd, 'brake'):
            self.cmd.brake = float(brake)
        elif hasattr(self.cmd, 'brake_cmd'):
            self.cmd.brake_cmd = float(brake)

        self.pub_cmd.publish(self.cmd)

    # ================== Core Pure Pursuit ==================
    def pure_pursuit_steer(self):
        poses = self.path_msg.poses
        if not poses:
            self.get_logger().warn("Path empty.")
            return (False, 0.0)

        x = self.vehicle_pos.x
        y = self.vehicle_pos.y
        yaw = self.vehicle_yaw
        c, s = math.cos(yaw), math.sin(yaw)
        # vehicle->world
        T_vw = np.array([[c, -s, x],
                         [s,  c, y],
                         [0., 0., 1.]])
        # world->vehicle
        T_wv = np.linalg.inv(T_vw)

        forward_local = None
        for ps in poses:
            gx = float(ps.pose.position.x)
            gy = float(ps.pose.position.y)
            pv = T_wv.dot(np.array([gx, gy, 1.0]))
            lx, ly = pv[0], pv[1]
            if lx <= 0.0:
                continue
            dist = math.hypot(lx, ly)
            if dist >= self.lfd:
                forward_local = (lx, ly)
                break

        if forward_local is None:
            # fallback: 마지막으로라도 x>0인 점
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
        lfd = max(1e-3, self.lfd)
        steer = math.atan2(2.0 * self.L * math.sin(theta), lfd)
        return (True, steer)

    # ================== Utils ==================
    @staticmethod
    def current_speed_kph(status: EgoVehicleStatus) -> float:
        """
        MORAI EgoVehicleStatus: velocity(Vector3) 또는 speed 등 버전에 따라 상이할 수 있어 최대한 호환 처리.
        """
        # 우선 velocity.x (m/s) 사용
        try:
            return float(status.velocity.x) * 3.6
        except Exception:
            pass
        # speed 필드가 있을 경우(km/h 혹은 m/s)
        if hasattr(status, 'speed'):
            sp = float(status.speed)
            # 대략 100 이상 나오면 이미 km/h일 확률이 큼
            return sp if sp > 60.0 else sp * 3.6
        return 0.0


def main():
    rclpy.init()
    node = PidPurePursuit()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == "__main__":
    main()
