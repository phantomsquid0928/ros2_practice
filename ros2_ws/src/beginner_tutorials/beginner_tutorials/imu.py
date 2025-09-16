#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy
from sensor_msgs.msg import Imu

class IMUDataListener(Node):
    def __init__(self):
        super().__init__('imu_data_listener')

        qos = QoSProfile(depth=10)
        qos.reliability = QoSReliabilityPolicy.BEST_EFFORT
        qos.durability  = QoSDurabilityPolicy.VOLATILE

        self.create_subscription(Imu, '/imu', self.imu_callback, qos)
        self.get_logger().info("Subscribed to /imu (sensor_msgs/Imu)")

    def imu_callback(self, data: Imu):
        os.system('clear')
        self.get_logger().info('------------------ IMU Sensor Status ------------------')

        self.get_logger().info(
            f"orientation:\n"
            f" x : {data.orientation.x:.6f}  "
            f"y : {data.orientation.y:.6f}  "
            f"z : {data.orientation.z:.6f}  "
            f"w : {data.orientation.w:.6f}"
        )

        self.get_logger().info(
            f"angular_velocity:\n"
            f" x : {data.angular_velocity.x:.6f}  "
            f"y : {data.angular_velocity.y:.6f}  "
            f"z : {data.angular_velocity.z:.6f}"
        )

        self.get_logger().info(
            f"linear_acceleration:\n"
            f" x : {data.linear_acceleration.x:.6f}  "
            f"y : {data.linear_acceleration.y:.6f}  "
            f"z : {data.linear_acceleration.z:.6f}"
        )

def main():
    rclpy.init()
    node = IMUDataListener()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
