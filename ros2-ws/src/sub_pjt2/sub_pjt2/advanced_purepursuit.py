#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
advanced_pure_pursuit_ros2 (rclpy)
- Lateral: Pure Pursuit with *speed-proportional* Look-Ahead Distance (LFD)
- Longitudinal: PID (throttle/brake), CtrlCmd.longlCmdType = 1
- Optional: curvature-based speed planning from /global_path

Inputs
  /local_path   : nav_msgs/Path            # lateral tracking (preferred if available)
  /global_path  : nav_msgs/Path            # used for curvature-based speed planning
  /odom         : nav_msgs/Odometry        # pose(yaw) & position
  /Ego_topic    : morai_msgs/EgoVehicleStatus  # current speed etc.

Output
  /ctrl_cmd     : morai_msgs/CtrlCmd       # steering, accel, brake

Notes
- Frames: path and odom must share the same world frame (map/utm). This node does not use TF.
- Units: PID runs in km/h to match common MORAI demos. Pure Pursuit math is all in meters/radians.
- Variable LFD: lfd = clamp(min_lfd, max_lfd, lfd_gain * v_mps).
"""

import math
import numpy as np

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy

from nav_msgs.msg import Path, Odometry
from geometry_msgs.msg import Point
from morai_msgs.msg import CtrlCmd, EgoVehicleStatus


# -------------------- helpers --------------------
def yaw_from_quaternion(x: float, y: float, z: float, w: float) -> float:
    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    return math.atan2(siny_cosp, cosy_cosp)


def clamp(v: float, lo: float, hi: float) -> float:
    return max(lo, min(hi, v))


# -------------------- PID (longitudinal) --------------------
class PIDControl:
    def __init__(self, p: float = 0.3, i: float = 0.00, d: float = 0.03, dt: float = 0.02, i_limit: float = 10.0):
        self.p_gain = float(p)
        self.i_gain = float(i)
        self.d_gain = float(d)
        self.dt = max(1e-3, float(dt))
        self.i_limit = float(i_limit)
        self.prev_error = 0.0
        self.i_term = 0.0

    def step(self, target_vel_kph: float, current_vel_kph: float) -> float:
        """Return + => accel, - => brake (unitless 0..1 after clamping). Inputs in km/h."""
        error = float(target_vel_kph - current_vel_kph)
        p = self.p_gain * error
        self.i_term += error * self.dt
        self.i_term = clamp(self.i_term, -self.i_limit, self.i_limit)
        i = self.i_gain * self.i_term
        d = self.d_gain * (error - self.prev_error) / self.dt
        self.prev_error = error
        return p + i + d


# -------------------- Curvature-based velocity planner --------------------
class VelocityPlanning:
    def __init__(self, car_max_speed_mps: float, road_friction_mu: float = 0.15):
        self.car_max_speed_mps = float(car_max_speed_mps)
        self.mu = float(road_friction_mu)
        self.g = 9.81  # m/s^2

    @staticmethod
    def _circle_fit_radius(xy: np.ndarray) -> float:
        """
        Least-squares circle fit. xy: (N,2) array of points.
        Solve A*[a,b,c]^T = rhs, with A=[-2x, -2y, 1], rhs=-(x^2 + y^2).
        Then r^2 = a^2 + b^2 + c.  (from (x-a)^2 + (y-b)^2 = r^2)
        """
        x = xy[:, 0]
        y = xy[:, 1]
        A = np.stack([-2.0 * x, -2.0 * y, np.ones_like(x)], axis=1)
        rhs = -(x * x + y * y)
        try:
            sol, *_ = np.linalg.lstsq(A, rhs, rcond=None)
            a, b, c = sol
            r2 = a * a + b * b + c
            r2 = max(1e-6, float(r2))
            return math.sqrt(r2)
        except Exception:
            return float('inf')

    def curved_base_velocity(self, global_path: Path, half_window: int = 50) -> list:
        n = len(global_path.poses)
        if n == 0:
            return []
        out = []
        # Start with max speed for the first segment without enough history
        for i in range(0, min(half_window, n)):
            out.append(self.car_max_speed_mps)
        # Main body
        for i in range(half_window, max(half_window, n - half_window)):
            pts = []
            for k in range(i - half_window, i + half_window):
                px = global_path.poses[k].pose.position.x
                py = global_path.poses[k].pose.position.y
                pts.append((px, py))
            pts_arr = np.asarray(pts, dtype=float)
            r = self._circle_fit_radius(pts_arr)
            v_max = math.sqrt(max(0.0, self.mu * self.g * r))
            v_max = min(v_max, self.car_max_speed_mps)
            out.append(v_max)
        # Tail: ramp down to stop
        tail_slow = min(10, max(0, n - len(out)))
        for _ in range(n - len(out) - tail_slow):
            out.append(self.car_max_speed_mps)
        for _ in range(tail_slow):
            out.append(0.0)
        # Ensure length matches path
        if len(out) < n:
            out += [0.0] * (n - len(out))
        elif len(out) > n:
            out = out[:n]
        return out


# -------------------- Main Node --------------------
class AdvancedPurePursuitROS2(Node):
    def __init__(self):
        super().__init__('advanced_pure_pursuit_ros2')

        # ---- Parameters ----
        self.declare_parameter('global_path_topic', '/global_path')
        self.declare_parameter('local_path_topic', '/local_path')
        self.declare_parameter('odom_topic', '/odom')
        self.declare_parameter('ego_status_topic', '/Ego_topic')
        self.declare_parameter('ctrl_topic', '/ctrl_cmd')

        self.declare_parameter('vehicle_length', 2.6)     # wheelbase L [m]
        self.declare_parameter('lfd_min', 5.0)            # minimum LFD [m]
        self.declare_parameter('lfd_max', 30.0)           # maximum LFD [m]
        self.declare_parameter('lfd_gain', 0.78)          # LFD = clamp(min,max, gain * v_mps)
        self.declare_parameter('lfd_init', 8.0)           # initial LFD before speed arrives

        self.declare_parameter('target_vel_kph', 60.0)
        self.declare_parameter('publish_hz', 30.0)
        self.declare_parameter('max_steer_rad', 0.6)

        self.declare_parameter('pid_p', 0.3)
        self.declare_parameter('pid_i', 0.00)
        self.declare_parameter('pid_d', 0.03)
        self.declare_parameter('pid_dt', 0.02)
        self.declare_parameter('pid_i_limit', 10.0)

        self.declare_parameter('planner_half_window', 50)
        self.declare_parameter('planner_friction_mu', 0.15)

        # topics
        self.global_path_topic = self.get_parameter('global_path_topic').value
        self.local_path_topic = self.get_parameter('local_path_topic').value
        self.odom_topic = self.get_parameter('odom_topic').value
        self.ego_status_topic = self.get_parameter('ego_status_topic').value
        self.ctrl_topic = self.get_parameter('ctrl_topic').value

        # core params
        self.L = float(self.get_parameter('vehicle_length').value)
        self.lfd_min = float(self.get_parameter('lfd_min').value)
        self.lfd_max = float(self.get_parameter('lfd_max').value)
        self.lfd_gain = float(self.get_parameter('lfd_gain').value)
        self.lfd = float(self.get_parameter('lfd_init').value)

        self.target_vel_kph = float(self.get_parameter('target_vel_kph').value)
        publish_hz = float(self.get_parameter('publish_hz').value)
        self.max_steer = float(self.get_parameter('max_steer_rad').value)

        # PID params
        pid_p = float(self.get_parameter('pid_p').value)
        pid_i = float(self.get_parameter('pid_i').value)
        pid_d = float(self.get_parameter('pid_d').value)
        pid_dt = float(self.get_parameter('pid_dt').value)
        pid_i_limit = float(self.get_parameter('pid_i_limit').value)
        self.pid = PIDControl(pid_p, pid_i, pid_d, pid_dt, pid_i_limit)

        # planner params
        self.half_window = int(self.get_parameter('planner_half_window').value)
        mu = float(self.get_parameter('planner_friction_mu').value)
        self.vel_planner = VelocityPlanning(self.target_vel_kph / 3.6, mu)

        # ---- QoS ----
        qos_sub = QoSProfile(depth=50,
                              history=QoSHistoryPolicy.KEEP_LAST,
                              reliability=QoSReliabilityPolicy.RELIABLE,
                              durability=QoSDurabilityPolicy.VOLATILE)
        qos_pub = QoSProfile(depth=1,
                              history=QoSHistoryPolicy.KEEP_LAST,
                              reliability=QoSReliabilityPolicy.RELIABLE,
                              durability=QoSDurabilityPolicy.VOLATILE)

        # ---- Pub/Sub ----
        self.sub_global = self.create_subscription(Path, self.global_path_topic, self.global_path_cb, qos_sub)
        self.sub_local = self.create_subscription(Path, self.local_path_topic, self.path_cb, qos_sub)
        self.sub_odom = self.create_subscription(Odometry, self.odom_topic, self.odom_cb, qos_sub)
        self.sub_status = self.create_subscription(EgoVehicleStatus, self.ego_status_topic, self.status_cb, qos_sub)

        self.pub_cmd = self.create_publisher(CtrlCmd, self.ctrl_topic, qos_pub)

        # ---- State ----
        self.is_global = False
        self.is_path = False
        self.is_odom = False
        self.is_status = False

        self.global_path = Path()
        self.path_msg = Path()
        self.velocity_list_mps = []

        self.vehicle_yaw = 0.0
        self.vehicle_pos = Point()
        self.status_msg = EgoVehicleStatus()

        # prepare command message
        self.cmd = CtrlCmd()
        if hasattr(self.cmd, 'longlCmdType'):
            setattr(self.cmd, 'longlCmdType', 1)
        elif hasattr(self.cmd, 'longl_cmd_type'):
            setattr(self.cmd, 'longl_cmd_type', 1)

        # control loop timer
        period = 1.0 / max(1e-3, publish_hz)
        self.create_timer(period, self.loop)

        self.get_logger().info(
            f"[advanced_pure_pursuit_ros2] subs: {self.global_path_topic}, {self.local_path_topic}, {self.odom_topic}, {self.ego_status_topic} | "
            f"pub: {self.ctrl_topic} | L={self.L:.3f}, LFD(min/max)={self.lfd_min:.1f}/{self.lfd_max:.1f}, gain={self.lfd_gain:.2f}, Vtgt={self.target_vel_kph:.1f} km/h")

    # ---------- Callbacks ----------
    def global_path_cb(self, msg: Path):
        self.global_path = msg
        self.is_global = True
        try:
            self.velocity_list_mps = self.vel_planner.curved_base_velocity(self.global_path, self.half_window)
            self.get_logger().info(f"Speed plan ready: {len(self.velocity_list_mps)} points")
        except Exception as e:
            self.get_logger().warn(f"Speed planning failed: {e}")
            self.velocity_list_mps = [self.target_vel_kph / 3.6] * len(self.global_path.poses)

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

    # ---------- Control Loop ----------
    def loop(self):
        if not (self.is_odom and self.is_status and (self.is_path or self.is_global)):
            return

        # choose path: local preferred
        path = self.path_msg if self.is_path and len(self.path_msg.poses) > 0 else self.global_path
        if len(path.poses) == 0:
            return

        # (2) speed-proportional LFD
        v_mps = self.current_speed_mps(self.status_msg)
        self.lfd = clamp(self.lfd_gain * v_mps, self.lfd_min, self.lfd_max)
        # self.get_logger().debug(f"lfd={self.lfd:.2f} (v={v_mps:.2f} m/s)")

        # Lateral control: Pure Pursuit
        found, steer = self.pure_pursuit_steer(path)
        if not found:
            steer = 0.0
        steer = clamp(steer, -self.max_steer, self.max_steer)

        # Longitudinal target from speed plan (if available)
        tgt_kph = self.target_vel_kph
        if self.is_global and self.velocity_list_mps:
            idx = self.get_current_waypoint_index(self.vehicle_pos, self.global_path)
            if 0 <= idx < len(self.velocity_list_mps):
                tgt_kph = float(self.velocity_list_mps[idx]) * 3.6

        cur_kph = self.current_speed_kph(self.status_msg)
        out = self.pid.step(tgt_kph, cur_kph)
        accel = clamp(out, 0.0, 1.0)
        brake = clamp(-out, 0.0, 1.0)

        # Fill CtrlCmd (handle MORAI variants)
        try:
            self.cmd.steering = float(steer)
        except AttributeError:
            setattr(self.cmd, 'steering', float(steer))

        if hasattr(self.cmd, 'accel'):
            self.cmd.accel = float(accel)
        elif hasattr(self.cmd, 'acceleration'):
            self.cmd.acceleration = float(accel)

        if hasattr(self.cmd, 'brake'):
            self.cmd.brake = float(brake)
        elif hasattr(self.cmd, 'brake_cmd'):
            self.cmd.brake_cmd = float(brake)

        self.pub_cmd.publish(self.cmd)

    # ---------- Pure Pursuit Core ----------
    def pure_pursuit_steer(self, path: Path):
        poses = path.poses
        if not poses:
            self.get_logger().warn("Path empty.")
            return (False, 0.0)

        x = self.vehicle_pos.x
        y = self.vehicle_pos.y
        yaw = self.vehicle_yaw
        c, s = math.cos(yaw), math.sin(yaw)
        # vehicle->world transform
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

    # ---------- Utils ----------
    @staticmethod
    def current_speed_mps(status: EgoVehicleStatus) -> float:
        # Prefer velocity.x (m/s)
        try:
            return float(status.velocity.x)
        except Exception:
            pass
        if hasattr(status, 'speed'):
            sp = float(status.speed)
            return sp / 3.6 if sp > 60.0 else sp
        return 0.0

    @staticmethod
    def current_speed_kph(status: EgoVehicleStatus) -> float:
        try:
            return float(status.velocity.x) * 3.6
        except Exception:
            pass
        if hasattr(status, 'speed'):
            sp = float(status.speed)
            return sp if sp > 60.0 else sp * 3.6
        return 0.0

    @staticmethod
    def get_current_waypoint_index(pos: Point, path: Path) -> int:
        if not path.poses:
            return -1
        best = -1
        best_d2 = float('inf')
        px, py = float(pos.x), float(pos.y)
        for i, ps in enumerate(path.poses):
            dx = px - ps.pose.position.x
            dy = py - ps.pose.position.y
            d2 = dx * dx + dy * dy
            if d2 < best_d2:
                best_d2 = d2
                best = i
        return best


def main():
    rclpy.init()
    node = AdvancedPurePursuitROS2()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
