import rclpy
from rclpy.node import Node
from std_msgs.msg import String

class MinimalSubscriber(Node):
    def __init__(self):
        super().__init__('listener')
        # 'chatter' 토픽 구독
        self.subscription = self.create_subscription(
            String,              # 메시지 타입
            'chatter',           # 토픽 이름
            self.listener_callback, # 콜백 함수
            10                   # QoS (큐 사이즈)
        )
        self.subscription  # prevent unused variable warning

    def listener_callback(self, msg):
        # talker가 퍼블리시한 메시지 출력
        self.get_logger().info(f'I heard: "{msg.data}"')

def main(args=None):
    rclpy.init(args=args)
    node = MinimalSubscriber()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()

if __name__ == '__main__':
    main()
