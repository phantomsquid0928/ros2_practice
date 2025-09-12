#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
GPS(WGS84) + IMU -> Odometry (with TX logs)
1) 좌표계 선언 (WGS84 -> UTM)
2) Odometry 퍼블리셔 생성
3) 위도/경도 -> UTM 변환
4) Odometry에 위치 + IMU 자세(quaternion) 채우기
5) Odometry Publish (+ 퍼블리시한 값 로그)

입력:
  /gps (morai_msgs/msg/GPSMessage) : latitude, longitude, altitude, east_offset, north_offset
  /imu (sensor_msgs/msg/Imu)       : orientation (quaternion)
출력:
  /odom (nav_msgs/msg/Odometry)

파라미터:
  zone:int=52, gps_topic, imu_topic, odom_topic,
  use_altitude:bool=false, use_map_offset:bool=true,
  utm_frame_id='utm', map_frame_id='map',
  odom_log_period:float=0.5  # 로그 간격(초), 0이면 로그 끔
"""

import math
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy

from nav_msgs.msg import Odometry
from std_msgs.msg import Header
from sensor_msgs.msg import Imu
from morai_msgs.msg import GPSMessage
from pyproj import Proj


def quat_to_rpy(x: float, y: float, z: float, w: float):
    # ZYX(roll->pitch->yaw) 규약
    sinr_cosp = 2.0 * (w * x + y * z)
    cosr_cosp = 1.0 - 2.0 * (x * x + y * y)
    roll = math.atan2(sinr_cosp, cosr_cosp)

    sinp = 2.0 * (w * y - z * x)
    if abs(sinp) >= 1.0:
        pitch = math.copysign(math.pi / 2.0, sinp)
    else:
        pitch = math.asin(sinp)

    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    yaw = math.atan2(siny_cosp, cosy_cosp)
    return roll, pitch, yaw


class GPSIMUToOdomNode(Node):
    def __init__(self):
        super().__init__('gps_imu_to_odom')

        # ---- Parameters ----
        self.declare_parameter('zone', 52)
        self.declare_parameter('gps_topic', '/gps')
        self.declare_parameter('imu_topic', '/imu')
        self.declare_parameter('odom_topic', '/odom')
        self.declare_parameter('use_altitude', False)
        self.declare_parameter('use_map_offset', True)
        self.declare_parameter('utm_frame_id', 'utm')
        self.declare_parameter('map_frame_id', 'map')
        self.declare_parameter('odom_log_period', 0.5)  # 초

        zone            = int(self.get_parameter('zone').value)
        gps_topic       = self.get_parameter('gps_topic').value
        imu_topic       = self.get_parameter('imu_topic').value
        odom_topic      = self.get_parameter('odom_topic').value
        self.use_alt    = bool(self.get_parameter('use_altitude').value)
        self.use_offset = bool(self.get_parameter('use_map_offset').value)
        self.utm_frame  = self.get_parameter('utm_frame_id').value
        self.map_frame  = self.get_parameter('map_frame_id').value
        self.log_period = float(self.get_parameter('odom_log_period').value)

        # ---- QoS ----
        qos = QoSProfile(
            depth=10,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE
        )

        # ---- Pub/Sub ----
        self.odom_pub = self.create_publisher(Odometry, odom_topic, qos)
        self.sub_gps  = self.create_subscription(GPSMessage, gps_topic, self._on_gps, qos)
        self.sub_imu  = self.create_subscription(Imu,        imu_topic, self._on_imu, qos)

        # ---- 1) 좌표계 선언: WGS84 -> UTM ----
        # Proj forward는 (lon, lat) 순서!
        self.proj_utm = Proj(proj='utm', zone=zone, ellps='WGS84', preserve_units=False)

        # 상태
        self._lat = 0.0
        self._lon = 0.0
        self._alt = 0.0
        self._east_off = 0.0
        self._north_off = 0.0
        self._has_gps = False

        self._qx = 0.0
        self._qy = 0.0
        self._qz = 0.0
        self._qw = 1.0
        self._has_imu = False

        self._last_log_ns = 0
        self._printed_wait = False

        # 30Hz 타이머
        self._timer = self.create_timer(1.0 / 30.0, self._on_timer)

        self.get_logger().info(
            f"[gps_imu_to_odom] in(gps:{gps_topic}, imu:{imu_topic}) -> out:{odom_topic} | "
            f"UTM Zone={zone}N | use_offset={self.use_offset}({self.map_frame}) / else {self.utm_frame} | "
            f"use_alt={self.use_alt} | log_period={self.log_period}s"
        )

    # ---- 3) GPS ----
    def _on_gps(self, msg: GPSMessage):
        self._lat = float(msg.latitude)
        self._lon = float(msg.longitude)
        self._alt = float(msg.altitude)

        # 언더스코어/카멜 양쪽 대응
        self._east_off  = float(getattr(msg, 'east_offset',  getattr(msg, 'eastOffset',  0.0)))
        self._north_off = float(getattr(msg, 'north_offset', getattr(msg, 'northOffset', 0.0)))

        self._has_gps = True

    # ---- IMU ----
    def _on_imu(self, msg: Imu):
        if msg.orientation.w == 0.0 and msg.orientation.x == 0.0 and msg.orientation.y == 0.0 and msg.orientation.z == 0.0:
            self._qx, self._qy, self._qz, self._qw = 0.0, 0.0, 0.0, 1.0
        else:
            self._qx = float(msg.orientation.x)
            self._qy = float(msg.orientation.y)
            self._qz = float(msg.orientation.z)
            self._qw = float(msg.orientation.w)
        self._has_imu = True

    # ---- 5) Publish (+ 로그) ----
    def _on_timer(self):
        if not (self._has_gps and self._has_imu):
            if not self._printed_wait:
                self.get_logger().info(f"waiting sensors… has_gps={self._has_gps}, has_imu={self._has_imu}")
                self._printed_wait = True
            return

        lon = self._lon
        lat = self._lat
        alt = self._alt
        east_off = self._east_off
        north_off = self._north_off

        # 3) 위경도 -> UTM
        if lon == 0.0 and lat == 0.0:
            x_out, y_out = 0.0, 0.0
            frame_id = self.map_frame if (self.use_offset and (east_off or north_off)) else self.utm_frame
        else:
            x_utm, y_utm = self.proj_utm(lon, lat)  # (lon, lat)
            if self.use_offset and (abs(east_off) > 1e-6 or abs(north_off) > 1e-6):
                x_out = float(x_utm) - east_off
                y_out = float(y_utm) - north_off
                frame_id = self.map_frame
            else:
                x_out = float(x_utm)
                y_out = float(y_utm)
                frame_id = self.utm_frame

        z_out = float(alt) if self.use_alt else 0.0

        # 4) Odometry 구성
        odom = Odometry()
        odom.header = Header()
        odom.header.stamp = self.get_clock().now().to_msg()
        odom.header.frame_id = frame_id
        odom.child_frame_id  = 'base_link'

        odom.pose.pose.position.x = x_out
        odom.pose.pose.position.y = y_out
        odom.pose.pose.position.z = z_out

        odom.pose.pose.orientation.x = self._qx
        odom.pose.pose.orientation.y = self._qy
        odom.pose.pose.orientation.z = self._qz
        odom.pose.pose.orientation.w = self._qw

        # 5) Publish
        self.odom_pub.publish(odom)

        # ---- 퍼블리시한 값 로그 (쓰로틀) ----
        if self.log_period > 0.0:
            now_ns = self.get_clock().now().nanoseconds
            if now_ns - self._last_log_ns >= int(self.log_period * 1e9):
                roll, pitch, yaw = quat_to_rpy(self._qx, self._qy, self._qz, self._qw)
                # 출력하는거 보고싶을 때
                # self.get_logger().info(
                #     f"[ODOM TX] frame={frame_id} "
                #     f"pos(m)=({x_out:.3f}, {y_out:.3f}, {z_out:.2f}) "
                #     f"q=({self._qx:.4f},{self._qy:.4f},{self._qz:.4f},{self._qw:.4f}) "
                #     f"rpy(deg)=({math.degrees(roll):.1f},{math.degrees(pitch):.1f},{math.degrees(yaw):.1f})"
                # )
                self._last_log_ns = now_ns


def main():
    rclpy.init()
    node = GPSIMUToOdomNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
