# **프로젝트 '무면허운전' 기술 매뉴얼**

> **프로젝트명**: 무면허 운전 [자율주행 자동차 시뮬레이션]
>
> **문서 버전**: 1.4 (시연 시나리오 추가 및 최종 검토)
>
> **최종 수정일**: 2025-09-29
>
> **작성자**: 김영우

-----

## **1. 문서 개요 (Introduction)**

### **1.1. 프로젝트 목적**

본 프로젝트는 MORAI 시뮬레이터와 ROS 2를 기반으로 자율주행 자동차의 핵심 기능을 통합 구현하는 것을 목표로 한다. 실제 도로와 유사한 가상 환경에서 센서 인지, 경로 계획, 차량 제어 알고리즘을 개발하고, **Rviz 등 ROS 2 기본 도구를 활용하여 주행 상태를 시각화하고 검증한다.**

### **1.2. 시스템 핵심 기능 및 범위**

  * **자율주행 시뮬레이션**: MORAI 시뮬레이터와 ROS 2를 연동하여 주행 환경 재현 및 성능 검증
  * **다중 센서 융합**: Camera, GPS, IMU, LiDAR 데이터의 종합적 활용
  * **장애물 인식 및 경로 계획**: 센서 기반 장애물 탐지 및 실시간 최적 경로 생성
  * **주행 제어**: 경로 계획에 따른 속도, 조향 등 차량의 종/횡 방향 제어
  * **주행 데이터 시각화**: Rviz를 활용한 센서 데이터 및 알고리즘 결과 실시간 모니터링

-----

## **2. 시스템 요구사항 (Prerequisites)**

### **2.1. 하드웨어 요구사항**

  * **개발 PC**:
      * CPU: Intel i7 이상
      * RAM: 16GB 이상
      * GPU: NVIDIA RTX 2060 이상 (MORAI 시뮬레이터 구동용)

### **2.2. 소프트웨어 요구사항**

  * **OS**: Ubuntu 22.04 LTS (VirtualBox 등 가상 머신 환경 포함)
  * **시뮬레이터**: Morai SIM
  * **ROS**: ROS 2 Humble Hawksbill
  * **프로그래밍 언어**:
      * C++ 11 (g++ 11.4.0)
      * Python 3.10.12
  * **개발 도구 및 라이브러리**:
      * Git
      * Visual Studio Code
      * MobaXterm Personal Ed v25.2 (SSH 접속 도구)
      * websockets (Python 라이브러리)

-----

## **3. 시스템 아키텍처 (System Architecture)**

### **3.1. 전체 구성도**

  ![ros2 node graph](./nodes.png)

  * **데이터 흐름**:
    1.  **MORAI SIM**: 가상 환경에서 ROS 1 형식 기반의 센서 데이터를 WebSocket으로 전송
    2.  **메시지 프록시**: MORAI가 보낸 ROS 1 형식 메시지를 ROS 2 형식으로 실시간 변환 (포트 9091 → 9090)
    3.  **ROS 2 rosbridge\_server**: 변환된 메시지를 수신하여 ROS 2 토픽(Topic)으로 발행
    4.  **인지/판단/제어 모듈 (ROS 2 Nodes)**: 토픽을 구독/발행하며 자율주행 로직 수행
    5.  **ROS 2 -\> MORAI SIM**: 제어 명령 또한 프록시와 `rosbridge`를 통해 시뮬레이터로 전송
    6.  **시각화 (Rviz2)**: ROS 2 토픽 데이터를 시각화하여 실시간 모니터링

-----

## **4. ROS 1 → ROS 2 포팅 및 연동 가이드**

본 섹션은 MORAI 시뮬레이터(ROS 1 기반)와 ROS 2 시스템을 연동하고, 기존 ROS 1 코드를 ROS 2로 마이그레이션하는 절차를 기술한다.

### **4.1. 주요 변경 사항 요약**

| 구분 | ROS 1 (기존) | ROS 2 (변경) | 핵심 내용 |
| :--- | :--- | :--- | :--- |
| 빌드 시스템 | Catkin | Colcon | `ament_cmake` / `ament_python` 기반으로 변경 |
| 클라이언트 라이브러리 | `roscpp`, `rospy` | `rclcpp`, `rclpy` | 객체 지향적 API로 전면 개편 |
| 런치 파일 | `.launch` (XML) | `.launch.py` (Python) | Python 스크립트 기반으로 변경 |

### **4.2. 코드 마이그레이션 절차**

  * **`package.xml` 수정**: `<package format="3">`으로 변경, `ament_cmake` 의존성 추가, `<depend>` 태그 사용.
  * **`CMakeLists.txt` 수정**: `find_package(ament_cmake REQUIRED)`, `ament_target_dependencies` 사용, `install` 구문 추가.
  * **C++/Python 코드 변환**: `ros::NodeHandle` -\> `rclcpp::Node` 상속 구조로 변경 등 ROS 2 API에 맞게 코드 수정.

### **4.3. 메시지 호환성을 위한 프록시 서버 적용**

본 시스템은 ROS 1 형식으로 메시지를 전송하는 MORAI 시뮬레이터와 ROS 2 `rosbridge_server` 간의 호환성 문제를 해결하기 위해 Python 기반의 메시지 변환 프록시를 사용한다.

  * **실행 구조**:
      * `MORAI Simulator (Client)` → `Proxy (9091)` → `ROS 2 rosbridge_server (9090)`
  * **프록시의 주요 역할**:
    1.  **Header 변환**: ROS 1의 `Header`(`seq`, `stamp.secs`)를 ROS 2 `Header`(`stamp.sec`, `stamp.nanosec`) 형식으로 실시간 변환.
    2.  **비표준 필드 제거**: MORAI가 전송하는 메시지 중 ROS 2 표준 메시지 정의에 없는 필드(예: `EgoVehicleStatus.lateral_offset`)를 동적으로 제거하여 `rosbridge_server`의 파싱 오류 방지.
    3.  **타입 문자열 보정**: `pkg/Type` 형식을 `pkg/msg/Type`으로 정규화.
  * **실행 환경**:
      * 프록시 스크립트는 ROS 2 Humble 환경이 활성화(`source`)된 터미널에서 실행되어야 한다. 이는 ROS 2 메시지 정의를 동적으로 조회하기 위함이다.

-----

## **5. 개발 환경 구축 및 실행 (Host PC 기준)**

### **5.1. 개발 환경 구축**

1.  **Git 저장소에서 소스 코드 클론**
    ```bash
    mkdir -p ~/ros2_ws/src
    cd ~/ros2_ws/src
    git clone [프로젝트 저장소 주소]
    ```
2.  **ROS 2 및 Python 의존성 설치**
      * `rosdep`을 사용하여 `package.xml`에 명시된 모든 의존성을 설치한다.
    <!-- end list -->
    ```bash
    cd ~/ros2_ws
    sudo apt-get update
    rosdep install -i --from-path src --rosdistro humble -y
    ```
      * 프록시 스크립트에 필요한 `websockets` 라이브러리를 설치한다.
    <!-- end list -->
    ```bash
    pip install websockets
    ```

### **5.2. ROS 2 패키지 빌드**

  * Workspace 최상단에서 `colcon`을 사용하여 전체 패키지를 빌드한다.
    ```bash
    cd ~/ros2_ws
    colcon build
    ```

### **5.3. 시스템 실행 순서**

1.  **ROS 2 `rosbridge_server` 실행**
      * 터미널 1: ROS 2 환경 활성화 후 `rosbridge` 실행
    <!-- end list -->
    ```bash
    source ~/ros2_ws/install/setup.bash
    ros2 launch rosbridge_server rosbridge_websocket_launch.xml port:=9090
    ```
2.  **메시지 변환 프록시 실행**
      * 터미널 2: ROS 2 환경 활성화 후 프록시 스크립트 실행
    <!-- end list -->
    ```bash
    source ~/ros2_ws/install/setup.bash
    python /path/to/your/proxy_script.py
    ```
3.  **자율주행 노드 실행**
      * 터미널 3: ROS 2 환경 활성화 후 메인 런치 파일 실행
    <!-- end list -->
    ```bash
    source ~/ros2_ws/install/setup.bash
    ros2 launch [패키지명] [런치파일명].launch.py
    ```
4.  **Rviz 실행 및 시각화**
      * 터미널 4: Rviz 실행
    <!-- end list -->
    ```bash
    source ~/ros2_ws/install/setup.bash
    rviz2 -d /path/to/your_config.rviz
    ```

-----

## **6. 테스트 및 검증 (Testing & Verification)**

### **6.1. 테스트 시나리오**

  * **시나리오 1: 장애물 인식 및 정지/회피**: 전방에 정적/동적 장애물이 나타났을 때 차량이 안전하게 정지하거나 회피하는지 검증
  * **시나리오 2: 차선 유지 주행**: 곡선 및 직선 구간에서 차선을 이탈하지 않고 안정적으로 주행하는지 검증
  * **시나리오 3: Rviz 시각화 검증**: Rviz에 표시되는 차량의 위치, 센서 데이터, 인지 결과가 시뮬레이터 상황과 일치하는지 확인

-----

## **7. 시연 시나리오**

본 시나리오는 제3자가 매뉴얼을 보고 시스템을 구동 및 시연할 수 있도록 상세한 행동 절차를 안내한다.

**사전 준비**: `5. 개발 환경 구축 및 실행` 항목에 따라 모든 컴포넌트가 정상적으로 빌드 및 실행된 상태여야 한다. (4개의 터미널이 모두 실행 중)

1.  **Morai 시뮬레이터 준비**

      * Morai 시뮬레이터를 실행하고 시연에 사용할 맵(예: K-City)을 로드한다.
      * ROS 통신 접속 주소를 `ws://127.0.0.1:9091` (프록시 서버)로 설정하고 시뮬레이터를 시작한다.

2.  **차량 초기 위치 설정**

      * 실행된 Rviz 화면으로 이동한다.
      * 화면 상단의 툴바에서 **'2D Pose Estimate'** 버튼을 클릭한다.
      * Rviz 맵 상에서 차량을 위치시키고 싶은 지점을 클릭하고, 드래그하여 차량의 초기 진행 방향을 설정한다.
      * Morai 시뮬레이터 화면에서 차량이 해당 위치와 방향으로 즉시 이동하는지 확인한다.

3.  **자율주행 목표 지점 설정**

      * Rviz 툴바에서 **'Nav2 Goal'** 버튼을 클릭한다.
      * 맵 상에서 차량이 최종적으로 도착할 목적지를 클릭하고, 드래그하여 목표 방향을 설정한다.

4.  **시연 확인**

      * 목표 설정 즉시 Rviz 맵 상에 전역 경로(Global Path)와 지역 경로(Local Path)가 표시되는 것을 확인한다.
      * Morai 시뮬레이터 화면에서 차량이 생성된 경로를 따라 실제로 주행을 시작하는지 확인한다.
      * 주행 중 Rviz에 표시되는 LiDAR 센서 데이터, 인지된 장애물, 차량의 위치가 시뮬레이터와 일치하는지 확인하며 시연을 진행한다.

-----

## **8. 트러블슈팅 (Troubleshooting)**

  * **문제 1: 프록시 스크립트 실행 시 `rosidl_runtime_py` 오류**
      * **원인**: ROS 2 환경이 활성화되지 않음.
      * **해결**: 스크립트 실행 전 `source ~/ros2_ws/install/setup.bash` 명령을 반드시 실행한다.
  * **문제 2: MORAI 시뮬레이터 연결 실패**
      * **원인**: 프록시 서버 또는 `rosbridge_server`가 실행되지 않았거나, 포트 번호 설정이 잘못됨.
      * **해결**: 실행 순서(rosbridge -\> 프록시)를 확인하고, MORAI의 접속 주소가 프록시의 `LISTEN_PORT`(9091)로 올바르게 설정되었는지 확인한다.

-----

## **9. 부록 (Appendix)**

### **9.1. 팀 및 역할**

  * **이성준 (팀장)**:
  * **김서영**:
  * **어은지**:
  * **오승훈**:
  * **곽승준**:
  * **김영우**:

### **9.2. 참고 자료**

  * **ROS 2 Humble 공식 문서**: [https://docs.ros.org/en/humble/index.html](https://docs.ros.org/en/humble/index.html)
  * **MORAI Simulator 매뉴얼**: (링크가 있다면 기재)
  * **rosbridge\_suite 문서**: [https://github.com/RobotWebTools/rosbridge\_suite](https://github.com/RobotWebTools/rosbridge_suite)