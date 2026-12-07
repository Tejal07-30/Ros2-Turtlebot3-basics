'''Publishes the turtlesim turtle's distance from the origin (0, 0).

Note: in turtlesim the origin is the bottom-left corner of the window,
so a freshly spawned turtle (at ~5.54, 5.54) starts ~7.8 units away.
'''
import math

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32
from turtlesim.msg import Pose


class DistanceCalculator(Node):

    def __init__(self):
        super().__init__('distance_calculator')

        self.subscription = self.create_subscription(
            Pose, '/turtle1/pose', self.pose_callback, 10)

        self.publisher = self.create_publisher(
            Float32, '/turtle1/distance_from_origin', 10)

        self.get_logger().info('Distance Calculator node started')

    def pose_callback(self, msg):
        distance = math.hypot(msg.x, msg.y)

        out = Float32()
        out.data = distance
        self.publisher.publish(out)

        # Pose arrives ~60 times a second, so log at most once a second.
        self.get_logger().info(
            f'Distance from origin: {distance:.2f}', throttle_duration_sec=1.0)


def main(args=None):
    rclpy.init(args=args)
    node = DistanceCalculator()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

'''
Note: in turtlesim the origin is the bottom-left corner of the window, so a new spawned turtle (at ~5.54, 5.54) starts ~7.8 units away.
'''