# beginner_tutorials/s_drive_straight.py
# Straight driving for MORAI external control (ROS2 / rclpy)
# - Default: velocity mode (longl_cmd_type=1) to hold constant speed
# - Optional: accel mode (longl_cmd_type=2) with constant throttle
# - QoS auto-match: chooses RELIABLE or BEST_EFFORT based on subscribers

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, ReliabilityPolicy, DurabilityPolicy, HistoryPolicy
from morai_msgs.msg import CtrlCmd

class StraightDriver(Node):
    def __init__(self):
        super().__init__('s_drive_straight')

        # Prepare two QoS profiles; we'll auto-pick one depending on subscribers.
        self.qos_rel = QoSProfile(
            reliability=ReliabilityPolicy.RELIABLE,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
        )
        self.qos_be = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            durability=DurabilityPolicy.VOLATILE,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
        )
        self.pub_rel = self.create_publisher(CtrlCmd, '/ctrl_cmd', self.qos_rel)
        self.pub_be  = self.create_publisher(CtrlCmd, '/ctrl_cmd', self.qos_be)
        self.active_pub = self.pub_be  # default; will auto-switch based on subscribers

        # Parameters
        self.declare_parameter('mode', 'velocity')  # 'velocity' or 'accel'
        self.declare_parameter('speed_mps', 12.0)   # used when mode=velocity
        self.declare_parameter('accel', 0.25)       # used when mode=accel (0.0~1.0)
        self.declare_parameter('steering', 0.0)     # keep 0.0 for straight
        self.declare_parameter('rate_hz', 30.0)     # publish rate

        self.mode      = self.get_parameter('mode').get_parameter_value().string_value
        self.speed_mps = float(self.get_parameter('speed_mps').value)
        self.accel_val = float(self.get_parameter('accel').value)
        self.steering  = float(self.get_parameter('steering').value)
        self.rate_hz   = max(5.0, float(self.get_parameter('rate_hz').value))

        # CtrlCmd template
        self.cmd = CtrlCmd()
        self.cmd.brake = 0.0
        self.cmd.acceleration = 0.0  # not used
        self.cmd.steering = float(self.steering)

        # Timers
        self.timer = self.create_timer(1.0 / self.rate_hz, self.on_timer)
        self.qos_timer = self.create_timer(1.0, self.update_active_pub)

        self.get_logger().info(
            f"StraightDriver start | mode={self.mode} "
            f"speed={self.speed_mps:.2f} accel={self.accel_val:.2f} "
            f"steering={self.steering:.2f} rate={self.rate_hz:.1f}Hz"
        )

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
            # Prefer RELIABLE if both exist
            self.active_pub = self.pub_rel
        now = 'REL' if self.active_pub is self.pub_rel else 'BE'
        if now != prev:
            self.get_logger().warn(f"/ctrl_cmd QoS switch: {prev} -> {now}")

    def on_timer(self):
        if self.mode == 'velocity':
            # Hold constant speed
            self.cmd.longl_cmd_type = 1
            self.cmd.velocity = self.speed_mps
            self.cmd.accel = 0.0
        else:
            # Constant throttle (no PI here; speed may drift with load/steer)
            self.cmd.longl_cmd_type = 2
            self.cmd.accel = self.accel_val
            self.cmd.velocity = 0.0

        # Keep steering constant (straight by default)
        self.cmd.steering = float(self.steering)
        self.cmd.brake = 0.0

        self.active_pub.publish(self.cmd)

def main():
    rclpy.init()
    node = StraightDriver()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()

