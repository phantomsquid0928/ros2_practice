#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
ROS2 GPS WGS84(위도/경도) -> UTM 변환 노드
- 입력  : /gps (morai_msgs/msg/GPSMessage)
- 출력  : /gps/utm (std_msgs/msg/Float32MultiArray)  [data = [x, y]]
- 기본  : UTM Zone 52N (K-City), WGS84 타원체
- 파라미터:
    - zone (int, 기본 52)
    - in_topic (string, 기본 "/gps")
    - out_topic (string, 기본 "/gps/utm")
"""

import os
from typing import Optional

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy

from std_msgs.msg import Float32MultiArray
from morai_msgs.msg import GPSMessage

from pyproj import Proj


class LL2UTMConverter(Node):
    def __init__(self):
        super().__init__('gps_parser')

        # ---- Parameters ----
        self.declare_parameter('zone', 52)                  # K-City는 52N
        self.declare_parameter('in_topic', '/gps')          # MORAI GPS 토픽 (ROS2 브릿지 후)
        self.declare_parameter('out_topic', '/gps/utm')

        zone: int = self.get_parameter('zone').get_parameter_value().integer_value
        in_topic: str = self.get_parameter('in_topic').get_parameter_value().string_value
        out_topic: str = self.get_parameter('out_topic').get_parameter_value().string_value

        # ---- QoS (IMU/GPS는 신뢰 전송 권장) ----
        qos_reliable = QoSProfile(
            depth=10,
            reliability=QoSReliabilityPolicy.RELIABLE,
            durability=QoSDurabilityPolicy.VOLATILE
        )

        # ---- Publisher / Subscriber ----
        self.pub_utm = self.create_publisher(Float32MultiArray, out_topic, qos_reliable)
        self.sub_gps = self.create_subscription(GPSMessage, in_topic, self._on_gps, qos_reliable)

        # ---- Proj 설정 (WGS84 -> UTM Zone N) ----
        #   주의: Proj의 forward 변환은 (lon, lat) 순서가 기본.
        #   preserve_units=False -> 미터 단위
        #   남반구가 아니므로 north=True가 기본(N)
        self.proj_utm = Proj(proj='utm', zone=zone, ellps='WGS84', preserve_units=False)

        self.get_logger().info(
            f"[gps_parser] Start | in: {in_topic} -> out: {out_topic} | UTM Zone: {zone}N (WGS84)"
        )

        # 내부 상태
        self.last_x: Optional[float] = None
        self.last_y: Optional[float] = None

    def _on_gps(self, msg: GPSMessage):
        """
        MORAI GPSMessage 예시 필드:
          - latitude (deg), longitude (deg), altitude (m)
          - (환경에 따라 eastOffset/northOffset 존재 가능)
        """
        lat = float(msg.latitude)
        lon = float(msg.longitude)

        # 변환
        x, y = self._ll_to_utm(lon, lat)  # Proj는 (lon, lat) 순서
        self.last_x, self.last_y = x, y

        # Publish
        out = Float32MultiArray()
        out.data = [x, y]
        self.pub_utm.publish(out)

        # 콘솔 출력(디버깅)
        os.system('clear')
        self.get_logger().info(
            f"\n[GPS -> UTM]\n"
            f"  lat : {lat:.8f}\n"
            f"  lon : {lon:.8f}\n"
            f"  utm X : {x:.3f} m\n"
            f"  utm Y : {y:.3f} m"
        )

    def _ll_to_utm(self, lon_deg: float, lat_deg: float):
        """
        위/경도(deg) -> UTM(m)
        pyproj.Proj.forward(lon, lat) -> (x, y) (meters)
        """
        x, y = self.proj_utm(lon_deg, lat_deg)
        return float(x), float(y)


def main():
    rclpy.init()
    node = LL2UTMConverter()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
