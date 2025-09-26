#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import cv2
import numpy as np
import threading

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy, HistoryPolicy
from sensor_msgs.msg import CompressedImage


def make_qos_latest() -> QoSProfile:
    # 큐를 쌓지 않도록 KEEP_LAST=1, BEST_EFFORT, VOLATILE
    return QoSProfile(
        history=HistoryPolicy.KEEP_LAST,
        depth=1,
        reliability=QoSReliabilityPolicy.BEST_EFFORT,
        durability=QoSDurabilityPolicy.VOLATILE,
    )


class ImageParserHSVNode(Node):
    """
    CompressedImage → (콜백) 최신 바이트만 저장 → (타이머) 최신만 디코딩/표시
    BGR와 HSV(시각화는 HSV→BGR) 이미지를 가로나 세로로 합쳐서 보여줌.
    """

    def __init__(self):
        super().__init__("image_parser_hsv")

        # 파라미터
        self.declare_parameter("topic", "/image_jpeg/compressed")
        self.declare_parameter("display_fps", 30.0)         # 표시 주파수(Hz)
        self.declare_parameter("resize_ratio", 1.0)         # 표시 리사이즈
        self.declare_parameter("concat_axis", "h")          # 'h' 또는 'v'
        self.declare_parameter("show", True)
        self.declare_parameter("window_name", "image_parser_hsv")
        self.declare_parameter("frame_skip_display", 1)     # 표시 프레임 스킵(타이머 쪽)

        topic = self.get_parameter("topic").get_parameter_value().string_value
        self.display_fps = float(self.get_parameter("display_fps").get_parameter_value().double_value)
        self.resize_ratio = float(self.get_parameter("resize_ratio").get_parameter_value().double_value)
        self.concat_axis = (self.get_parameter("concat_axis").get_parameter_value().string_value or "h").lower()
        self.show = bool(self.get_parameter("show").get_parameter_value().bool_value)
        self.window_name = self.get_parameter("window_name").get_parameter_value().string_value
        self.frame_skip_display = max(1, int(self.get_parameter("frame_skip_display").get_parameter_value().integer_value))

        if self.concat_axis not in ("h", "v"):
            self.get_logger().warn("concat_axis must be 'h' or 'v'; fallback to 'h'")
            self.concat_axis = "h"

        self.get_logger().info(
            f"[ImageParserHSV] topic={topic}, display_fps={self.display_fps}, "
            f"resize_ratio={self.resize_ratio}, concat_axis={self.concat_axis}, "
            f"show={self.show}, frame_skip_display={self.frame_skip_display}"
        )

        # 최신 프레임 바이트 버퍼 (ring size = 1)
        self._lock = threading.Lock()
        self._last_bytes = None
        self._disp_count = 0

        # 구독 (큐가 쌓이지 않도록 QoS depth=1)
        self.sub = self.create_subscription(CompressedImage, topic, self._cb_bytes, make_qos_latest())

        # OpenCV 창
        if self.show:
            cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)

        # 디스플레이 타이머: 최신만 디코드/표시
        period = 1.0 / max(1.0, self.display_fps)
        self.timer = self.create_timer(period, self._display_tick)

    # 콜백: 디코딩하지 말고 바이트만 최신으로 교체
    def _cb_bytes(self, msg: CompressedImage):
        with self._lock:
            self._last_bytes = bytes(msg.data)

    # 타이머: 최신 바이트만 꺼내서 디코드/표시
    def _display_tick(self):
        self._disp_count += 1
        if (self._disp_count - 1) % self.frame_skip_display != 0:
            # 표시 스킵으로 연산량 조절
            if self.show:
                cv2.waitKey(1)
            return

        with self._lock:
            data = self._last_bytes
            self._last_bytes = None  # 같은 프레임을 중복 처리하지 않도록 비움

        if data is None:
            if self.show:
                cv2.waitKey(1)
            return

        try:
            # bytes → np.uint8 → BGR
            np_arr = np.frombuffer(data, dtype=np.uint8)
            img_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            if img_bgr is None:
                return

            # BGR → HSV → 시각화용 HSV→BGR
            img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)
            img_hsv_vis = cv2.cvtColor(img_hsv, cv2.COLOR_HSV2BGR)

            # 리사이즈
            if self.resize_ratio > 0.0 and self.resize_ratio != 1.0:
                h, w = img_bgr.shape[:2]
                new_size = (max(1, int(w * self.resize_ratio)), max(1, int(h * self.resize_ratio)))
                img_bgr = cv2.resize(img_bgr, new_size, interpolation=cv2.INTER_LINEAR)
                img_hsv_vis = cv2.resize(img_hsv_vis, new_size, interpolation=cv2.INTER_LINEAR)

            # 합치기
            if self.concat_axis == "h":
                img_concat = np.concatenate([img_bgr, img_hsv_vis], axis=1)
            else:
                img_concat = np.concatenate([img_bgr, img_hsv_vis], axis=0)

            if self.show:
                cv2.imshow(self.window_name, img_concat)
                # UI 이벤트 처리 및 ‘q’ 종료
                key = cv2.waitKey(1) & 0xFF
                if key == ord('q'):
                    self.get_logger().info("Pressed 'q' → shutting down.")
                    rclpy.shutdown()

        except Exception as e:
            self.get_logger().error(f"display_tick error: {e}")

    def destroy_node(self):
        try:
            if self.show:
                cv2.destroyWindow(self.window_name)
        except Exception:
            pass
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = ImageParserHSVNode()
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
