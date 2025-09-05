#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy
from morai_msgs.msg import GPSMessage

class GPSDataListener(Node):
    def __init__(self):
        super().__init__('gps_data_listener')

        qos = QoSProfile(depth=10)
        qos.reliability = QoSReliabilityPolicy.BEST_EFFORT
        qos.durability  = QoSDurabilityPolicy.VOLATILE

        self.create_subscription(GPSMessage, '/gps', self.gps_callback, qos)
        self.get_logger().info("Subscribed to /gps (GPSMessage)")

    def gps_callback(self, data: GPSMessage):
        os.system('clear')
        print("\n ------------------------------------ \n")
        # 기본 필드
        self.get_logger().info(f"latitude   : {getattr(data, 'latitude', None)}")
        self.get_logger().info(f"longitude  : {getattr(data, 'longitude', None)}")
        self.get_logger().info(f"altitude   : {getattr(data, 'altitude', None)}")

        # 오프셋(ROS2는 snake_case, 일부 예제는 camelCase)
        east  = getattr(data, 'east_offset',  getattr(data, 'eastOffset',  None))
        north = getattr(data, 'north_offset', getattr(data, 'northOffset', None))
        self.get_logger().info(f"east_offset: {east}")
        self.get_logger().info(f"north_offset: {north}")

def main():
    rclpy.init()
    node = GPSDataListener()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
