from launch import LaunchDescription
from launch_ros.actions import Node

def generate_launch_description():
    return LaunchDescription([
        Node(
            package='robot_localization',
            executable='navsat_transform_node',
            name='navsat_transform',
            output='screen',
            parameters=[{
                'frequency': 30.0,
                'sensor_timeout': 1.0,
                'publish_filtered_gps': True,
                'gps_config': [True, True, False,  # x, y, z
                               False, False, False, # roll, pitch, yaw
                               False, False, False, # vx, vy, vz
                               False, False, False, # vroll, vpitch, vyaw
                               False, False, False], # ax, ay, az
                'imu_config': [False, False, False,
                               True, True, True,
                               False, False, False,
                               False, False, False,
                               False, False, False],
                'world_frame': 'odom',
                'base_link_frame': 'base_link',
                'odom_frame': 'odom',
                'gps_topic': '/gps/fix',
                'imu_topic': '/imu/data',
                'wait_for_datum': True,
                'datum_lat': 36.138254,      # 기준 위도
                'datum_lon': -115.151616,    # 기준 경도
                'datum_alt': 0.0,
                'magnetic_declination_radians': 0.0,
            }],
            remappings=[
                ('gps/fix', '/gps'),          # 실제 GPS 토픽에 맞게 변경
                ('imu/data', '/imu'),         # 실제 IMU 토픽에 맞게 변경
            ]
        )
    ])
