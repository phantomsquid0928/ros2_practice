#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
GPS(WGS84) + IMU -> Odometry (with TX logs)
요구사항:
- 위/경도를 UTM으로 변환한 뒤, 시뮬레이터 MAP 좌표로 쓰려면 east_offset, north_offset을 '뺀다'.
  x_out = x_utm - east_offset
  y_out = y_utm - north_offset
- 오프셋 소스 우선순위: GPS 메시지(비영) > 파라미터 오버라이드 > 자동 앵커링 > 미적용(UTM 그대로)
- 오프셋을 적용하면 frame_id='map', 아니면 'utm'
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


_EPS = 1e-6


def quat_to_rpy(x: float, y: float, z: float, w: float):
    # ZYX(roll->pitch->yaw)
    sinr_cosp = 2.0 * (w * x + y * z)
    cosr_cosp = 1.0 - 2.0 * (x * x + y * y)
    roll = math.atan2(sinr_cosp, cosr_cosp)

    sinp = 2.0 * (w * y - z * x)
    pitch = math.copysign(math.pi / 2.0, sinp) if abs(sinp) >= 1.0 else math.asin(sinp)

    siny_cosp = 2.0 * (w * z + x * y)
    cosy_cosp = 1.0 - 2.0 * (y * y + z * z)
    yaw = math.atan2(siny_cosp, cosy_cosp)
    return roll, pitch, yaw


class GPSIMUToOdomNode(Node):
    def __init__(self):
        super().__init__('gps_imu_to_odom')

        # ---- Parameters ----
        self.declare_parameter('zone', 52)                 # e.g., Korea 52N
        self.declare_parameter('gps_topic', '/gps')
        self.declare_parameter('imu_topic', '/imu')
        self.declare_parameter('odom_topic', '/odom')

        self.declare_parameter('use_altitude', False)
        self.declare_parameter('use_map_offset', True)     # MAP 오프셋 적용 여부 스위치
        self.declare_parameter('utm_frame_id', 'utm')
        self.declare_parameter('map_frame_id', 'map')
        self.declare_parameter('odom_log_period', 0.5)     # s, 0이면 로그 끔

        # 오프셋 소스 확장
        self.declare_parameter('east_offset_override', 302605.392 )
        self.declare_parameter('north_offset_override', 4124489.040)
        self.declare_parameter('auto_anchor', False)        # 메시지/오버라이드가 없을 때 첫 UTM을 원점으로

        zone            = int(self.get_parameter('zone').value)
        gps_topic       = self.get_parameter('gps_topic').value
        imu_topic       = self.get_parameter('imu_topic').value
        odom_topic      = self.get_parameter('odom_topic').value
        self.use_alt    = bool(self.get_parameter('use_altitude').value)
        self.use_offset = bool(self.get_parameter('use_map_offset').value)
        self.utm_frame  = self.get_parameter('utm_frame_id').value
        self.map_frame  = self.get_parameter('map_frame_id').value
        self.log_period = float(self.get_parameter('odom_log_period').value)

        self.east_off_override  = float(self.get_parameter('east_offset_override').value)
        self.north_off_override = float(self.get_parameter('north_offset_override').value)
        self.auto_anchor        = bool(self.get_parameter('auto_anchor').value)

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
        # Proj forward는 (lon, lat) 순서
        self.proj_utm = Proj(proj='utm', zone=zone, ellps='WGS84', preserve_units=False)

        # 상태
        self._lat = 0.0
        self._lon = 0.0
        self._alt = 0.0
        self._east_off_msg = 0.0
        self._north_off_msg = 0.0
        self._has_gps = False

        self._qx = 0.0
        self._qy = 0.0
        self._qz = 0.0
        self._qw = 1.0
        self._has_imu = False

        # 앵커 상태
        self._anchor_set = False
        self._anchor_e = 0.0
        self._anchor_n = 0.0

        self._last_log_ns = 0
        self._printed_wait = False

        # 30Hz 타이머
        self._timer = self.create_timer(1.0 / 30.0, self._on_timer)

        self.get_logger().info(
            f"[gps_imu_to_odom] in(gps:{gps_topic}, imu:{imu_topic}) -> out:{odom_topic} | "
            f"UTM Zone={zone}N | use_offset={self.use_offset}({self.map_frame}) / else {self.utm_frame} | "
            f"use_alt={self.use_alt} | log_period={self.log_period}s | "
            f"override=({self.east_off_override},{self.north_off_override}) | auto_anchor={self.auto_anchor}"
        )

    # ---- GPS ----
    def _on_gps(self, msg: GPSMessage):
        self._lat = float(msg.latitude)
        self._lon = float(msg.longitude)
        self._alt = float(msg.altitude)

        # 언더스코어/카멜 케이스 모두 대응
        self._east_off_msg  = float(getattr(msg, 'east_offset',  getattr(msg, 'eastOffset',  0.0)))
        self._north_off_msg = float(getattr(msg, 'north_offset', getattr(msg, 'northOffset', 0.0)))

        self._has_gps = True

    # ---- IMU ----
    def _on_imu(self, msg: Imu):
        if (msg.orientation.w, msg.orientation.x, msg.orientation.y, msg.orientation.z) == (0.0, 0.0, 0.0, 0.0):
            self._qx, self._qy, self._qz, self._qw = 0.0, 0.0, 0.0, 1.0
        else:
            self._qx = float(msg.orientation.x)
            self._qy = float(msg.orientation.y)
            self._z = float(msg.orientation.z)  # retain for clarity; kept below as _qz
            self._qz = self._z
            self._qw = float(msg.orientation.w)
        self._has_imu = True

    # ---- Publish (+ 로그) ----
    def _on_timer(self):
        if not (self._has_gps and self._has_imu):
            if not self._printed_wait:
                self.get_logger().info(f"waiting sensors… has_gps={self._has_gps}, has_imu={self._has_imu}")
                self._printed_wait = True
            return

        lon = self._lon
        lat = self._lat
        alt = self._alt

        # 0) 유효하지 않은 GPS 보호
        if lon == 0.0 and lat == 0.0:
            x_out, y_out = 0.0, 0.0
            z_out = float(alt) if self.use_alt else 0.0
            frame_id = self.map_frame if self.use_offset else self.utm_frame
            self._publish_and_log(x_out, y_out, z_out, frame_id,
                                  applied=False, source='invalid_gps', east_off=0.0, north_off=0.0)
            return

        # 1) UTM 변환
        x_utm, y_utm = self.proj_utm(lon, lat)  # (lon, lat)

        # 2) 오프셋 결정 (우선순위: 메시지 비영 > 오버라이드 > 앵커)
        east_off, north_off, source = 0.0, 0.0, 'none'

        if self.use_offset:
            # 메시지 제공(비영)
            if abs(self._east_off_msg) > _EPS or abs(self._north_off_msg) > _EPS:
                east_off, north_off = self._east_off_msg, self._north_off_msg
                source = 'gps_msg'
            # 오버라이드
            elif abs(self.east_off_override) > _EPS or abs(self.north_off_override) > _EPS:
                east_off, north_off = self.east_off_override, self.north_off_override
                source = 'override'
            # 자동 앵커
            elif self.auto_anchor:
                if not self._anchor_set:
                    self._anchor_e, self._anchor_n = float(x_utm), float(y_utm)
                    self._anchor_set = True
                    self.get_logger().info(
                        f"[gps_imu_to_odom] auto-anchored at E={self._anchor_e:.3f}, N={self._anchor_n:.3f}"
                    )
                east_off, north_off = self._anchor_e, self._anchor_n
                source = 'auto_anchor'

        # 3) 적용
        applied = self.use_offset and (abs(east_off) > _EPS or abs(north_off) > _EPS)
        if applied:
            x_out = float(x_utm) - east_off
            y_out = float(y_utm) - north_off
            frame_id = self.map_frame
        else:
            x_out = float(x_utm)
            y_out = float(y_utm)
            frame_id = self.utm_frame

        z_out = float(alt) if self.use_alt else 0.0

        # 4) 퍼블리시 & 로그
        self._publish_and_log(x_out, y_out, z_out, frame_id, applied, source, east_off, north_off)

    def _publish_and_log(self, x_out, y_out, z_out, frame_id, applied, source, east_off, north_off):
        odom = Odometry()
        odom.header = Header()
        odom.header.stamp = self.get_clock().now().to_msg()
        odom.header.frame_id = frame_id
        odom.child_frame_id = 'base_link'

        odom.pose.pose.position.x = x_out
        odom.pose.pose.position.y = y_out
        odom.pose.pose.position.z = z_out

        odom.pose.pose.orientation.x = self._qx
        odom.pose.pose.orientation.y = self._qy
        odom.pose.pose.orientation.z = self._qz
        odom.pose.pose.orientation.w = self._qw

        self.odom_pub.publish(odom)

        if self.log_period > 0.0:
            now_ns = self.get_clock().now().nanoseconds
            if now_ns - self._last_log_ns >= int(self.log_period * 1e9):
                roll, pitch, yaw = quat_to_rpy(self._qx, self._qy, self._qz, self._qw)
                # self.get_logger().info(
                #     f"[ODOM TX] frame={frame_id} "
                #     f"pos(m)=({x_out:.3f}, {y_out:.3f}, {z_out:.2f}) "
                #     f"offset_cfg(use_map_offset)={self.use_offset} "
                #     f"offset_vals(east,north)=({east_off:.3f},{north_off:.3f}) "
                #     f"offset_applied={applied} source={source} "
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
