#!/usr/bin/env python3
import rclpy
from rclpy.node import Node
from morai_msgs.msg import CtrlCmd, CollisionData, EventInfo, EgoVehicleStatus
from morai_msgs.srv import MoraiEventCmdSrv
from rclpy.qos import QoSProfile, ReliabilityPolicy, HistoryPolicy
from enum import Enum

class Gear(Enum) :
    P = 1
    R = 2
    N = 3
    D = 4
class State(Enum) :
    run = 1
    collide = 2
    recover = 3
class MoraiCtrlPublisher(Node):
    def __init__(self):
        super().__init__('morai_ctrl_publisher')


        qos = QoSProfile(
            reliability=ReliabilityPolicy.BEST_EFFORT,
            history=HistoryPolicy.KEEP_LAST,
            depth=10,
        )
        self.pub = self.create_publisher(CtrlCmd, '/ctrl_cmd', qos)
        self.sub_ego = self.create_subscription(EgoVehicleStatus, '/Ego_topic', self.ego_callback, qos)
        self.sub_collid = self.create_subscription(CollisionData, '/CollisionData', self.collision_callback, qos)

        self.event_cmd = self.create_client(MoraiEventCmdSrv, '/Service_MoraiEventCmd')
        self.ego_status = EgoVehicleStatus()

        # 10 Hz 주기 타이머: 콜백은 "짧게" 끝나야 함
        self.timer = self.create_timer(0.1, self.tick)
        self.is_collision = False
        self.state = State.run
        self.oldstate = State.collide

        self.event_cmd.wait_for_service(timeout_sec=5.0)

        # 클래스 멤버로 중복호출 방지용 플래그 추가
        self.event_inflight = False
        # 상태 변수
        self.phase_sec = 0       # 0/1 초 단위 토글
        self.elapsed = 0.0

        self.send_gear_cmd(Gear.D.value)

    def ego_callback(self, data) :
        # self.get_logger().info(f'i heard ego : {data.data}')
        self.ego_status = data
        # self.get_logger().info(
        #     f'Ego v=({data.velocity.x:.2f},{data.velocity.y:.2f}) m/s, '
        #     f'heading={data.heading:.1f} deg, wheel={data.wheel_angle:.2f} deg'
        # )
    def collision_callback(self, data) :
        if (len(data.collision_object) == 0) :
            self.is_collision = False
            return
        self.is_collision = True
        # self.get_logger().info(f'i heard collision : {data}')
    def _on_event_cmd_done(self, future):
        """MoraiEventCmdSrv 응답/예외 정리 콜백: in-flight 플래그 해제, 로깅."""
        try:
            resp = future.result()  # None일 수도 있으니 체크
            if resp is None:
                self.get_logger().warn('MoraiEventCmdSrv response is None')
            else:
                # resp.response 가 EventInfo 라면 여기에 필드 접근 가능
                self.get_logger().info('MoraiEventCmdSrv OK')
                 #     # 상태/타이머 갱신
                self.elapsed = 0.0
                self.state = State.recover if self.state == State.collide else State.run
        except Exception as e:
            self.get_logger().error(f'MoraiEventCmdSrv failed: {e}')
        finally:
            # 반드시 마지막에 in-flight 해제
            self.event_inflight = False
    def send_gear_cmd(self, gear_mode) :
        if (abs(self.ego_status.velocity.x) > 0.1) :
            self.send_ctrl_cmd(0.0, 0.0)
            return
         # 2) 서비스 준비 및 중복 호출 방지
        if self.event_inflight or not self.event_cmd.service_is_ready():
            self.send_ctrl_cmd(0.0, 0.0)
            print(f'YET, {self.event_inflight}')
            return

        self.get_logger().info(f'sending request')
        req = MoraiEventCmdSrv.Request()
        gear_cmd = EventInfo()
        gear_cmd.option = 2      # ★ 기어만 변경
        gear_cmd.ctrl_mode = 3   # (원하면 유지/생략 가능; option=2면 없어도 됨)
        gear_cmd.gear = int(gear_mode)

        # 3) 요청 필드명 환경차 대응
        req.request = gear_cmd

        self.event_inflight = True
        fut = self.event_cmd.call_async(req)
        # print(f'fut : {fut}')
        fut.add_done_callback(self._on_event_cmd_done)
            # self.send_ctrl_cmd(0, 0)
    def send_ctrl_cmd(self, steering : float, velocity : float) :
        cmd = CtrlCmd()
        if (velocity > 0) :
            cmd.longl_cmd_type = 1
            cmd.accel = velocity
            cmd.brake = 0.0
            cmd.steering = steering
        else :
            cmd.longl_cmd_type = 1
            cmd.accel = 0.0
            cmd.brake = 1.0
            cmd.steering = 0.0
        self.pub.publish(cmd)
        # self.get_logger().info(
        #     f'pub /ctrl_cmd  longl={cmd.longl_cmd_type} accel={cmd.accel:.2f} brake={cmd.brake:.2f} steer={cmd.steering:.2f}'
        # )

    def tick(self):
        # 경과 시간
        self.elapsed += 0.1
        # 1초마다 0↔1 토글
        self.phase_sec = int(self.elapsed) % 2
        # if (self.phase_sec % 3 == 0) : self.get_logger().info(f'my status {self.state}')
        if (self.oldstate != self.state) : 
            self.oldstate = self.state
            self.get_logger().info(f'my status changed to {self.state}')
        if (self.is_collision or self.state == State.collide) :
            self.state = State.collide
            # self.elapsed = 0 #reset timer
            self.send_gear_cmd(2)
            return
        if (self.state == State.recover) :
            if (self.elapsed > 5) :
                self.send_gear_cmd(4)
                return
            self.state = State.recover
            if (self.elapsed > 3) :
                self.send_ctrl_cmd(0.5, 1.0)
            else : self.send_ctrl_cmd(-0.5, 1.0)
        elif (self.state == State.run) :
            self.send_ctrl_cmd(0.0, 1.0)
        # cmd = CtrlCmd()
        # # ① 종방향 제어 모드 선택 (1: Throttle control)
        # cmd.longl_cmd_type = 1
        # # ② 가속/브레이크 값 (0~1)
        # cmd.accel = 1.0
        # cmd.brake = 0.0
        # # ③ 조향 (라디안): 1초마다 좌/우 번갈아
        # # cmd.steering = -0.2 if self.phase_sec == 0 else 0.2

        # self.pub.publish(cmd)
        

def main(args=None):
    rclpy.init(args=args)
    node = MoraiCtrlPublisher()
    try:
        rclpy.spin(node)
    finally:
        node.destroy_node()
        rclpy.shutdown()

if __name__ == '__main__':
    main()
