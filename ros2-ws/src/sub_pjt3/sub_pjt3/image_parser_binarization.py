#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import cv2
import numpy as np
import threading

import rclpy
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile,
    QoSReliabilityPolicy,
    QoSDurabilityPolicy,
    HistoryPolicy,
)
from sensor_msgs.msg import CompressedImage


def make_qos_latest() -> QoSProfile:
    """큐가 쌓이지 않도록 최신 프레임만 유지하는 QoS"""
    return QoSProfile(
        history=HistoryPolicy.KEEP_LAST,
        depth=1,
        reliability=QoSReliabilityPolicy.BEST_EFFORT,
        durability=QoSDurabilityPolicy.VOLATILE,
    )


class ImageParserBinarizationNode(Node):
    """
    CompressedImage(JPEG) → (콜백) 최신 바이트만 저장 → (타이머) 디코드/HSV/색범위/마스크 결합/표시
    - 노란/흰 차선 HSV 범위를 inRange로 추출
    - 두 마스크 OR 결합 → 원본 위에 적용
    - 원본과 결과 이미지를 가로나 세로로 합쳐 시각화
    """

    def __init__(self):
        super().__init__("image_parser_binarization")

        # -------- Parameters --------
        self.declare_parameter("topic", "/image_jpeg/compressed")
        self.declare_parameter("display_fps", 30.0)
        self.declare_parameter("resize_ratio", 1.0)
        self.declare_parameter("concat_axis", "h")          # 'h' | 'v'
        self.declare_parameter("show", True)
        self.declare_parameter("window_name", "image_parser_binarization")
        self.declare_parameter("frame_skip_display", 1)

        # HSV ranges (튜닝용 파라미터: 리스트[H,S,V])
        # White: 채도 낮고 명도 높은 영역
        self.declare_parameter("lower_wlane", [0, 0, 200])
        self.declare_parameter("upper_wlane", [180, 40, 255])
        # Yellow: 노란색 영역
        self.declare_parameter("lower_ylane", [15, 80, 80])
        self.declare_parameter("upper_ylane", [40, 255, 255])

        topic = self.get_parameter("topic").get_parameter_value().string_value
        self.display_fps = float(self.get_parameter("display_fps").get_parameter_value().double_value)
        self.resize_ratio = float(self.get_parameter("resize_ratio").get_parameter_value().double_value)
        self.concat_axis = (self.get_parameter("concat_axis").get_parameter_value().string_value or "h").lower()
        self.show = bool(self.get_parameter("show").get_parameter_value().bool_value)
        self.window_name = self.get_parameter("window_name").get_parameter_value().string_value
        self.frame_skip_display = max(1, int(self.get_parameter("frame_skip_display").get_parameter_value().integer_value))

        lower_wlane = np.array(self.get_parameter("lower_wlane").get_parameter_value().double_array_value or [], dtype=np.float64)
        upper_wlane = np.array(self.get_parameter("upper_wlane").get_parameter_value().double_array_value or [], dtype=np.float64)
        lower_ylane = np.array(self.get_parameter("lower_ylane").get_parameter_value().double_array_value or [], dtype=np.float64)
        upper_ylane = np.array(self.get_parameter("upper_ylane").get_parameter_value().double_array_value or [], dtype=np.float64)

        # 파라미터가 int 배열일 수도 있고 double일 수도 있어 캐스팅
        self.lower_wlane = np.array(lower_wlane, dtype=np.uint8) if lower_wlane.size else np.array([0, 0, 200], dtype=np.uint8)
        self.upper_wlane = np.array(upper_wlane, dtype=np.uint8) if upper_wlane.size else np.array([180, 40, 255], dtype=np.uint8)
        self.lower_ylane = np.array(lower_ylane, dtype=np.uint8) if lower_ylane.size else np.array([15, 80, 80], dtype=np.uint8)
        self.upper_ylane = np.array(upper_ylane, dtype=np.uint8) if upper_ylane.size else np.array([40, 255, 255], dtype=np.uint8)

        if self.concat_axis not in ("h", "v"):
            self.get_logger().warn("concat_axis must be 'h' or 'v'; fallback to 'h'")
            self.concat_axis = "h"

        self.get_logger().info(
            f"[Binarization] topic={topic}, display_fps={self.display_fps}, resize_ratio={self.resize_ratio}, "
            f"concat_axis={self.concat_axis}, show={self.show}, frame_skip_display={self.frame_skip_display}\n"
            f"  white HSV: {self.lower_wlane.tolist()} ~ {self.upper_wlane.tolist()}\n"
            f"  yellow HSV: {self.lower_ylane.tolist()} ~ {self.upper_ylane.tolist()}"
        )

        # -------- Latest-only buffer --------
        self._lock = threading.Lock()
        self._last_bytes = None
        self._disp_count = 0

        # -------- Subscriber (depth=1) --------
        self.sub = self.create_subscription(CompressedImage, topic, self._cb_bytes, make_qos_latest())

        # -------- OpenCV Window --------
        if self.show:
            cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)

        # -------- Display Timer --------
        period = 1.0 / max(1.0, self.display_fps)
        self.timer = self.create_timer(period, self._display_tick)

    # 콜백: 디코딩하지 않고 최신 바이트만 저장
    def _cb_bytes(self, msg: CompressedImage):
        with self._lock:
            self._last_bytes = bytes(msg.data)

    # 타이머: 최신 바이트만 꺼내 디코드/HSV/마스크/표시
    def _display_tick(self):
        self._disp_count += 1
        if (self._disp_count - 1) % self.frame_skip_display != 0:
            if self.show:
                cv2.waitKey(1)
            return

        with self._lock:
            data = self._last_bytes
            self._last_bytes = None

        if data is None:
            if self.show:
                cv2.waitKey(1)
            return

        try:
            # JPEG bytes -> BGR
            np_arr = np.frombuffer(data, dtype=np.uint8)
            img_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            if img_bgr is None:
                return

            # BGR -> HSV
            img_hsv = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2HSV)

            # (1) HSV 범위 지정은 파라미터로 이미 보관됨

            # (2) 영역 추출(inRange)
            mask_w = cv2.inRange(img_hsv, self.lower_wlane, self.upper_wlane)
            mask_y = cv2.inRange(img_hsv, self.lower_ylane, self.upper_ylane)

            # 보기 편하도록 마스크를 BGR로 변환(흑백→3채널)
            mask_w_bgr = cv2.cvtColor(mask_w, cv2.COLOR_GRAY2BGR)
            mask_y_bgr = cv2.cvtColor(mask_y, cv2.COLOR_GRAY2BGR)

            # (3) 비트 OR로 두 마스크 결합 → 원본에 적용
            mask_lane = cv2.bitwise_or(mask_w, mask_y)
            lane_on_bgr = cv2.bitwise_and(img_bgr, img_bgr, mask=mask_lane)

            # (옵션) 리사이즈 (모든 이미지 동일 비율)
            if self.resize_ratio > 0.0 and self.resize_ratio != 1.0:
                def rz(im):
                    h, w = im.shape[:2]
                    return cv2.resize(im, (max(1, int(w*self.resize_ratio)), max(1, int(h*self.resize_ratio))), interpolation=cv2.INTER_LINEAR)
                img_bgr    = rz(img_bgr)
                lane_on_bgr = rz(lane_on_bgr)

            # (시각화) 원본과 결과 합치기
            if self.concat_axis == "h":
                vis = np.concatenate([img_bgr, lane_on_bgr], axis=1)
            else:
                vis = np.concatenate([img_bgr, lane_on_bgr], axis=0)

            if self.show:
                cv2.imshow(self.window_name, vis)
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
    node = ImageParserBinarizationNode()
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
