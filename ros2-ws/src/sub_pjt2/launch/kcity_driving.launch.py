from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration, PathJoinSubstitution
from launch_ros.actions import Node
from launch_ros.substitutions import FindPackageShare

def generate_launch_description():
    pkg = LaunchConfiguration('pkg')

    return LaunchDescription([
        DeclareLaunchArgument('pkg', default_value='sub_pjt2',
            description='Package that contains the executable'),
        
        Node(package=pkg, executable='local_path_pub', name='local_path_pub', output='screen'),
        Node(package=pkg, executable='pure_pursuit', name='pure_pursuit', output='screen'),
        Node(package=pkg, executable='tf_pub', name='tf_pub', output='screen'),
    ])