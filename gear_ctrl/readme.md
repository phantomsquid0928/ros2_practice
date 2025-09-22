# commands usage
* build
```bash
colcon build --packages-select \<package name> \
```
* runs bridge
```bash
ros2 launch rosbridge_server rosbridge_websocket_launch.xml
```
* runs my code
```
ros2 run myproject morai_pub 
```
* windows rviz2 related commands, run below on all cmd consoles
``` bat
set RMW_IMPLEMENTATION=rmw_fastrtps_cpp
rem Prefer using the same IP string that WSL uses (avoid mixing 127.0.0.1 vs LAN IP):
set ROS_DISCOVERY_SERVER=192.168.31.246:11811
set ROS_SUPER_CLIENT=1
rem Avoid the ROS “Improved Dynamic Discovery” knobs interfering with Fast-DDS DS:
set ROS_AUTOMATIC_DISCOVERY_RANGE=SYSTEM_DEFAULT
set ROS_LOCALHOST_ONLY=0
rem Make transports simple & cross-WSL: UDP only (no SHM)
set FASTDDS_BUILTIN_TRANSPORTS=UDPv4
```

* windows rviz2 pixi shell commands
```bat
pixi shell
call .\ros-.\local-setup.bat

"C:\pixi_ws\.pixi\envs\default\python.exe" "C:\pixi_ws\ros2-windows\tools\fastdds\fastdds.py" discovery -i 0 -t 0.0.0.0 -p 11811
```
* windows rviz2 related commands, run all over the wsl bash

``` bash
export RMW_IMPLEMENTATION=rmw_fastrtps_cpp
export ROS_DISCOVERY_SERVER=192.168.31.246:11811  
export ROS_SUPER_CLIENT=1
export ROS_AUTOMATIC_DISCOVERY_RANGE=SYSTEM_DEFAULT
unset ROS_LOCALHOST_ONLY
export FASTDDS_BUILTIN_TRANSPORTS=UDPv4
```
* windows rviz2 tf : if u dont run them, ull never see frames
```bash
ros2 run tf2_ros static_transform_publisher \
  --frame-id base_link --child-frame-id Lidar3D-3 \
  --x 1.20 --y 0.00 --z 1.70 --roll 0 --pitch 0 --yaw 0

ros2 run tf2_ros static_transform_publisher \
  --frame-id map --child-frame-id odom \
  --x 0 --y 0 --z 0 --roll 0 --pitch 0 --yaw 0
```

# routine
1. turn on bridge
2. turn on proxy
3. run ur project


# windows rviz2 routine
0. install fastdds with official guide : i will not comment them here
1. wsl : watch above 'all over' command, and apply them
2. cmd : watch above 'all over' command, apply them in pixi shell
3. cmd : run DS (ros discovery server) server (fastdds above)
4. run tfs in wsl to broadcast tf frames to windows