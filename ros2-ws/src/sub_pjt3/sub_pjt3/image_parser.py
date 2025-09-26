#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import sys
import cv2
import numpy as np

import rclpy
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile,
    QoSReliabilityPolicy,
    QoSDurabilityPolicy,
)

from sensor_msgs.msg import CompressedImage


def make_qos_profile(depth: int, reliability: str) -> QoSProfile:
    """ROS2 QoS 프로파일 생성 유틸."""
    rel_map = {
        "reliable": QoSReliabilityPolicy.RELIABLE,
        "best_effort": QoSReliabilityPolicy.BEST_EFFORT,
    }
    rel_policy = rel_map.get(reliability.lower(), QoSReliabilityPolicy.BEST_EFFORT)

    return QoSProfile(
        depth=max(1, int(depth)),
        reliability=rel_policy,
        durability=QoSDurabilityPolicy.VOLATILE,
    )


class ImageParserNode(Node):
    """
    시뮬레이터/카메라에서 발행하는 JPEG 압축 이미지(CompressedImage)를 구독해
    OpenCV 창으로 표시하는 ROS2 노드.

    파라미터:
      - topic (string): 구독할 CompressedImage 토픽명 (기본: '/image_jpeg/compressed')
      - reliability (string): 'reliable' 또는 'best_effort' (기본: 'best_effort')
      - depth (int): QoS depth (기본: 2)
      - frame_skip (int): n 프레임마다 1프레임만 처리 (기본: 1 → 모두 처리)
      - resize_ratio (double): 윈도우 표시용 리사이즈 비율(0~1] (기본: 1.0)
      - show (bool): 창 표시 여부 (기본: true)
      - window_name (string): OpenCV 창 이름 (기본: 'image_parser')
    """

    def __init__(self):
        super().__init__("image_parser")

        # Declare parameters with defaults
        self.declare_parameter("topic", "/image_jpeg/compressed")
        self.declare_parameter("reliability", "best_effort")
        self.declare_parameter("depth", 2)
        self.declare_parameter("frame_skip", 1)
        self.declare_parameter("resize_ratio", 1.0)
        self.declare_parameter("show", True)
        self.declare_parameter("window_name", "image_parser")

        # Read parameters
        topic = self.get_parameter("topic").get_parameter_value().string_value
        reliability = self.get_parameter("reliability").get_parameter_value().string_value
        depth = self.get_parameter("depth").get_parameter_value().integer_value
        self.frame_skip = max(1, int(self.get_parameter("frame_skip").get_parameter_value().integer_value))
        self.resize_ratio = float(self.get_parameter("resize_ratio").get_parameter_value().double_value)
        self.show = bool(self.get_parameter("show").get_parameter_value().bool_value)
        self.window_name = self.get_parameter("window_name").get_parameter_value().string_value

        qos_profile = make_qos_profile(depth, reliability)

        self.get_logger().info(
            f"[ImageParserNode] Subscribing: topic={topic}, reliability={reliability}, depth={depth}"
        )
        self.get_logger().info(
            f"[ImageParserNode] frame_skip={self.frame_skip}, resize_ratio={self.resize_ratio}, show={self.show}"
        )

        self._frame_count = 0
        self._last_ok = False

        # Subscriber
        self.sub = self.create_subscription(
            CompressedImage, topic, self._cb_image, qos_profile
        )

        # OpenCV 창 준비
        if self.show:
            cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)

        # 주기적으로 창이 닫혔는지(키 입력 포함) 체크하는 타이머 (10ms)
        self.timer = self.create_timer(0.01, self._poll_key_if_show)

    def _cb_image(self, msg: CompressedImage):
        """
        콜백: CompressedImage(= JPEG 바이트)를 OpenCV BGR 이미지로 디코딩 → (옵션) 리사이즈 → 표시
        """
        self._frame_count += 1
        if (self._frame_count - 1) % self.frame_skip != 0:
            return  # 프레임 스킵

        try:
            # (1) bytes → np.uint8 1D array
            # np.frombuffer는 복사 없이 버퍼 뷰를 만들어 효율적
            np_arr = np.frombuffer(msg.data, dtype=np.uint8)

            # (2) JPEG → BGR (OpenCV 이미지)
            img_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            if img_bgr is None:
                if self._last_ok:
                    self.get_logger().warn("Failed to decode JPEG frame.")
                self._last_ok = False
                return
            self._last_ok = True

            # (옵션) 리사이즈
            if self.resize_ratio > 0.0 and self.resize_ratio != 1.0:
                h, w = img_bgr.shape[:2]
                new_w = max(1, int(w * self.resize_ratio))
                new_h = max(1, int(h * self.resize_ratio))
                img_bgr = cv2.resize(img_bgr, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

            # (3) 표시
            if self.show:
                cv2.imshow(self.window_name, img_bgr)

        except Exception as e:
            self.get_logger().error(f"Image callback error: {e}")

    def _poll_key_if_show(self):
        """창 표시 중이면 키 입력/창 이벤트를 처리. 'q'를 누르면 종료."""
        if not self.show:
            return
        # waitKey(1)로 이벤트 처리; 'q' 종료
        key = cv2.waitKey(1) & 0xFF
        if key == ord('q'):
            self.get_logger().info("Pressed 'q' → shutting down.")
            rclpy.shutdown()

    def destroy_node(self):
        # OpenCV 창 정리
        try:
            if self.show:
                cv2.destroyWindow(self.window_name)
        except Exception:
            pass
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = ImageParserNode()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        if rclpy.ok():
            rclpy.shutdown()


if __name__ == "__main__":
    main()
