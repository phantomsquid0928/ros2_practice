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

def _order_points_tl_tr_br_bl(pts):
    # pts: (4,2) float32, 아무 순서여도 OK
    idx = np.argsort(pts[:, 1])        # y로 위/아래 나눔
    top2, bot2 = pts[idx[:2]], pts[idx[2:]]
    tl, tr = top2[np.argsort(top2[:, 0])]
    bl, br = bot2[np.argsort(bot2[:, 0])]
    return np.array([tl, tr, br, bl], dtype=np.float32)

def warp_image(img, source_prop, dst_mode="full", dest_margin_ratio=0.05):
    H, W = img.shape[:2]
    src = np.float32(source_prop).reshape(4, 2).copy()
    src[:, 0] = np.clip(src[:, 0], 0, 1) * (W - 1)
    src[:, 1] = np.clip(src[:, 1], 0, 1) * (H - 1)

    # ★ 어떤 순서로 들어와도 TL,TR,BR,BL로 변환
    rect = _order_points_tl_tr_br_bl(src)

    # ★ 도로 비율에 맞는 목적지 (위 좁고 아래 넓게) 또는 전체 화면
    if dst_mode == "full":
        mx = int(np.clip(dest_margin_ratio, 0.0, 0.2) * (W - 1))
        dst = np.float32([[mx,0],[W-1-mx,0],[W-1-mx,H-1],[mx,H-1]])
    else:  # 권장: road_fit
        dst = np.float32([[W*0.25,0],[W*0.75,0],[W*0.95,H-1],[W*0.05,H-1]])

    M = cv2.getPerspectiveTransform(rect, dst)
    return cv2.warpPerspective(img, M, (W, H), flags=cv2.INTER_LINEAR,
                               borderMode=cv2.BORDER_CONSTANT, borderValue=(0,0,0))


class ImageLaneBEVNode(Node):
    """
    CompressedImage(JPEG) → 최신만 디코드 → 사다리꼴 → BEV(IPM) → 원본/BEV 합쳐 표시
    """

    def __init__(self):
        super().__init__("image_lane_bev")

        # ----- Parameters -----
        self.declare_parameter("topic", "/image_jpeg/compressed")
        self.declare_parameter("display_fps", 15.0)
        self.declare_parameter("resize_ratio", 1.0)
        self.declare_parameter("concat_axis", "h")          # 'h' or 'v'
        self.declare_parameter("show", True)
        self.declare_parameter("window_name", "image_lane_bev")
        self.declare_parameter("frame_skip_display", 2)
        self.declare_parameter("dest_margin_ratio", 0.05)
        self.declare_parameter("draw_overlay", True)        # 원본 위에 source polygon 표시

        # 기본 사다리꼴(차선용): 좌하, 좌상, 우상, 우하 — 정규화 좌표
        default_source_prop = [
            0.05, 0.70,   # left-bottom
            0.37, 0.55,   # left-top
            0.62, 0.55,   # right-top
            0.95, 0.70    # right-bottom
        ]
        self.declare_parameter("source_prop", default_source_prop)

        topic = self.get_parameter("topic").get_parameter_value().string_value
        self.display_fps = float(self.get_parameter("display_fps").get_parameter_value().double_value)
        self.resize_ratio = float(self.get_parameter("resize_ratio").get_parameter_value().double_value)
        self.concat_axis = (self.get_parameter("concat_axis").get_parameter_value().string_value or "h").lower()
        self.show = bool(self.get_parameter("show").get_parameter_value().bool_value)
        self.window_name = self.get_parameter("window_name").get_parameter_value().string_value
        self.frame_skip_display = max(1, int(self.get_parameter("frame_skip_display").get_parameter_value().integer_value))
        self.dest_margin_ratio = float(self.get_parameter("dest_margin_ratio").get_parameter_value().double_value)
        self.draw_overlay = bool(self.get_parameter("draw_overlay").get_parameter_value().bool_value)

        # array param 추출 (double/int 어느 쪽이든 캐스팅)
        sp_param = self.get_parameter("source_prop").get_parameter_value()
        source_prop = (
            list(sp_param.double_array_value) if sp_param.double_array_value
            else [float(v) for v in sp_param.integer_array_value]
        )
        if len(source_prop) != 8:
            self.get_logger().warn("source_prop must have 8 numbers (lx_b,ly_b,lx_t,ly_t,rx_t,ry_t,rx_b,ry_b). Falling back to default.")
            source_prop = default_source_prop
        self.source_prop = np.array(source_prop, dtype=np.float32)

        if self.concat_axis not in ("h", "v"):
            self.get_logger().warn("concat_axis must be 'h' or 'v'; fallback to 'h'")
            self.concat_axis = "h"

        self.get_logger().info(
            f"[BEV] topic={topic}, display_fps={self.display_fps}, resize_ratio={self.resize_ratio}, "
            f"concat_axis={self.concat_axis}, dest_margin_ratio={self.dest_margin_ratio}, draw_overlay={self.draw_overlay}\n"
            f"  source_prop={self.source_prop.tolist()}"
        )

        # ----- latest-only buffer -----
        self._lock = threading.Lock()
        self._last_bytes = None
        self._disp_count = 0

        # ----- Subscriber -----
        self.sub = self.create_subscription(CompressedImage, topic, self._cb_bytes, make_qos_latest())

        # ----- OpenCV Window -----
        if self.show:
            cv2.namedWindow(self.window_name, cv2.WINDOW_NORMAL)

        # ----- Display timer -----
        period = 1.0 / max(1.0, self.display_fps)
        self.timer = self.create_timer(period, self._display_tick)

    def _cb_bytes(self, msg: CompressedImage):
        # 디코딩은 타이머에서만 → 최신 바이트만 유지
        with self._lock:
            self._last_bytes = bytes(msg.data)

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

            # BEV warp
            bev = warp_image(img_bgr, self.source_prop, dest_margin_ratio=self.dest_margin_ratio)

            # (옵션) 원본 위에 source polygon 표시
            overlay = img_bgr.copy()
            if self.draw_overlay:
                H, W = img_bgr.shape[:2]
                src = self.source_prop.reshape(-1, 2).copy()
                src[:, 0] = np.clip(src[:, 0], 0.0, 1.0) * (W - 1)
                src[:, 1] = np.clip(src[:, 1], 0.0, 1.0) * (H - 1)
                pts_poly = src.astype(np.int32).reshape(-1, 1, 2)
                cv2.polylines(overlay, [pts_poly], True, (0, 255, 255), 2)

            # (옵션) 리사이즈
            if self.resize_ratio > 0.0 and self.resize_ratio != 1.0:
                def rz(im):
                    h, w = im.shape[:2]
                    return cv2.resize(im, (max(1, int(w*self.resize_ratio)), max(1, int(h*self.resize_ratio))), interpolation=cv2.INTER_LINEAR)
                overlay = rz(overlay)
                bev     = rz(bev)

            # 합치기
            if self.concat_axis == "h":
                vis = np.concatenate([overlay, bev], axis=1)
            else:
                vis = np.concatenate([overlay, bev], axis=0)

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
    node = ImageLaneBEVNode()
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
