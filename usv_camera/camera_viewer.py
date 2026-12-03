"""image_raw 토픽을 구독해서 OpenCV 창으로 보여주는 뷰어 노드.

실행 예:
  ros2 run usv_camera camera_viewer --ros-args -r image_raw:=/usv/camera/image_raw
(rqt_image_view로도 같은 토픽을 볼 수 있다.)

cv_bridge 대신 numpy로 직접 디코딩한다 (NumPy 2.x 호환 문제 회피).
"""

import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import Image


def imgmsg_to_bgr(msg):
    """sensor_msgs/Image (bgr8/rgb8) → np.uint8 BGR 배열."""
    frame = np.frombuffer(msg.data, dtype=np.uint8).reshape(
        msg.height, msg.width, 3)
    if msg.encoding == 'rgb8':
        frame = cv2.cvtColor(frame, cv2.COLOR_RGB2BGR)
    elif msg.encoding != 'bgr8':
        raise ValueError(f'지원하지 않는 encoding: {msg.encoding}')
    return frame


class CameraViewer(Node):

    def __init__(self):
        super().__init__('camera_viewer')
        self.sub = self.create_subscription(Image, 'image_raw', self.on_image, 1)
        self.get_logger().info(
            f'구독 시작: {self.sub.topic_name} (창에서 q 키로 종료)')

    def on_image(self, msg):
        cv2.imshow('USV Camera', imgmsg_to_bgr(msg))
        if cv2.waitKey(1) & 0xFF == ord('q'):
            raise KeyboardInterrupt


def main(args=None):
    rclpy.init(args=args)
    node = CameraViewer()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        cv2.destroyAllWindows()
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
