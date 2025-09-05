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
# routine
1. turn on bridge
2. turn on proxy
3. run ur project