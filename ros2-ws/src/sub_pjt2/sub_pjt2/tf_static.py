#!/usr/bin/env python3
import math, rclpy
from rclpy.node import Node
from geometry_msgs.msg import TransformStamped
from tf2_ros.static_transform_broadcaster import StaticTransformBroadcaster

class StaticTF(Node):
    def __init__(self):
        super().__init__('static_tf')
        self.declare_parameter('parent', 'map')   # 부모 프레임
        self.declare_parameter('child', 'utm')    # 자식 프레임
        self.declare_parameter('tx', 0.0)
        self.declare_parameter('ty', 0.0)
        self.declare_parameter('yaw_deg', 0.0)

        t = TransformStamped()
        t.header.stamp = self.get_clock().now().to_msg()
        t.header.frame_id = self.get_parameter('parent').value
        t.child_frame_id = self.get_parameter('child').value
        t.transform.translation.x = float(self.get_parameter('tx').value)
        t.transform.translation.y = float(self.get_parameter('ty').value)
        t.transform.translation.z = 0.0

        yaw = math.radians(float(self.get_parameter('yaw_deg').value))
        t.transform.rotation.x = 0.0
        t.transform.rotation.y = 0.0
        t.transform.rotation.z = math.sin(yaw/2.0)
        t.transform.rotation.w = math.cos(yaw/2.0)

        self._b = StaticTransformBroadcaster(self)
        self._b.sendTransform(t)

def main():
    rclpy.init(); n = StaticTF()
    try: rclpy.spin(n)
    except KeyboardInterrupt: pass
    rclpy.shutdown()

if __name__ == '__main__':
    main()
