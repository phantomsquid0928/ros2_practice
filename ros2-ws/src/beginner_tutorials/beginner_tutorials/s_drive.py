# beginner_tutorials/s_drive_scurve.py
# S-curve driving for MORAI external control (ROS2 / rclpy)
# - mode=velocity: longl_cmd_type=1, target speed hold
# - mode=accel   : longl_cmd_type=2, feedforward(+|steer|) + PI on speed
# - QoS auto-match: publishes using RELIABLE or BEST_EFFORT depending on subscribers
# - Ego speed extraction: supports float, Vector3(x/y/z or norm), Twist.linear.*

import math
import rclpy
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
)
from morai_msgs.msg import CtrlCmd, EgoVehicleStatus  # ensure morai_msgs is installed

def clamp(x: float, lo: float, hi: float) -> float:
    return lo if x < lo else hi if x > hi else x

class SCurveDriver(Node):
    def __init__(self):
        super().__init__('s_drive_scurve')

        # --- Two QoS profiles (we'll auto-pick based on subscribers) ---
        self.qos_rel = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
        )
        self.qos_be  = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
        )
        # Create both publishers; we'll publish with only one (active_pub)
        self.pub_rel = self.create_publisher(CtrlCmd, '/ctrl_cmd', self.qos_rel)
        self.pub_be  = self.create_publisher(CtrlCmd, '/ctrl_cmd', self.qos_be)
        self.active_pub = self.pub_be  # default; will auto-switch

        # --- Parameters ---
        # Control mode & targets
        self.declare_parameter('mode', 'accel')          # 'velocity' or 'accel'
        self.declare_parameter('target_speed', 12.0)     # m/s target (used in both modes)
        # Accel-mode tuning
        self.declare_parameter('base_accel', 0.15)       # base throttle on straight
        self.declare_parameter('k_ff', 0.5)              # feedforward gain * |steering|
        self.declare_parameter('kp', 0.08)               # PI gains
        self.declare_parameter('ki', 0.02)
        # S-curve shape & rate
        self.declare_parameter('steer_amp', 0.8)         # steering amplitude
        self.declare_parameter('s_period', 5.0)          # seconds per S
        self.declare_parameter('rate_hz', 30.0)          # publish rate
        # Ego speed source
        self.declare_parameter('ego_topic', '/Ego_topic')
        self.declare_parameter('speed_field', 'velocity')# field name inside Ego msg
        self.declare_parameter('speed_axis', 'x')        # 'x'|'y'|'z' for Vector3/Twist.linear
        self.declare_parameter('use_speed_norm', False)  # use sqrt(x^2+y^2+z^2)

        # Read params
        self.mode         = self.get_parameter('mode').get_parameter_value().string_value
        self.target_speed = float(self.get_parameter('target_speed').value)
        self.base_accel   = float(self.get_parameter('base_accel').value)
        self.k_ff         = float(self.get_parameter('k_ff').value)
        self.kp           = float(self.get_parameter('kp').value)
        self.ki           = float(self.get_parameter('ki').value)
        self.steer_amp    = float(self.get_parameter('steer_amp').value)
        self.s_period     = max(0.5, float(self.get_parameter('s_period').value))
        self.rate_hz      = max(5.0, float(self.get_parameter('rate_hz').value))
        ego_topic         = self.get_parameter('ego_topic').get_parameter_value().string_value
        self.speed_field  = self.get_parameter('speed_field').get_parameter_value().string_value
        self.speed_axis   = self.get_parameter('speed_axis').get_parameter_value().string_value
        self.use_speed_norm = bool(self.get_parameter('use_speed_norm').value)

        # --- Control message ---
        self.cmd = CtrlCmd()
        self.cmd.longl_cmd_type = 1 if self.mode == 'velocity' else 2
        self.cmd.brake = 0.0
        self.cmd.velocity = self.target_speed if self.mode == 'velocity' else 0.0
        self.cmd.accel = 0.0 if self.mode == 'velocity' else self.base_accel
        self.cmd.acceleration = 0.0

        # --- S-curve state ---
        self.dt = 1.0 / self.rate_hz
        self.phase = 0.0
        self.omega = 2.0 * math.pi / self.s_period

        # --- Ego speed feedback (for accel mode PI & monitoring) ---
        self.cur_speed = 0.0
        self.I_term = 0.0
        self.create_subscription(EgoVehicleStatus, ego_topic, self.on_ego, 10)

        # Timers: control + QoS auto-selection
        self.timer = self.create_timer(self.dt, self.on_timer)
        self.qos_timer = self.create_timer(1.0, self.update_active_pub)

        self.get_logger().info(
            f"S-curve {'ACCEL' if self.mode!='velocity' else 'VEL'} | "
            f"target={self.target_speed:.1f} base_accel={self.base_accel:.2f} "
            f"k_ff={self.k_ff:.2f} kp={self.kp:.2f} ki={self.ki:.2f} | "
            f"amp={self.steer_amp:.2f} T={self.s_period:.1f}s @ {self.rate_hz:.0f}Hz | "
            f"speed_field={self.speed_field} axis={self.speed_axis} norm={self.use_speed_norm}"
        )

    # ---------- QoS auto-match ----------
    def update_active_pub(self):
        infos = self.get_subscriptions_info_by_topic('/ctrl_cmd')
        wants_rel = any(i.qos_profile.reliability == ReliabilityPolicy.RELIABLE for i in infos)
        wants_be  = any(i.qos_profile.reliability == ReliabilityPolicy.BEST_EFFORT for i in infos)

        prev = 'REL' if self.active_pub is self.pub_rel else 'BE'
        if wants_rel and not wants_be:
            self.active_pub = self.pub_rel
        elif wants_be and not wants_rel:
            self.active_pub = self.pub_be
        elif wants_rel and wants_be:
            # If mixed, prefer RELIABLE for control
            self.active_pub = self.pub_rel
        # else: keep previous when no subscribers

        now = 'REL' if self.active_pub is self.pub_rel else 'BE'
        if now != prev:
            self.get_logger().warn(f"/ctrl_cmd QoS switch: {prev} -> {now}")

    # ---------- Ego speed extraction ----------
    def _extract_speed(self, msg: EgoVehicleStatus) -> float:
        """
        Extract current speed as float from EgoVehicleStatus.
        Supports:
          - direct float field (e.g., msg.speed)
          - Vector3 (msg.velocity.x/y/z or norm)
          - Twist-like (msg.twist.linear.x/y/z or norm)
        """
        cand = getattr(msg, self.speed_field, None)
        if cand is None:
            for name in ('speed', 'velocity', 'linear_velocity', 'twist'):
                cand = getattr(msg, name, None)
                if cand is not None:
                    break

        if cand is None:
            return 0.0

        # Numeric
        try:
            return float(cand)
        except Exception:
            pass

        # Twist-like (has .linear)
        if hasattr(cand, 'linear'):
            lin = cand.linear
            if self.use_speed_norm:
                return float((getattr(lin, 'x', 0.0)**2 +
                              getattr(lin, 'y', 0.0)**2 +
                              getattr(lin, 'z', 0.0)**2) ** 0.5)
            return float(getattr(lin, self.speed_axis, 0.0))

        # Vector3-like (has x,y,z)
        if hasattr(cand, 'x') and hasattr(cand, 'y') and hasattr(cand, 'z'):
            if self.use_speed_norm:
                return float((cand.x**2 + cand.y**2 + cand.z**2) ** 0.5)
            return float(getattr(cand, self.speed_axis, 0.0))

        # dict fallback
        if isinstance(cand, dict):
            if self.use_speed_norm:
                x = float(cand.get('x', 0.0)); y = float(cand.get('y', 0.0)); z = float(cand.get('z', 0.0))
                return (x*x + y*y + z*z) ** 0.5
            return float(cand.get(self.speed_axis, 0.0))

        return 0.0

    def on_ego(self, msg: EgoVehicleStatus):
        self.cur_speed = self._extract_speed(msg)

    # ---------- Control loop ----------
    def on_timer(self):
        # S-curve steering
        self.phase += self.omega * self.dt
        steer = self.steer_amp * math.sin(self.phase)
        self.cmd.steering = clamp(steer, -1.0, 1.0)

        # Longitudinal control
        if self.mode == 'velocity' or self.cmd.longl_cmd_type == 1:
            # Velocity mode: hold target speed
            self.cmd.longl_cmd_type = 1
            self.cmd.velocity = self.target_speed
            self.cmd.accel = 0.0
            self.cmd.acceleration = 0.0
        else:
            # Accel mode: feedforward + PI
            self.cmd.longl_cmd_type = 2
            err = self.target_speed - self.cur_speed
            self.I_term += err * self.dt
            ff = self.k_ff * abs(self.cmd.steering)
            accel_cmd = self.base_accel + ff + self.kp * err + self.ki * self.I_term
            self.cmd.accel = clamp(accel_cmd, 0.0, 1.0)
            self.cmd.velocity = 0.0
            self.cmd.acceleration = 0.0

        self.cmd.brake = 0.0
        self.active_pub.publish(self.cmd)

def main():
    rclpy.init()
    node = SCurveDriver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

