#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy

from nav_msgs.msg import Odometry
from geometry_msgs.msg import TransformStamped
from tf2_ros import TransformBroadcaster


class EgoTFBroadcaster(Node):
    """
    ROS2 TF Broadcaster
    - 입력: /odom (nav_msgs/Odometry)
      * position: pose.pose.position.{x,y,z}
      * orientation: pose.pose.orientation.{x,y,z,w}
      * frame 정보: header.frame_id(부모), child_frame_id(자식)
    - 출력: TF (parent -> child)

    파라미터:
      odom_topic: string = '/odom'
      use_frames_from_odom: bool = True   # odom의 frame_id/child_frame_id를 우선 사용
      parent_frame: string = 'map'        # fallback parent (odometry에 frame이 비어있을 때)
      child_frame:  string = 'Ego'        # fallback child  (odometry에 frame이 비어있을 때)
    """

    def __init__(self):
        super().__init__('status_listener')

        # Parameters
        self.declare_parameter('odom_topic', '/odom')
        self.declare_parameter('use_frames_from_odom', True)
        self.declare_parameter('parent_frame', 'map')
        self.declare_parameter('child_frame', 'Ego')

        odom_topic = self.get_parameter('odom_topic').value
        self.use_odom_frames = bool(self.get_parameter('use_frames_from_odom').value)
        self.parent_frame = self.get_parameter('parent_frame').value
        self.child_frame = self.get_parameter('child_frame').value

        # QoS (reliable 권장)
        qos = QoSProfile(
            depth=10,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE,
        )

        # TF Broadcaster
        self.br = TransformBroadcaster(self)

        # Subscriber
        self.sub = self.create_subscription(Odometry, odom_topic, self.odom_callback, qos)

        self._printed_first = False
        self.get_logger().info(
            f"[tf_pub] subscribe: {odom_topic} | use_odom_frames={self.use_odom_frames} "
            f"(fallback: {self.parent_frame} -> {self.child_frame})"
        )

    def odom_callback(self, msg: Odometry):
        # 1) Odometry에서 위치/자세 뽑기
        x = float(msg.pose.pose.position.x)
        y = float(msg.pose.pose.position.y)
        z = float(msg.pose.pose.position.z)

        qx = float(msg.pose.pose.orientation.x)
        qy = float(msg.pose.pose.orientation.y)
        qz = float(msg.pose.pose.orientation.z)
        qw = float(msg.pose.pose.orientation.w)

        # 2) parent/child 프레임 결정
        if self.use_odom_frames:
            parent = msg.header.frame_id if msg.header.frame_id else self.parent_frame
            child = msg.child_frame_id if msg.child_frame_id else self.child_frame
        else:
            parent = self.parent_frame
            child = self.child_frame

        if not parent or not child:
            # 프레임 이름이 비어 있으면 전송 불가
            if not self._printed_first:
                self.get_logger().warn("parent/child frame id is empty. Skip TF.")
                self._printed_first = True
            return

        if parent == child:
            # 자기 자신으로의 TF는 의미 없음
            if not self._printed_first:
                self.get_logger().warn(f"parent_frame({parent}) == child_frame({child}). Skip TF.")
                self._printed_first = True
            return

        # 3) TransformStamped 구성
        t = TransformStamped()
        # 가능한 한 원본 타임스탬프 사용(0이면 현재 시각)
        t.header.stamp = msg.header.stamp if (msg.header.stamp.sec or msg.header.stamp.nanosec) \
                         else self.get_clock().now().to_msg()
        t.header.frame_id = parent
        t.child_frame_id = child

        t.transform.translation.x = x
        t.transform.translation.y = y
        t.transform.translation.z = z

        t.transform.rotation.x = qx
        t.transform.rotation.y = qy
        t.transform.rotation.z = qz
        t.transform.rotation.w = qw

        # 4) TF 브로드캐스트
        self.br.sendTransform(t)

        if not self._printed_first:
            self.get_logger().info(
                f"[tf_pub] broadcasting TF: {parent} -> {child} | "
                f"pos=({x:.3f},{y:.3f},{z:.3f}) q=({qx:.4f},{qy:.4f},{qz:.4f},{qw:.4f})"
            )
            self._printed_first = True


def main():
    rclpy.init()
    node = EgoTFBroadcaster()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
