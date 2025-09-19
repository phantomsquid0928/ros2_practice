#!/usr/bin/env python3
# -*- coding: utf-8 -*-

"""
path_maker (ROS2 / rclpy)
- /odom(nav_msgs/Odometry) 을 구독하여, 이전 저장 지점과의 거리가 0.5 m 이상일 때
  (x, y, z=0.0) 를 탭 구분 텍스트로 파일에 순차 저장합니다.

Parameters
----------
pkg_name : str = 'ssafy_2'
    기록 파일을 둘 패키지 이름 (share/<pkg_name>/path/ 에 저장)
path_name : str = 'make_path'
    기록 파일 이름(확장자 없이). 실제 파일명은 <path_name>.txt
distance_threshold_m : float = 0.5
    몇 m 이상 이동했을 때 저장할지
append : bool = False
    True면 이어쓰기, False면 새로쓰기

출력 위치
---------
<package_share_dir>/<path_name>.txt  (기본: share/ssafy_2/make_path.txt)
패키지 share/path 가 없다면 자동 생성합니다.
"""

import os
import math
from typing import Optional

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy

from nav_msgs.msg import Odometry

try:
    # 패키지 share 디렉터리 얻기 (colcon 설치 패키지 기준)
    from ament_index_python.packages import get_package_share_directory
except Exception:
    get_package_share_directory = None


class PathMaker(Node):
    def __init__(self):
        super().__init__('path_maker')

        # ===== Parameters =====
        self.declare_parameter('pkg_name', 'ssafy_2')
        self.declare_parameter('path_name', 'make_path')
        self.declare_parameter('distance_threshold_m', 0.5)
        self.declare_parameter('append', False)

        pkg_name = str(self.get_parameter('pkg_name').value)
        path_name = str(self.get_parameter('path_name').value)
        self.dist_thr = float(self.get_parameter('distance_threshold_m').value)
        append = bool(self.get_parameter('append').value)

        # ===== Output path 준비 =====
        out_dir = None
        if get_package_share_directory is not None:
            try:
                share_dir = get_package_share_directory(pkg_name)
                out_dir = os.path.join(share_dir, 'path')
            except Exception:
                # 패키지를 못 찾는 경우, 현재 경로로 폴백
                out_dir = os.path.join(os.getcwd(), 'path')
        else:
            out_dir = os.path.join(os.getcwd(), 'path')

        os.makedirs(out_dir, exist_ok=True)
        self.out_path = os.path.join(out_dir, f'{path_name}.txt')

        mode = 'a' if append else 'w'
        self._fp = open(self.out_path, mode, encoding='utf-8')
        self.get_logger().info(
            f"[PathMaker] writing to: {self.out_path} (append={append})  thr={self.dist_thr:.2f} m"
        )

        # ===== QoS & Subscriber =====
        qos = QoSProfile(depth=10)
        qos.reliability = QoSReliabilityPolicy.BEST_EFFORT
        qos.durability = QoSDurabilityPolicy.VOLATILE

        self.create_subscription(Odometry, '/odom', self._odom_cb, qos)

        # ===== State =====
        self._have_prev: bool = False
        self._prev_x: float = 0.0
        self._prev_y: float = 0.0

        # 종료 훅: 파일 닫기
        self.add_on_set_parameters_callback(self._on_param_change)

    # 파라미터 변경에 반응할 일은 없지만, 예외로 파일 핸들 보호
    def _on_param_change(self, params):
        return rclpy.parameter.SetParametersResult(successful=True)

    def _odom_cb(self, msg: Odometry):
        # 현재 위치 추출 (map 기준이라고 가정; frame은 메시지 제공측에 따름)
        x = float(msg.pose.pose.position.x)
        y = float(msg.pose.pose.position.y)
        z = 0.0  # 요구사항대로 0.0 고정 기록

        if not self._have_prev:
            # 최초 값 기록
            self._write_point(x, y, z)
            self._prev_x, self._prev_y = x, y
            self._have_prev = True
            return

        # 현재와 이전 저장 지점 간 거리
        dist = math.hypot(x - self._prev_x, y - self._prev_y)

        if dist >= self.dist_thr:
            self._write_point(x, y, z)
            self._prev_x, self._prev_y = x, y

    def _write_point(self, x: float, y: float, z: float):
        line = f"{x}\t{y}\t{z}\n"
        try:
            self._fp.write(line)
            self._fp.flush()
        except Exception as e:
            self.get_logger().error(f"write failed: {e}")
        else:
            self.get_logger().info(f"save: x={x:.3f}, y={y:.3f}, z={z:.3f}")

    def destroy_node(self):
        try:
            if hasattr(self, "_fp") and self._fp:
                self._fp.close()
        except Exception:
            pass
        super().destroy_node()


def main(args: Optional[list] = None):
    rclpy.init(args=args)
    node = PathMaker()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
