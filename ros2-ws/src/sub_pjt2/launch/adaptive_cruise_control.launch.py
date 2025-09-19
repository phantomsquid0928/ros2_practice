# adaptive_cruise_control.launch.py
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    # 패키지명: ROS2 쪽 패키지명을 기본값으로 설정 (필요시 실행 시 pkg:=ssafy_2 로 변경)
    pkg = LaunchConfiguration('pkg')

    # RViz2 설정 파일
    rviz_cfg = PathJoinSubstitution([
        FindPackageShare(pkg), 'rviz', 'kcity_rviz.rviz'
    ])

    return LaunchDescription([
        DeclareLaunchArgument('pkg', default_value='sub_pjt2',
                              description='Package that contains the executables (e.g., sub_pjt2 or ssafy_2)'),

        Node(package=pkg, executable='mgeo_pub',          name='mgeo_pub',          output='screen'),
        Node(package=pkg, executable='gpsimu_parser',     name='gpsimu_parser',     output='screen'),
        # Node(package=pkg, executable='global_path_pub',   name='global_path_pub',   output='screen'),
        Node(package=pkg, executable='local_path_pub',    name='local_path_pub',    output='screen'),
        Node(package=pkg, executable='acc',               name='ACC',               output='screen'),
        Node(package=pkg, executable='tf_pub',            name='tf',                output='screen'),

        # RViz2
        # Node(package='rviz2', executable='rviz2', name='rviz2',
        #      arguments=['-d', rviz_cfg], output='screen'),
    ])
