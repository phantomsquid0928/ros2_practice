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
    """큐 적체 방지: 최신 프레임만 유지"""
    return QoSProfile(
        history=HistoryPolicy.KEEP_LAST,
        depth=1,
        reliability=QoSReliabilityPolicy.BEST_EFFORT,
        durability=QoSDurabilityPolicy.VOLATILE,
    )


def parse_ratio_points(flat_list, w, h):
    """
    정규화(0~1) 좌표 평면 리스트 -> 픽셀 정수 좌표로 변환.
    flat_list 예: [0.10,0.95, 0.45,0.60, 0.55,0.60, 0.90,0.95]
    반환: np.array([[x,y], ...], dtype=np.int32), shape (N,2)
    """
    arr = np.array(flat_list, dtype=float).reshape(-1, 2)
    xs = np.clip(arr[:, 0], 0.0, 1.0) * (w - 1)
    ys = np.clip(arr[:, 1], 0.0, 1.0) * (h - 1)
    pts = np.stack([xs, ys], axis=1).astype(np.int32)
    return pts


class ImageLaneRoiNode(Node):
    """
    CompressedImage(JPEG) → 최신만 디코드 → ROI 폴리곤 마스킹 → 원본/결과 합쳐 표시
    """

    def __init__(self):
        super().__init__("image_lane_roi")

        # ------- Parameters -------
        self.declare_parameter("topic", "/image_jpeg/compressed")
        self.declare_parameter("display_fps", 30.0)
        self.declare_parameter("resize_ratio", 1.0)
        self.declare_parameter("concat_axis", "h")          # 'h' | 'v'
        self.declare_parameter("show", True)
        self.declare_parameter("window_name", "image_lane_roi")
        self.declare_parameter("frame_skip_display", 1)

        # 기본 ROI (사다리꼴, 차선 검출에 자주 쓰는 형태) - 정규화 좌표 4점
        # 좌하, 좌상, 우상, 우하 (시계/반시계 방향)
        # 화면 하단 폭은 넓고 상단은 좁은 사다리꼴
        default_roi_ratio = [
            0.10, 0.95,   # left-bottom
            0.45, 0.62,   # left-top
            0.55, 0.62,   # right-top
            0.90, 0.95    # right-bottom
        ]
        self.declare_parameter("roi_points_ratio", default_roi_ratio)

        topic = self.get_parameter("topic").get_parameter_value().string_value
        self.display_fps = float(self.get_parameter("display_fps").get_parameter_value().double_value)
        self.resize_ratio = float(self.get_parameter("resize_ratio").get_parameter_value().double_value)
        self.concat_axis = (self.get_parameter("concat_axis").get_parameter_value().string_value or "h").lower()
        self.show = bool(self.get_parameter("show").get_parameter_value().bool_value)
        self.window_name = self.get_parameter("window_name").get_parameter_value().string_value
        self.frame_skip_display = max(1, int(self.get_parameter("frame_skip_display").get_parameter_value().integer_value))

        # double_array 또는 integer_array로 들어올 수 있음 → float 변환
        roi_param = self.get_parameter("roi_points_ratio").get_parameter_value()
        # rclpy에서 array는 하나만 세트됨 (double_array_value 또는 integer_array_value)
        ratios = (
            list(roi_param.double_array_value) if roi_param.double_array_value
            else [float(x) for x in roi_param.integer_array_value]
        )
        if len(ratios) < 8 or len(ratios) % 2 != 0:
            self.get_logger().warn("roi_points_ratio must contain even number of values (>=8). Falling back to default.")
            ratios = default_roi_ratio
        self._roi_points_ratio = ratios

        if self.concat_axis not in ("h", "v"):
            self.get_logger().warn("concat_axis must be 'h' or 'v'; fallback to 'h'")
            self.concat_axis = "h"

        self.get_logger().info(
            f"[LaneROI] topic={topic}, display_fps={self.display_fps}, resize_ratio={self.resize_ratio}, "
            f"concat_axis={self.concat_axis}, show={self.show}, frame_skip_display={self.frame_skip_display}\n"
            f"  roi_points_ratio={self._roi_points_ratio}"
        )

        # ------- latest-only buffer -------
        self._lock = threading.Lock()
        self._last_bytes = None
        self._disp_count = 0

        # ------- Subscriber -------
        self.sub = self.create_subscription(CompressedImage, topic, self._cb_bytes, make_qos_latest())

        # ------- OpenCV Window -------
        if self.show:
            cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)

        # ------- Display Timer -------
        period = 1.0 / max(1.0, self.display_fps)
        self.timer = self.create_timer(period, self._display_tick)

    # 콜백: 디코딩하지 않고 최신 바이트만 저장
    def _cb_bytes(self, msg: CompressedImage):
        with self._lock:
            self._last_bytes = bytes(msg.data)

    # 타이머: 최신 바이트만 디코드/ROI 마스킹/표시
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
            # JPEG bytes → BGR
            np_arr = np.frombuffer(data, dtype=np.uint8)
            img_bgr = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
            if img_bgr is None:
                return

            h, w = img_bgr.shape[:2]

            # ROI 폴리곤 픽셀 좌표 생성
            pts = parse_ratio_points(self._roi_points_ratio, w, h)  # shape (N,2)
            pts_poly = pts.reshape(-1, 1, 2)  # fillPoly 입력형태 (N,1,2)

            # 마스크 생성 (채널 수에 따라 shape 결정)
            if img_bgr.ndim == 3:
                c = img_bgr.shape[2]
                mask = np.zeros((h, w, c), dtype=np.uint8)
                mask_value = (255, 255, 255)
                # (2) 폴리곤 채우기
                cv2.fillPoly(mask, [pts_poly], mask_value)
                # (3) 비트연산으로 ROI만 남기기
                masked = cv2.bitwise_and(img_bgr, mask)
            else:
                mask = np.zeros((h, w), dtype=np.uint8)
                mask_value = 255
                cv2.fillPoly(mask, [pts_poly], mask_value)
                masked = cv2.bitwise_and(img_bgr, img_bgr, mask=mask)

            # (옵션) 리사이즈
            if self.resize_ratio > 0.0 and self.resize_ratio != 1.0:
                def rz(im):
                    hh, ww = im.shape[:2]
                    return cv2.resize(im, (max(1, int(ww*self.resize_ratio)), max(1, int(hh*self.resize_ratio))), interpolation=cv2.INTER_LINEAR)
                img_bgr = rz(img_bgr)
                masked  = rz(masked)

            # 합치기
            if self.concat_axis == "h":
                vis = np.concatenate([img_bgr, masked], axis=1)
            else:
                vis = np.concatenate([img_bgr, masked], axis=0)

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
    node = ImageLaneRoiNode()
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
