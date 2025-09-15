#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
acc_ros2 (rclpy)
- Advanced Pure Pursuit (variable LFD) for lateral control
- ACC (Adaptive Cruise Control) for longitudinal target velocity
- PID to convert target velocity to accel/brake (CtrlCmd.longlCmdType = 1)
- Optional curvature-based speed planning from /global_path

Inputs
  /local_path    : nav_msgs/Path
  /global_path   : nav_msgs/Path
  /odom          : nav_msgs/Odometry
  /Ego_topic     : morai_msgs/EgoVehicleStatus
  /Object_topic  : morai_msgs/ObjectStatusList

Output
  /ctrl_cmd      : morai_msgs/CtrlCmd

Notes
- Frames: path and odom (and object global positions) must share the same frame (map/utm).
- Units: PID runs in km/h. ACC works internally in m/s (returns km/h as in the original template).
- LFD: lfd = clamp(min_lfd, max_lfd, lfd_gain * v_mps).
"""

import math
import numpy as np

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSQosOverrideOptions, QoSReliabilityPolicy, QoSHistoryPolicy, QoSDurabilityPolicy

from nav_msgs.msg import Path, Odometry
from geometry_msgs.msg import Point
from morai_msgs.msg import CtrlCmd, EgoVehicleStatus, ObjectStatusList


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
        self.g = 9.81

    @staticmethod
    def _circle_fit_radius(xy: np.ndarray) -> float:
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
        for i in range(0, min(half_window, n)):
            out.append(self.car_max_speed_mps)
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
        tail_slow = min(10, max(0, n - len(out)))
        for _ in range(n - len(out) - tail_slow):
            out.append(self.car_max_speed_mps)
        for _ in range(tail_slow):
            out.append(0.0)
        if len(out) < n:
            out += [0.0] * (n - len(out))
        elif len(out) > n:
            out = out[:n]
        return out


# -------------------- ACC core --------------------
class AdaptiveCruiseControl:
    """Simple car-following ACC using nearest in-lane object.

    Object flags store (found: bool, index: int) for the *global/local info arrays* passed to check_object().
    """

    def __init__(self, velocity_gain: float, distance_gain: float, time_gap: float, vehicle_length: float):
        self.npc_vehicle = [False, 0]
        self.object = [False, 0]
        self.person = [False, 0]
        self.velocity_gain = float(velocity_gain)
        self.distance_gain = float(distance_gain)
        self.time_gap = float(time_gap)
        self.vehicle_length = float(vehicle_length)

    def check_object(self, ref_path: Path,
                     global_npc_info, local_npc_info,
                     global_ped_info, local_ped_info,
                     global_obs_info, local_obs_info):
        """
        Decide which object (if any) is the leading target on the lane.
        We use *local* coordinates to judge lane proximity: forward (x>0) & |y|<2.35m.
        Chooses the closest ahead (min x) among each category.
        """
        lane_half_width = 2.35
        # reset
        self.npc_vehicle = [False, 0]
        self.person = [False, 0]
        self.object = [False, 0]

        # pedestrian
        min_x = float('inf')
        for i, info in enumerate(local_ped_info):
            _, lx, ly, v = info
            if lx > 0.0 and abs(ly) < lane_half_width:
                if lx < min_x:
                    min_x = lx
                    self.person = [True, i]

        # npc vehicles
        min_x = float('inf')
        for i, info in enumerate(local_npc_info):
            _, lx, ly, v = info
            if lx > 0.0 and abs(ly) < lane_half_width:
                if lx < min_x:
                    min_x = lx
                    self.npc_vehicle = [True, i]

        # obstacles (optional) — typical ACC ignores static obstacles
        # Here we choose to ignore by default; uncomment to enable static obstacle following
        # min_x = float('inf')
        # for i, info in enumerate(local_obs_info):
        #     _, lx, ly, v = info
        #     if lx > 0.0 and abs(ly) < lane_half_width:
        #         if lx < min_x:
        #             min_x = lx
        #             self.object = [True, i]

    def get_target_velocity(self, local_npc_info, local_ped_info, local_obs_info,
                             ego_vel_mps: float, target_vel_mps: float) -> float:
        """
        Compute new target velocity (km/h) based on lead object using constant time-gap control.
        ego_vel_mps: current ego speed (m/s)
        target_vel_mps: baseline (planner) target speed (m/s)
        Returns: target velocity in km/h (as in original template)
        """
        out_vel = float(target_vel_mps)
        default_space = 8.0
        time_gap = self.time_gap
        v_gain = self.velocity_gain
        x_errgain = self.distance_gain

        if self.npc_vehicle[0] and len(local_npc_info) != 0:
            # object info: [type, lx, ly, v_mps]
            _, lx, ly, v_mps = local_npc_info[self.npc_vehicle[1]]
            dis_safe = ego_vel_mps * time_gap + default_space
            dis_rel = math.hypot(lx, ly)
            vel_rel = (v_mps - ego_vel_mps)
            acceleration = vel_rel * v_gain - x_errgain * (dis_safe - dis_rel)
            out_vel = ego_vel_mps + acceleration

        if self.person[0] and len(local_ped_info) != 0:
            _, lx, ly, v_mps = local_ped_info[self.person[1]]
            dis_safe = ego_vel_mps * time_gap + default_space
            dis_rel = math.hypot(lx, ly)
            vel_rel = (v_mps - ego_vel_mps)
            acceleration = vel_rel * v_gain - x_errgain * (dis_safe - dis_rel)
            out_vel = ego_vel_mps + acceleration

        if self.object[0] and len(local_obs_info) != 0:
            _, lx, ly, v_mps = local_obs_info[self.object[1]]
            dis_safe = ego_vel_mps * time_gap + default_space
            dis_rel = math.hypot(lx, ly)
            vel_rel = (v_mps - ego_vel_mps)
            acceleration = vel_rel * v_gain - x_errgain * (dis_safe - dis_rel)
            out_vel = ego_vel_mps + acceleration

        # limit to non-negative speed
        out_vel = max(0.0, out_vel)
        return out_vel * 3.6  # km/h


# -------------------- Main Node --------------------
class ACCNode(Node):
    def __init__(self):
        super().__init__('acc_ros2')

        # ---- Parameters ----
        self.declare_parameter('global_path_topic', '/global_path')
        self.declare_parameter('local_path_topic', '/local_path')
        self.declare_parameter('odom_topic', '/odom')
        self.declare_parameter('ego_status_topic', '/Ego_topic')
        self.declare_parameter('object_topic', '/Object_topic')
        self.declare_parameter('ctrl_topic', '/ctrl_cmd')

        self.declare_parameter('vehicle_length', 2.6)
        self.declare_parameter('lfd_min', 5.0)
        self.declare_parameter('lfd_max', 30.0)
        self.declare_parameter('lfd_gain', 0.78)
        self.declare_parameter('lfd_init', 8.0)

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
        self.object_topic = self.get_parameter('object_topic').value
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

        # PID and planner
        pid_p = float(self.get_parameter('pid_p').value)
        pid_i = float(self.get_parameter('pid_i').value)
        pid_d = float(self.get_parameter('pid_d').value)
        pid_dt = float(self.get_parameter('pid_dt').value)
        pid_i_limit = float(self.get_parameter('pid_i_limit').value)
        self.pid = PIDControl(pid_p, pid_i, pid_d, pid_dt, pid_i_limit)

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
        self.sub_objects = self.create_subscription(ObjectStatusList, self.object_topic, self.object_cb, qos_sub)

        self.pub_cmd = self.create_publisher(CtrlCmd, self.ctrl_topic, qos_pub)

        # ---- State ----
        self.is_global = False
        self.is_path = False
        self.is_odom = False
        self.is_status = False
        self.is_objects = False

        self.global_path = Path()
        self.path_msg = Path()
        self.velocity_list_mps = []

        self.vehicle_yaw = 0.0
        self.vehicle_pos = Point()
        self.status_msg = EgoVehicleStatus()
        self.object_data = ObjectStatusList()

        self.acc = AdaptiveCruiseControl(velocity_gain=0.5, distance_gain=1.0, time_gap=0.8, vehicle_length=self.L)

        # command message
        self.cmd = CtrlCmd()
        if hasattr(self.cmd, 'longlCmdType'):
            setattr(self.cmd, 'longlCmdType', 1)
        elif hasattr(self.cmd, 'longl_cmd_type'):
            setattr(self.cmd, 'longl_cmd_type', 1)

        # control loop timer
        period = 1.0 / max(1e-3, publish_hz)
        self.create_timer(period, self.loop)

        self.get_logger().info(
            f"[acc_ros2] subs: {self.global_path_topic}, {self.local_path_topic}, {self.odom_topic}, {self.ego_status_topic}, {self.object_topic} | "
            f"pub: {self.ctrl_topic} | L={self.L:.2f}, LFD(min/max)={self.lfd_min:.1f}/{self.lfd_max:.1f}, gain={self.lfd_gain:.2f}")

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

    def object_cb(self, msg: ObjectStatusList):
        self.object_data = msg
        self.is_objects = True

    # ---------- Control Loop ----------
    def loop(self):
        if not (self.is_status and self.is_odom and (self.is_path or self.is_global)):
            return

        # choose path (local preferred)
        path = self.path_msg if self.is_path and len(self.path_msg.poses) > 0 else self.global_path
        if len(path.poses) == 0:
            return

        # variable LFD
        v_mps = self.current_speed_mps(self.status_msg)
        self.lfd = clamp(self.lfd_gain * v_mps, self.lfd_min, self.lfd_max)

        # steering via Pure Pursuit
        found, steer = self.pure_pursuit_steer(path)
        if not found:
            steer = 0.0
        steer = clamp(steer, -self.max_steer, self.max_steer)

        # baseline target from curvature planner
        tgt_kph = self.target_vel_kph
        if self.is_global and self.velocity_list_mps:
            idx = self.get_current_waypoint_index(self.vehicle_pos, self.global_path)
            if 0 <= idx < len(self.velocity_list_mps):
                tgt_kph = float(self.velocity_list_mps[idx]) * 3.6

        # ACC: compute object lists (global+local)
        global_npc_info, local_npc_info, global_ped_info, local_ped_info, global_obs_info, local_obs_info = \
            self.calc_valid_obj([self.vehicle_pos.x, self.vehicle_pos.y, self.vehicle_yaw], self.object_data)

        self.acc.check_object(path, global_npc_info, local_npc_info,
                              global_ped_info, local_ped_info,
                              global_obs_info, local_obs_info)

        # ACC returns km/h target
        tgt_kph_acc = self.acc.get_target_velocity(local_npc_info, local_ped_info, local_obs_info,
                                                   v_mps, tgt_kph / 3.6)
        # choose the more conservative (lower) target
        tgt_kph_final = min(tgt_kph, tgt_kph_acc)

        # PID longit. control
        cur_kph = self.current_speed_kph(self.status_msg)
        out = self.pid.step(tgt_kph_final, cur_kph)
        accel = clamp(out, 0.0, 1.0)
        brake = clamp(-out, 0.0, 1.0)

        # publish CtrlCmd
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

    # ---------- Pure Pursuit ----------
    def pure_pursuit_steer(self, path: Path):
        poses = path.poses
        if not poses:
            self.get_logger().warn("Path empty.")
            return (False, 0.0)

        x = self.vehicle_pos.x
        y = self.vehicle_pos.y
        yaw = self.vehicle_yaw
        c, s = math.cos(yaw), math.sin(yaw)
        T_vw = np.array([[c, -s, x],
                         [s,  c, y],
                         [0., 0., 1.]])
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

    # ---------- Object processing ----------
    def calc_valid_obj(self, status, object_data: ObjectStatusList):
        ego_pose_x, ego_pose_y, ego_heading = status

        global_npc_info = []
        local_npc_info = []
        global_ped_info = []
        local_ped_info = []
        global_obs_info = []
        local_obs_info = []

        num_of_object = int(getattr(object_data, 'num_of_npcs', 0) +
                            getattr(object_data, 'num_of_obstacle', 0) +
                            getattr(object_data, 'num_of_pedestrian', 0))
        if num_of_object <= 0:
            return global_npc_info, local_npc_info, global_ped_info, local_ped_info, global_obs_info, local_obs_info

        # build world->vehicle transform (explicit inverse to avoid precision issues)
        c, s = math.cos(ego_heading), math.sin(ego_heading)
        tx, ty = ego_pose_x, ego_pose_y
        T_vw = np.array([[c, -s, tx], [s, c, ty], [0.0, 0.0, 1.0]])
        T_wv = np.linalg.inv(T_vw)

        # npc list
        for npc in getattr(object_data, 'npc_list', []):
            gx, gy = float(npc.position.x), float(npc.position.y)
            v_mps = float(npc.velocity.x)
            local = T_wv.dot(np.array([gx, gy, 1.0]))
            lx, ly = float(local[0]), float(local[1])
            global_npc_info.append([getattr(npc, 'type', 1), gx, gy, v_mps])
            local_npc_info.append([getattr(npc, 'type', 1), lx, ly, v_mps])

        # pedestrian list
        for ped in getattr(object_data, 'pedestrian_list', []):
            gx, gy = float(ped.position.x), float(ped.position.y)
            v_mps = float(ped.velocity.x)
            local = T_wv.dot(np.array([gx, gy, 1.0]))
            lx, ly = float(local[0]), float(local[1])
            global_ped_info.append([getattr(ped, 'type', 0), gx, gy, v_mps])
            local_ped_info.append([getattr(ped, 'type', 0), lx, ly, v_mps])

        # obstacle list
        for obs in getattr(object_data, 'obstacle_list', []):
            gx, gy = float(obs.position.x), float(obs.position.y)
            v_mps = float(getattr(obs, 'velocity', getattr(obs, 'velocity', type('V', (), {'x': 0})) ).x) if hasattr(obs, 'velocity') else 0.0
            local = T_wv.dot(np.array([gx, gy, 1.0]))
            lx, ly = float(local[0]), float(local[1])
            global_obs_info.append([getattr(obs, 'type', 2), gx, gy, v_mps])
            local_obs_info.append([getattr(obs, 'type', 2), lx, ly, v_mps])

        return global_npc_info, local_npc_info, global_ped_info, local_ped_info, global_obs_info, local_obs_info

    # ---------- Utils ----------
    @staticmethod
    def current_speed_mps(status: EgoVehicleStatus) -> float:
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
    node = ACCNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
