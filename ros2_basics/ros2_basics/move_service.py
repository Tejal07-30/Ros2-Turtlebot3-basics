# Service that drives the robot forward for a requested number of seconds.

import rclpy
from rclpy.duration import Duration
from rclpy.node import Node
from geometry_msgs.msg import Twist
from example_interfaces.srv import AddTwoInts

LINEAR_SPEED = 0.2  # m/s


class RobotMover(Node):

    def __init__(self):
        super().__init__('robot_mover_service_node')
        self.cmd_pub = self.create_publisher(Twist, '/cmd_vel', 10)
        self.srv = self.create_service(
            AddTwoInts, 'move_robot', self.handle_move_request)
        self.timer = self.create_timer(0.1, self.control_loop)
        self.stop_time = None
        self.get_logger().info('move_robot service is up. Waiting for requests...')

    def handle_move_request(self, req, res):
        duration = req.a
        if duration <= 0:
            self.get_logger().warn('Duration must be positive; ignoring request')
            res.sum = 0
            return res

        self.stop_time = self.get_clock().now() + Duration(seconds=duration)
        self.get_logger().info(f'Moving forward for {duration} s')
        res.sum = duration
        return res

    def control_loop(self):
        if self.stop_time is None:
            return
        if self.get_clock().now() >= self.stop_time:
            self.cmd_pub.publish(Twist())  # zero velocity = stop
            self.stop_time = None
            self.get_logger().info('Done, robot stopped')
            return
        twist = Twist()
        twist.linear.x = LINEAR_SPEED
        self.cmd_pub.publish(twist)


def main(args=None):
    rclpy.init(args=args)
    node = RobotMover()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.cmd_pub.publish(Twist())  # this make sure the robot stops on exit
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()

''' Note: The service replies immediately and the timer keeps publishing the velocity until the time is up, so the node never blocks inside a callback.
It uses the ROS clock, so it also works with use_sim_time:=True in Gazebo'''