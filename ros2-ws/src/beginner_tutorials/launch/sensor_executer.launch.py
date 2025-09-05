# sensor_executer.launch.py
# - rosbridge + 프록시 + (LiDAR/IMU/GPS/Camera) + static TF + (옵션)RViz
# - GUI 창 표시 문제 방지: DISPLAY 만 명시적으로 전달 (XAUTHORITY 제거)

from launch import LaunchDescription
from launch.actions import (
    DeclareLaunchArgument,
    ExecuteProcess,
    SetEnvironmentVariable,
    TimerAction,
)
from launch.conditions import IfCondition, UnlessCondition
from launch.substitutions import (
    LaunchConfiguration,
    PythonExpression,
    EnvironmentVariable,
    PathJoinSubstitution,
)
from launch_ros.actions import Node


def generate_launch_description():
    # ---------- 공통 인자 ----------
    rosbridge_addr   = DeclareLaunchArgument('rosbridge_addr',   default_value='127.0.0.1')
    rosbridge_port   = DeclareLaunchArgument('rosbridge_port',   default_value='9090')
    proxy_debug      = DeclareLaunchArgument('proxy_debug',      default_value='false')     # 'true'|'false'
    use_rviz         = DeclareLaunchArgument('use_rviz',         default_value='true')      # 'true'|'false'
    rviz_config      = DeclareLaunchArgument('rviz_config',      default_value='')          # ''이면 기본 실행

    # ---------- LiDAR 인자 (lidar_listener.py 파라미터에 맞춤) ----------
    lidar_topic        = DeclareLaunchArgument('lidar_topic',         default_value='/lidar3D')
    lidar_processing_hz= DeclareLaunchArgument('lidar_processing_hz', default_value='12.0')
    lidar_stride       = DeclareLaunchArgument('lidar_stride',        default_value='6')
    lidar_max_points   = DeclareLaunchArgument('lidar_max_points',    default_value='80000')
    lidar_max_age_ms   = DeclareLaunchArgument('lidar_max_age_ms',    default_value='300.0')
    lidar_use_numpy    = DeclareLaunchArgument('lidar_use_numpy',     default_value='true')

    map_frame   = DeclareLaunchArgument('map_frame',   default_value='map')
    lidar_frame = DeclareLaunchArgument('lidar_frame', default_value='Lidar3D-4')

    # ---------- 카메라 인자 (camera_img 노드) ----------
    camera_topic        = DeclareLaunchArgument('camera_topic',        default_value='/image_jpeg/compressed')
    camera_reliability  = DeclareLaunchArgument('camera_reliability',  default_value='best_effort')  # or 'reliable'
    camera_depth        = DeclareLaunchArgument('camera_depth',        default_value='1')            # 최신만
    camera_frame_skip   = DeclareLaunchArgument('camera_frame_skip',   default_value='2')
    camera_resize_ratio = DeclareLaunchArgument('camera_resize_ratio', default_value='0.35')
    camera_show         = DeclareLaunchArgument('camera_show',         default_value='false')        # 창 필요시 true
    camera_drop_ms      = DeclareLaunchArgument('camera_drop_ms',      default_value='1.0')
    camera_cv_threads   = DeclareLaunchArgument('camera_cv_threads',   default_value='1')

    # ---------- 출력 포맷/컬러 + (중요) DISPLAY 전달 ----------
    env_fmt    = SetEnvironmentVariable('RCUTILS_CONSOLE_OUTPUT_FORMAT', '[{severity}] [{name}]: {message}')
    env_color  = SetEnvironmentVariable('RCUTILS_COLORIZED_OUTPUT', '1')
    # 현재 셸의 DISPLAY 값을 런치 컨텍스트로 전달 (없어도 빈 값으로 안전)
    env_display = SetEnvironmentVariable('DISPLAY', EnvironmentVariable('DISPLAY', default_value=''))

    # ---------- rosbridge(websocket) ----------
    rosbridge = Node(
        package='rosbridge_server',
        executable='rosbridge_websocket',
        name='rosbridge_websocket',
        output='screen',
        parameters=[{
            'address': LaunchConfiguration('rosbridge_addr'),
            'port':    LaunchConfiguration('rosbridge_port'),
        }]
    )

    # ---------- ws_proxy.py (~/ros2-ws/src/ws_proxy.py) ----------
    proxy_path = PathJoinSubstitution([EnvironmentVariable('HOME'), 'ros2-ws', 'src', 'ws_proxy.py'])

    # 프록시에 타입/코얼레스 설정 전달 (필요 토픽 추가 가능)
    ws_proxy_types = (
        "/gps:sensor_msgs/NavSatFix,"
        "/imu:sensor_msgs/Imu,"
        "/imu/data:sensor_msgs/Imu,"
        "/image_jpeg/compressed:sensor_msgs/CompressedImage,"
        "/tf:tf2_msgs/TFMessage,"
        "/tf_static:tf2_msgs/TFMessage"
    )
    ws_proxy_coalesce     = "/lidar3D,/image_jpeg/compressed,/tf"
    ws_proxy_coalesce_hz  = "15"

    proxy_run = ExecuteProcess(
        cmd=['python3', proxy_path],
        output='screen',
        additional_env={
            'WS_PROXY_TYPES': ws_proxy_types,
            'WS_PROXY_COALESCE': ws_proxy_coalesce,
            'WS_PROXY_COALESCE_HZ': ws_proxy_coalesce_hz,
            # 'WS_PROXY_DEBUG': '1',  # 필요시 주석 해제
        },
        condition=UnlessCondition(LaunchConfiguration('proxy_debug')),
    )
    proxy_run_debug = ExecuteProcess(
        cmd=['python3', '-u', proxy_path],
        output='screen',
        additional_env={
            'WS_PROXY_TYPES': ws_proxy_types,
            'WS_PROXY_COALESCE': ws_proxy_coalesce,
            'WS_PROXY_COALESCE_HZ': ws_proxy_coalesce_hz,
            'WS_PROXY_DEBUG': '1',
            'PYTHONUNBUFFERED': '1',
        },
        condition=IfCondition(LaunchConfiguration('proxy_debug')),
    )
    # rosbridge가 먼저 뜬 뒤 프록시 시작(1초 지연)
    start_proxy = TimerAction(period=1.0, actions=[proxy_run, proxy_run_debug])

    # ---------- LiDAR Listener ----------
    lidar_listener = Node(
        package='beginner_tutorials',
        executable='lidar_listener',
        name='lidar_listener',
        output='screen',
        parameters=[{
            'topic':          LaunchConfiguration('lidar_topic'),
            'processing_hz':  LaunchConfiguration('lidar_processing_hz'),
            'stride':         LaunchConfiguration('lidar_stride'),
            'max_points':     LaunchConfiguration('lidar_max_points'),
            'max_age_ms':     LaunchConfiguration('lidar_max_age_ms'),
            'use_numpy':      LaunchConfiguration('lidar_use_numpy'),
            # 'fields': ['x','y','z'],  # 필요시 지정
        }],
    )

    # ---------- IMU / GPS Listener ----------
    imu_listener = Node(
        package='beginner_tutorials',
        executable='imu_data_listener',
        name='imu_data_listener',
        output='screen',
    )
    gps_listener = Node(
        package='beginner_tutorials',
        executable='gps_data_listener',
        name='gps_data_listener',
        output='screen',
    )

    # ---------- Camera Node (DISPLAY만 명시 전달) ----------
    camera_node = Node(
        package='beginner_tutorials',
        executable='camera_img',
        name='camera_img',
        output='screen',
        parameters=[{
            'topic':         LaunchConfiguration('camera_topic'),
            'reliability':   LaunchConfiguration('camera_reliability'),
            'depth':         LaunchConfiguration('camera_depth'),
            'frame_skip':    LaunchConfiguration('camera_frame_skip'),
            'resize_ratio':  LaunchConfiguration('camera_resize_ratio'),
            'show':          LaunchConfiguration('camera_show'),
            'drop_if_older_ms':  LaunchConfiguration('camera_drop_ms'),
            'cv_threads':        LaunchConfiguration('camera_cv_threads'),
        }],
        additional_env={   # ★ 창 표시 위해 DISPLAY만 전달
            'DISPLAY': EnvironmentVariable('DISPLAY', default_value=''),
        },
    )

    # ---------- static TF (map -> Lidar) ----------
    static_tf = Node(
        package='tf2_ros',
        executable='static_transform_publisher',
        name='map_to_lidar_static_tf',
        arguments=[
            '0', '0', '0', '0', '0', '0', '1',
            LaunchConfiguration('map_frame'),
            LaunchConfiguration('lidar_frame'),
        ],
        output='screen'
    )

    # ---------- RViz2 (DISPLAY 있고 use_rviz==true 일 때만) ----------
    rviz_with_cfg = ExecuteProcess(
        cmd=['rviz2', '-d', LaunchConfiguration('rviz_config')],
        output='screen',
        additional_env={  # ★ RViz에도 DISPLAY 전달
            'DISPLAY': EnvironmentVariable('DISPLAY', default_value=''),
        },
        condition=IfCondition(PythonExpression([
            "'", LaunchConfiguration('use_rviz'), "' == 'true' and ",
            "'", EnvironmentVariable('DISPLAY', default_value=''), "' != '' and ",
            "'", LaunchConfiguration('rviz_config'), "' != ''",
        ]))
    )
    rviz_default = ExecuteProcess(
        cmd=['rviz2'],
        output='screen',
        additional_env={
            'DISPLAY': EnvironmentVariable('DISPLAY', default_value=''),
        },
        condition=IfCondition(PythonExpression([
            "'", LaunchConfiguration('use_rviz'), "' == 'true' and ",
            "'", EnvironmentVariable('DISPLAY', default_value=''), "' != '' and ",
            "'", LaunchConfiguration('rviz_config'), "' == ''",
        ]))
    )

    return LaunchDescription([
        # ----- 인자 선언 -----
        rosbridge_addr, rosbridge_port, proxy_debug,
        use_rviz, rviz_config,
        lidar_topic, lidar_processing_hz, lidar_stride, lidar_max_points, lidar_max_age_ms, lidar_use_numpy,
        map_frame, lidar_frame,
        camera_topic, camera_reliability, camera_depth,
        camera_frame_skip, camera_resize_ratio, camera_show, camera_drop_ms, camera_cv_threads,

        # ----- 환경 변수(먼저 적용) -----
        env_fmt, env_color,
        env_display,

        # ----- 실행 -----
        rosbridge,
        start_proxy,
        lidar_listener,
        imu_listener, gps_listener,
        camera_node,
        static_tf,
        rviz_with_cfg, rviz_default,
    ])
