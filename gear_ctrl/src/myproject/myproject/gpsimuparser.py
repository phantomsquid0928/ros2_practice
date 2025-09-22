
# #!/usr/bin/env python3
# # -*- coding: utf-8 -*-

# import math
# import rclpy
# from rclpy.node import Node
# from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy, qos_profile_sensor_data

# from sensor_msgs.msg import Imu
# from nav_msgs.msg import Odometry
# from std_msgs.msg import Header

# # MORAI ROS2 메시지
# from morai_msgs.msg import GPSMessage  # latitude, longitude, eastOffset/northOffset or east_offset/north_offset

# # 좌표변환
# from pyproj import Proj

# # TF2
# from geometry_msgs.msg import TransformStamped
# from tf2_ros import TransformBroadcaster


# class GPSIMUOdomWithTF(Node):
#     """
#     - /gps (morai_msgs/GPSMessage)와 /imu (sensor_msgs/Imu)를 받아
#       UTM(52N 기본)으로 변환한 위치 + IMU 자세를 /odom(nav_msgs/Odometry)로 퍼블리시
#     - 동시에 odom->base_link TF를 브로드캐스트(옵션 끄기 가능)
#     """
#     def __init__(self):
#         super().__init__('gps_imu_to_odom_with_tf')

#         # ---- parameters ----
#         self.declare_parameter('utm_zone', 52)                  # K-City: UTM 52N
#         self.declare_parameter('frame_id', 'odom')
#         self.declare_parameter('child_frame_id', 'base_link')
#         self.declare_parameter('reliability', 'best_effort')    # publisher QoS
#         self.declare_parameter('depth', 10)
#         self.declare_parameter('broadcast_tf', True)            # odom->base_link TF 방송 여부

#         utm_zone = int(self.get_parameter('utm_zone').value)
#         self.frame_id = str(self.get_parameter('frame_id').value)
#         self.child_frame_id = str(self.get_parameter('child_frame_id').value)
#         reliability = str(self.get_parameter('reliability').value).lower()
#         depth = int(self.get_parameter('depth').value)
#         self.broadcast_tf = bool(self.get_parameter('broadcast_tf').value)

#         # ---- WGS84 -> UTM(zone N) ----
#         self.proj_utm = Proj(proj='utm', zone=utm_zone, ellps='WGS84', preserve_units=False)

#         # ---- Publisher QoS ----
#         pub_qos = QoSProfile(depth=depth)
#         pub_qos.reliability = (QoSReliabilityPolicy.RELIABLE
#                                if reliability == 'reliable'
#                                else QoSReliabilityPolicy.BEST_EFFORT)
#         pub_qos.durability = QoSDurabilityPolicy.VOLATILE
#         self.odom_pub = self.create_publisher(Odometry, '/odom', pub_qos)

#         # ---- Subscribers (sensor QoS) ----
#         self.create_subscription(GPSMessage, '/gps', self._on_gps, qos_profile_sensor_data)
#         # some stacks publish IMU on '/imu' or '/imu/data'; add another sub if needed
#         self.create_subscription(Imu, '/imu', self._on_imu, qos_profile_sensor_data)

#         # ---- TF broadcaster ----
#         self.tf_br = TransformBroadcaster(self)

#         # state
#         self.last_imu: Imu | None = None
#         self.have_gps = False
#         self.have_imu = False
#         self.x = 0.0
#         self.y = 0.0
#         self.z = 0.0

#         self.get_logger().info(f'UTM zone={utm_zone} | frame_id={self.frame_id} | child={self.child_frame_id} | TF={self.broadcast_tf}')

#     def _on_gps(self, msg: GPSMessage):
#         lat = float(msg.latitude)
#         lon = float(msg.longitude)
#         # Support both camelCase and snake_case offsets depending on msg definition
#         e_off = float(getattr(msg, 'east_offset', getattr(msg, 'eastOffset', 0.0)))
#         n_off = float(getattr(msg, 'north_offset', getattr(msg, 'northOffset', 0.0)))

#         if lat == 0.0 and lon == 0.0:
#             self.x, self.y = 0.0, 0.0
#         else:
#             x_m, y_m = self.proj_utm(lon, lat)  # Proj takes (lon, lat)
#             self.x = float(x_m) - e_off
#             self.y = float(y_m) - n_off

#         self.z = float(getattr(msg, 'altitude', 0.0))
#         self.have_gps = True
#         self._try_publish()

#     def _on_imu(self, msg: Imu):
#         # Fix zero quaternion edge-case
#         if msg.orientation.w == 0.0 and msg.orientation.x == 0.0 and msg.orientation.y == 0.0 and msg.orientation.z == 0.0:
#             msg.orientation.w = 1.0
#         self.last_imu = msg
#         self.have_imu = True
#         self._try_publish()

#     def _try_publish(self):
#         if not (self.have_gps and self.have_imu and self.last_imu is not None):
#             return

#         now = self.get_clock().now().to_msg()

#         # Odometry message
#         odom = Odometry()
#         odom.header = Header()
#         odom.header.stamp = now
#         odom.header.frame_id = self.frame_id
#         odom.child_frame_id = self.child_frame_id
#         odom.pose.pose.position.x = self.x
#         odom.pose.pose.position.y = self.y
#         odom.pose.pose.position.z = self.z
#         odom.pose.pose.orientation = self.last_imu.orientation
#         self.odom_pub.publish(odom)

#         # TF (odom -> base_link)
#         if self.broadcast_tf:
#             t = TransformStamped()
#             t.header.stamp = now
#             t.header.frame_id = self.frame_id
#             t.child_frame_id = self.child_frame_id
#             t.transform.translation.x = self.x
#             t.transform.translation.y = self.y
#             t.transform.translation.z = self.z
#             t.transform.rotation = self.last_imu.orientation
#             self.tf_br.sendTransform(t)


# def main():
#     rclpy.init()
#     node = GPSIMUOdomWithTF()
#     try:
#         rclpy.spin(node)
#     except KeyboardInterrupt:
#         pass
#     finally:
#         node.destroy_node()
#         rclpy.shutdown()


# if __name__ == '__main__':
#     main()
#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data, QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy
from sensor_msgs.msg import Imu
from nav_msgs.msg import Odometry
from std_msgs.msg import Header
from morai_msgs.msg import GPSMessage
from pyproj import Proj

class GPSIMUToOdom(Node):
    def __init__(self):
        super().__init__('gps_imu_to_odom')
        self.declare_parameter('utm_zone', 52)
        self.declare_parameter('frame_id', 'odom')
        self.declare_parameter('child_frame_id', 'base_link')
        self.declare_parameter('reliability', 'best_effort')
        self.declare_parameter('depth', 10)

        self.declare_parameter('gps_timeout_sec', 1.0)
        self.declare_parameter('imu_timeout_sec', 1.0)
        self.declare_parameter('health_log_period_sec', 5.0)
        self.gps_timeout = float(self.get_parameter('gps_timeout_sec').value)
        self.imu_timeout = float(self.get_parameter('imu_timeout_sec').value)
        self.health_log_period = float(self.get_parameter('health_log_period_sec').value)

        self.last_gps_time = None
        self.last_imu_time = None
        self.gps_ok = False
        self.imu_ok = False
        self.system_ok = False
        self._last_health_log = self.get_clock().now()

        self.health_timer = self.create_timer(0.5, self._health_check)

        utm_zone = int(self.get_parameter('utm_zone').value)
        self.frame_id = str(self.get_parameter('frame_id').value)
        self.child_frame_id = str(self.get_parameter('child_frame_id').value)
        reliability = str(self.get_parameter('reliability').value).lower()
        depth = int(self.get_parameter('depth').value)

        self.proj = Proj(proj='utm', zone=utm_zone, ellps='WGS84', preserve_units=False)

        pub_qos = QoSProfile(depth=depth)
        pub_qos.reliability = QoSReliabilityPolicy.RELIABLE if reliability == 'reliable' else QoSReliabilityPolicy.BEST_EFFORT
        pub_qos.durability = QoSDurabilityPolicy.VOLATILE
        self.odom_pub = self.create_publisher(Odometry, '/odom', pub_qos)

        self.create_subscription(GPSMessage, '/gps', self.on_gps, qos_profile_sensor_data)
        self.create_subscription(Imu, '/imu', self.on_imu, qos_profile_sensor_data)

        self.have_gps = False; self.have_imu = False
        self.x = 0.0; self.y = 0.0; self.z = 0.0
        self.imu_last = None

    def on_gps(self, msg: GPSMessage):
        lat = float(msg.latitude); lon = float(msg.longitude)
        e_off = float(getattr(msg, 'east_offset', getattr(msg, 'eastOffset', 0.0)))
        n_off = float(getattr(msg, 'north_offset', getattr(msg, 'northOffset', 0.0)))
        if lat == 0.0 and lon == 0.0:
            self.x = self.y = 0.0
        else:
            x_m, y_m = self.proj(lon, lat)  # (lon, lat)
            self.x = float(x_m) - e_off
            self.y = float(y_m) - n_off
        self.z = float(getattr(msg, 'altitude', 0.0))
        self.have_gps = True
        self.last_gps_time = self.get_clock().now()
        if not self.gps_ok:
            self.gps_ok = True
            self.get_logger().info("GPS: OK (first message received)")
        self.publish_if_ready()

    def on_imu(self, msg: Imu):
        if msg.orientation.w == 0.0 and msg.orientation.x == 0.0 and msg.orientation.y == 0.0 and msg.orientation.z == 0.0:
            msg.orientation.w = 1.0
        self.imu_last = msg
        self.have_imu = True
        self.last_imu_time = self.get_clock().now()
        if not self.imu_ok:
            self.imu_ok = True
            self.get_logger().info("IMU: OK (first message received)")
        self.publish_if_ready()

    def publish_if_ready(self):
        if not (self.have_gps and self.have_imu and self.imu_last is not None):
            return
        now = self.get_clock().now().to_msg()
        odom = Odometry()
        odom.header = Header()
        odom.header.stamp = now
        odom.header.frame_id = self.frame_id
        odom.child_frame_id = self.child_frame_id
        odom.pose.pose.position.x = self.x
        odom.pose.pose.position.y = self.y
        odom.pose.pose.position.z = self.z
        odom.pose.pose.orientation = self.imu_last.orientation
        self.odom_pub.publish(odom)
    def _health_check(self):
        """주기적으로 GPS/IMU 최신성 점검 후 상태/전이 로그"""
        now = self.get_clock().now()
        # 최신성 판정
        gps_alive = self.last_gps_time is not None and (now - self.last_gps_time).nanoseconds * 1e-9 <= self.gps_timeout
        imu_alive = self.last_imu_time is not None and (now - self.last_imu_time).nanoseconds * 1e-9 <= self.imu_timeout

        # 상태 전이 로깅
        if self.gps_ok and not gps_alive:
            self.gps_ok = False
            self.get_logger().warning(f"GPS: STALE (> {self.gps_timeout:.2f}s no messages)")
        if (not self.gps_ok) and gps_alive and self.last_gps_time is not None:
            self.gps_ok = True
            self.get_logger().info("GPS: RECOVERED")

        if self.imu_ok and not imu_alive:
            self.imu_ok = False
            self.get_logger().warning(f"IMU: STALE (> {self.imu_timeout:.2f}s no messages)")
        if (not self.imu_ok) and imu_alive and self.last_imu_time is not None:
            self.imu_ok = True
            self.get_logger().info("IMU: RECOVERED")

        system_now_ok = gps_alive and imu_alive
        if system_now_ok != self.system_ok:
            self.system_ok = system_now_ok
            if self.system_ok:
                self.get_logger().info(f"SYSTEM: OK (gps_ok={gps_alive}, imu_ok={imu_alive})")
            else:
                self.get_logger().warning(f"SYSTEM: DEGRADED (gps_ok={gps_alive}, imu_ok={imu_alive})")

        # 주기 요약 로그도 call site 분리 (★ 핵심)
        if (now - self._last_health_log).nanoseconds * 1e-9 >= self.health_log_period:
            self._last_health_log = now
            msg = (f"Health: gps_ok={gps_alive}, imu_ok={imu_alive}, "
                f"age_gps={0.0 if self.last_gps_time is None else (now - self.last_gps_time).nanoseconds*1e-9:.3f}s, "
                f"age_imu={0.0 if self.last_imu_time is None else (now - self.last_imu_time).nanoseconds*1e-9:.3f}s")
            if system_now_ok:
                self.get_logger().info(msg)   # INFO call site
            else:
                self.get_logger().warning(msg)   # WARN call site

def main():
    rclpy.init(); node = GPSIMUToOdom()
    try: rclpy.spin(node)
    except KeyboardInterrupt: pass
    finally: node.destroy_node(); rclpy.shutdown()

if __name__ == '__main__':
    main()
