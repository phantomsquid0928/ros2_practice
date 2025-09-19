#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument, ExecuteProcess
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from ament_index_python.packages import get_package_share_directory

def generate_launch_description():
    # 패키지 share 경로 및 RViz 설정 파일
    subp_share = get_package_share_directory('sub_pjt2')
    rviz_config = os.path.join(subp_share, 'rviz', 'kcity_rviz.rviz')

    # rosbridge 인자
    # rb_addr_arg = DeclareLaunchArgument('rosbridge_address', default_value='127.0.0.1')
    # rb_port_arg = DeclareLaunchArgument('rosbridge_port', default_value='9090')
    # rb_addr = LaunchConfiguration('rosbridge_address')
    # rb_port = LaunchConfiguration('rosbridge_port')

    # --- Nodes (console_scripts 이름과 맞춰야 함) ---
    mgeo_pub = Node(package='sub_pjt2', executable='mgeo_pub', name='mgeo_pub', output='screen')
    gpsimu_parser = Node(package='sub_pjt2', executable='gpsimu_parser', name='gpsimu_parser', output='screen')
    mgeo_dijkstra_path = Node(package='sub_pjt2', executable='mgeo_dijkstra_path_2', name='mgeo_dijkstra_path', output='screen')
    # local_path_pub = Node(package='sub_pjt2', executable='local_path_pub', name='local_path_pub', output='screen')
    tf_pub = Node(package='sub_pjt2', executable='tf_pub', name='tf', output='screen')
    rviz2 = Node(package='rviz2', executable='rviz2', name='rviz2', arguments=['-d', rviz_config], output='screen')

    # rosbridge 서버를 노드로 직접 띄움(※ XML include 불필요)
    # rosbridge = Node(
    #     package='rosbridge_server',
    #     executable='rosbridge_websocket',
    #     name='rosbridge_websocket',
    #     parameters=[{'address': rb_addr, 'port': rb_port}],
    #     output='screen'
    # )

    # 외부 파이썬 스크립트(proxy)
    # ws_proxy_path = os.path.expanduser('~/ros2-ws/src/ws_proxy.py')
    # ws_proxy = ExecuteProcess(cmd=['python3', ws_proxy_path], output='screen')

    return LaunchDescription([
        # rb_addr_arg, rb_port_arg,
        mgeo_pub, gpsimu_parser, mgeo_dijkstra_path, 
        # local_path_pub, 
        tf_pub, rviz2,
        # rosbridge, ws_proxy,
    ])
