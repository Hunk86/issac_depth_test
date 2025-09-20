import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image

class MonocularDepthEstimationNode(Node):
    def __init__(self):
        super().__init__('mde_node')
        self.subscription = self.create_subscription(
            Image,
            '/rgb/image_raw',
            self.image_callback,
            10
        )
        self.publisher = self.create_publisher(
            Image,
            '/depth/image_raw',
            10
        )
        # TODO: Load Video Depth Anything model (TensorRT)

    def image_callback(self, msg):
        # TODO: Run inference and publish depth map
        depth_msg = Image()
        # Fill depth_msg fields appropriately
        self.publisher.publish(depth_msg)

def main(args=None):
    rclpy.init(args=args)
    node = MonocularDepthEstimationNode()
    rclpy.spin(node)
    node.destroy_node()
    rclpy.shutdown()
