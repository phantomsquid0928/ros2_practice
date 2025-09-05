#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import threading

import rclpy
from rclpy.node import Node
from rclpy.qos import (
    QoSProfile,
    QoSReliabilityPolicy,
    QoSDurabilityPolicy,
    QoSHistoryPolicy,
)
from rclpy.duration import Duration
from sensor_msgs.msg import CompressedImage
import numpy as np
import cv2


class CameraImg(Node):
    def __init__(self):
        super().__init__('camera_img')

        # ===== Parameters =====
        topic            = self.declare_parameter('topic', '/image_jpeg/compressed').value
        reliability      = self.declare_parameter('reliability', 'best_effort').value  # 'best_effort' | 'reliable'
        depth            = int(self.declare_parameter('depth', 1).value)               # QoS queue size (권장 1)
        self.show        = bool(self.declare_parameter('show', True).value)            # show window
        self.resize_ratio = float(self.declare_parameter('resize_ratio', 1.0).value)   # 0.5 to shrink
        self.frame_skip   = int(self.declare_parameter('frame_skip', 0).value)         # display 1 of (n+1)
        display_hz       = float(self.declare_parameter('display_hz', 30.0).value)     # display loop rate
        self.drop_if_older_ms = float(self.declare_parameter('drop_if_older_ms', 0.0).value)  # 과거 프레임 드롭(0=off)
        cv_threads       = int(self.declare_parameter('cv_threads', 1).value)          # OpenCV 스레드 제한

        # ===== QoS (최신 프레임만) =====
        # 백로그가 지연의 주범이라 depth=1을 권장
        depth = max(1, depth)
        qos = QoSProfile(
            reliability=(QoSReliabilityPolicy.RELIABLE
                         if str(reliability).lower() == 'reliable'
                         else QoSReliabilityPolicy.BEST_EFFORT),
            durability=QoSDurabilityPolicy.VOLATILE,
            history=QoSHistoryPolicy.KEEP_LAST,
            depth=depth,
        )

        # ===== State =====
        self._lock = threading.Lock()
        self._latest_bytes = None          # 최신 프레임 바이트 (항상 덮어씀)
        self._latest_stamp_ns = 0          # 최신 프레임 헤더 스탬프(ns)
        self._recv_count = 0               # 수신 FPS 계산용
        self._drop_older = 0               # 과거 프레임 드롭 횟수
        self._fps_t0 = time.time()
        self._disp_tick = 0

        # OpenCV 스레드 제한 (컨텍스트 스위칭/CPU 발열 완화)
        try:
            cv2.setNumThreads(max(0, cv_threads))
        except Exception:
            pass

        # ===== Subscriptions & Timers =====
        self.create_subscription(CompressedImage, topic, self._sub_cb, qos)
        self.create_timer(1.0 / max(1e-3, display_hz), self._display_tick)
        self.create_timer(1.0, self._log_fps)

        self.get_logger().info(
            f"Subscribed to {topic} | reliability={qos.reliability.name}, depth={depth} | "
            f"frame_skip={self.frame_skip}, resize_ratio={self.resize_ratio}, display_hz={display_hz}, "
            f"drop_if_older_ms={self.drop_if_older_ms}, cv_threads={cv_threads}"
        )
        if self.show and not os.environ.get('DISPLAY'):
            self.get_logger().warn("DISPLAY not set; X11 forwarding needed for cv2.imshow over SSH.")

    # ===== Callbacks =====
    def _sub_cb(self, msg: CompressedImage):
        # 과거 프레임 드롭 옵션 (헤더 타임스탬프 기준)
        if self.drop_if_older_ms > 0.0:
            try:
                stamp_ns = int(msg.header.stamp.sec) * 1_000_000_000 + int(msg.header.stamp.nanosec)
                # 과거(같거나 더 작음) 프레임은 드롭
                if stamp_ns <= self._latest_stamp_ns:
                    self._drop_older += 1
                    return
            except Exception:
                stamp_ns = 0
        else:
            # 드롭 안 쓰면 스탬프만 취득
            try:
                stamp_ns = int(msg.header.stamp.sec) * 1_000_000_000 + int(msg.header.stamp.nanosec)
            except Exception:
                stamp_ns = 0

        # 최신 프레임로 덮어쓰기 (백로그 방지)
        with self._lock:
            self._latest_bytes = msg.data
            if stamp_ns:
                self._latest_stamp_ns = stamp_ns
        self._recv_count += 1

    def _display_tick(self):
        # display 틱 스킵(간헐 처리)
        if self.frame_skip > 0:
            self._disp_tick = (self._disp_tick + 1) % (self.frame_skip + 1)
            if self._disp_tick != 0:
                return

        data = None
        with self._lock:
            if self._latest_bytes is None:
                return
            data = self._latest_bytes
            self._latest_bytes = None  # consume only once (다음 틱엔 더 최신 것만)

        # JPEG 가볍게 디코드 (리듀스 플래그 활용)
        imread_flag = cv2.IMREAD_COLOR
        resize_after = 1.0
        r = float(self.resize_ratio) if self.resize_ratio else 1.0
        # JPEG 스케일 다운 디코드: 1/2, 1/4, 1/8
        if r <= 0.14:
            imread_flag = getattr(cv2, 'IMREAD_REDUCED_COLOR_8', cv2.IMREAD_COLOR)
            resize_after = r / 0.125
        elif r <= 0.26:
            imread_flag = getattr(cv2, 'IMREAD_REDUCED_COLOR_4', cv2.IMREAD_COLOR)
            resize_after = r / 0.25
        elif r <= 0.52:
            imread_flag = getattr(cv2, 'IMREAD_REDUCED_COLOR_2', cv2.IMREAD_COLOR)
            resize_after = r / 0.5

        np_arr = np.frombuffer(data, dtype=np.uint8)
        img = cv2.imdecode(np_arr, imread_flag)
        if img is None:
            return

        if 0.05 <= resize_after < 0.99:
            img = cv2.resize(img, (0, 0), fx=resize_after, fy=resize_after)

        if self.show:
            try:
                cv2.imshow("MORAI Camera", img)
                cv2.waitKey(1)
            except Exception as e:
                self.get_logger().warn(f"imshow failed: {e}")
                self.show = False

    def _log_fps(self):
        now = time.time()
        dt = now - self._fps_t0
        if dt > 0:
            fps = self._recv_count / dt
            if self.drop_if_older_ms > 0.0:
                self.get_logger().info(f"recv {fps:.1f} fps | dropped_older={self._drop_older}")
            else:
                self.get_logger().info(f"recv {fps:.1f} fps")
        self._recv_count = 0
        self._drop_older = 0
        self._fps_t0 = now


def main():
    rclpy.init()
    node = CameraImg()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        try:
            cv2.destroyAllWindows()
        except Exception:
            pass
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
