"""웹캠 프레임을 ROS2 토픽으로 퍼블리시하는 노드.

토픽 (launch에서 namespace=/usv/camera 적용 시):
  /usv/camera/image_raw              sensor_msgs/Image    (bgr8)
  /usv/camera/image_raw/compressed   sensor_msgs/CompressedImage (jpeg)

video_device를 -1로 주면 웹캠 없이 움직이는 테스트 패턴을 퍼블리시한다.

cv_bridge를 쓰지 않고 Image 메시지를 직접 조립한다
(시스템 cv_bridge가 NumPy 1.x 빌드라 NumPy 2.x 환경에서 깨짐).
"""

import cv2
import numpy as np
import rclpy
from rclpy.node import Node
from sensor_msgs.msg import CompressedImage, Image


def bgr_to_imgmsg(frame, stamp, frame_id):
    """np.uint8 BGR 배열 → sensor_msgs/Image (bgr8)."""
    msg = Image()
    msg.header.stamp = stamp
    msg.header.frame_id = frame_id
    msg.height, msg.width = frame.shape[:2]
    msg.encoding = 'bgr8'
    msg.is_bigendian = 0
    msg.step = msg.width * 3
    msg.data = frame.tobytes()
    return msg


class CameraPublisher(Node):

    def __init__(self):
        super().__init__('camera_publisher')

        self.declare_parameter('video_device', 0)      # /dev/video<N>, -1이면 테스트 패턴
        self.declare_parameter('width', 640)
        self.declare_parameter('height', 480)
        self.declare_parameter('fps', 30.0)
        self.declare_parameter('frame_id', 'usv_camera')
        self.declare_parameter('publish_compressed', True)
        self.declare_parameter('jpeg_quality', 80)

        self.device = self.get_parameter('video_device').value
        self.width = self.get_parameter('width').value
        self.height = self.get_parameter('height').value
        fps = self.get_parameter('fps').value
        self.frame_id = self.get_parameter('frame_id').value
        self.publish_compressed = self.get_parameter('publish_compressed').value
        self.jpeg_quality = self.get_parameter('jpeg_quality').value

        self.cap = None
        self.tick_count = 0

        if self.device >= 0:
            self.cap = cv2.VideoCapture(self.device, cv2.CAP_V4L2)
            self.cap.set(cv2.CAP_PROP_FRAME_WIDTH, self.width)
            self.cap.set(cv2.CAP_PROP_FRAME_HEIGHT, self.height)
            self.cap.set(cv2.CAP_PROP_FPS, fps)
            if not self.cap.isOpened():
                self.get_logger().fatal(
                    f'/dev/video{self.device} 를 열 수 없습니다. '
                    '웹캠 연결을 확인하거나 video_device:=-1 (테스트 패턴)으로 실행하세요.')
                raise RuntimeError('camera open failed')
            self.get_logger().info(
                f'웹캠 /dev/video{self.device} 열림 '
                f'({self.width}x{self.height} @ {fps}fps 요청)')
        else:
            self.get_logger().warn('video_device=-1: 테스트 패턴 모드로 퍼블리시합니다.')

        self.pub_raw = self.create_publisher(Image, 'image_raw', 1)
        if self.publish_compressed:
            self.pub_comp = self.create_publisher(
                CompressedImage, 'image_raw/compressed', 1)

        self.timer = self.create_timer(1.0 / fps, self.tick)

    def tick(self):
        if self.cap is not None:
            ok, frame = self.cap.read()
            if not ok:
                self.get_logger().warn(
                    '프레임 읽기 실패 (웹캠이 뽑혔을 수 있음)',
                    throttle_duration_sec=2.0)
                return
        else:
            frame = self.make_test_pattern()
        self.tick_count += 1

        stamp = self.get_clock().now().to_msg()
        self.pub_raw.publish(bgr_to_imgmsg(frame, stamp, self.frame_id))

        if self.publish_compressed:
            ok, jpeg = cv2.imencode(
                '.jpg', frame, [cv2.IMWRITE_JPEG_QUALITY, self.jpeg_quality])
            if ok:
                comp = CompressedImage()
                comp.header.stamp = stamp
                comp.header.frame_id = self.frame_id
                comp.format = 'jpeg'
                comp.data = jpeg.tobytes()
                self.pub_comp.publish(comp)

    def make_test_pattern(self):
        frame = np.zeros((self.height, self.width, 3), dtype=np.uint8)
        x = int((self.tick_count * 5) % self.width)
        cv2.rectangle(frame, (0, 0), (self.width, self.height), (40, 40, 40), -1)
        cv2.circle(frame, (x, self.height // 2), 40, (0, 200, 255), -1)
        cv2.putText(frame, f'USV TEST PATTERN {self.tick_count}',
                    (20, 40), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2)
        return frame

    def destroy_node(self):
        if self.cap is not None:
            self.cap.release()
        super().destroy_node()


def main(args=None):
    rclpy.init(args=args)
    node = CameraPublisher()
    try:
        rclpy.spin(node)
    except KeyboardInterrupt:
        pass
    finally:
        node.destroy_node()
        rclpy.shutdown()


if __name__ == '__main__':
    main()
