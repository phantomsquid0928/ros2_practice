#!/usr/bin/env python3
# -*- coding: utf-8 -*-

import os
import time
import threading

import rclpy
from rclpy.node import Node
from rclpy.qos import QoSProfile, QoSReliabilityPolicy, QoSDurabilityPolicy
from sensor_msgs.msg import CompressedImage
import numpy as np
import cv2


class CameraImg(Node):
    def __init__(self):
        super().__init__('camera_img')

        # ===== Parameters =====
        topic         = self.declare_parameter('topic', '/image_jpeg/compressed').value
        reliability   = self.declare_parameter('reliability', 'best_effort').value  # 'best_effort' | 'reliable'
        depth         = int(self.declare_parameter('depth', 2).value)               # QoS queue size
        self.show     = bool(self.declare_parameter('show', True).value)            # show window
        self.resize_ratio = float(self.declare_parameter('resize_ratio', 1.0).value) # 0.5 to shrink
        self.frame_skip   = int(self.declare_parameter('frame_skip', 0).value)       # display 1 of (n+1)
        display_hz    = float(self.declare_parameter('display_hz', 30.0).value)     # display loop rate

        # ===== QoS =====
        qos = QoSProfile(depth=depth)
        qos.reliability = (QoSReliabilityPolicy.RELIABLE
                           if str(reliability).lower() == 'reliable'
                           else QoSReliabilityPolicy.BEST_EFFORT)
        qos.durability  = QoSDurabilityPolicy.VOLATILE

        # ===== State =====
        self._lock = threading.Lock()
        self._latest_bytes = None
        self._recv_count = 0
        self._fps_t0 = time.time()
        self._disp_tick = 0

        # ===== Subscriptions & Timers =====
        self.create_subscription(CompressedImage, topic, self._sub_cb, qos)
        self.create_timer(1.0 / max(1e-3, display_hz), self._display_tick)
        self.create_timer(1.0, self._log_fps)

        self.get_logger().info(
            f"Subscribed to {topic} | reliability={qos.reliability.name}, depth={depth} | "
            f"frame_skip={self.frame_skip}, resize_ratio={self.resize_ratio}, display_hz={display_hz}"
        )
        if self.show and not os.environ.get('DISPLAY'):
            self.get_logger().warn("DISPLAY not set; X11 forwarding needed for cv2.imshow over SSH.")

    # ===== Callbacks =====
    def _sub_cb(self, msg: CompressedImage):
        # Overwrite with latest frame bytes (drop backlog)
        with self._lock:
            self._latest_bytes = msg.data
        self._recv_count += 1

    def _display_tick(self):
        # Optionally skip some display ticks
        if self.frame_skip > 0:
            self._disp_tick = (self._disp_tick + 1) % (self.frame_skip + 1)
            if self._disp_tick != 0:
                return

        data = None
        with self._lock:
            if self._latest_bytes is None:
                return
            data = self._latest_bytes
            self._latest_bytes = None  # consume only once

        np_arr = np.frombuffer(data, dtype=np.uint8)
        img = cv2.imdecode(np_arr, cv2.IMREAD_COLOR)
        if img is None:
            return

        if self.resize_ratio and self.resize_ratio != 1.0:
            img = cv2.resize(img, (0, 0), fx=self.resize_ratio, fy=self.resize_ratio)

        if self.show:
            cv2.imshow("MORAI Camera", img)
            cv2.waitKey(1)

    def _log_fps(self):
        now = time.time()
        dt = now - self._fps_t0
        if dt > 0:
            self.get_logger().info(f"recv {self._recv_count / dt:.1f} fps")
        self._recv_count = 0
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
