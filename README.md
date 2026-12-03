# usv_camera — 수상드론 카메라 스트리밍

웹캠 → ROS2 토픽 퍼블리시 + 뷰어. (아두이노 모터 제어는 별도 노드로 추후 추가)

## 토픽 구조

| 토픽 | 타입 | 설명 |
|---|---|---|
| `/usv/camera/image_raw` | `sensor_msgs/Image` (bgr8) | 원본 프레임 |
| `/usv/camera/image_raw/compressed` | `sensor_msgs/CompressedImage` (jpeg) | WiFi로 지상국 전송용 |

## 빌드

```bash
cd ~/ros2_ws
colcon build --packages-select usv_camera --symlink-install
source install/setup.bash
```

## 실행

```bash
# 웹캠(/dev/video0) 퍼블리시
ros2 launch usv_camera camera.launch.py

# 웹캠 없이 테스트 패턴으로 파이프라인 확인
ros2 launch usv_camera camera.launch.py video_device:=-1

# 뷰어 창까지 같이 실행
ros2 launch usv_camera camera.launch.py view:=true

# 해상도/프레임레이트 변경
ros2 launch usv_camera camera.launch.py width:=1280 height:=720 fps:=15.0
```

뷰어만 따로:

```bash
ros2 run usv_camera camera_viewer --ros-args -r image_raw:=/usv/camera/image_raw
# 또는
ros2 run rqt_image_view rqt_image_view /usv/camera/image_raw
```

확인:

```bash
ros2 topic hz /usv/camera/image_raw    # ~30Hz 나와야 정상
```

## 주의사항

- **cv_bridge 쓰지 말 것**: 시스템 cv_bridge가 NumPy 1.x 빌드인데 `~/.local`의
  NumPy가 2.5라 `KeyError: 16`으로 죽는다. 이 패키지는 Image 메시지를 numpy로
  직접 조립/해석한다 (`bgr_to_imgmsg` / `imgmsg_to_bgr`).
- **miniconda 주의**: conda의 python3.13으로는 rclpy import가 안 된다.
  노드 실행은 `ros2 run`/`ros2 launch`를 쓰면 시스템 python3.12로 돌아서 문제없음.
- 웹캠 꽂은 뒤 `ls /dev/video*`로 번호 확인 후 `video_device:=<번호>`.

## 다음 단계 (아두이노 연결)

카메라와는 독립적인 별도 노드로:
- PC ↔ 아두이노 시리얼 브리지 노드 (`/usv/cmd_thruster` 구독 → 시리얼 전송)
- 또는 micro-ROS (아두이노가 직접 ROS2 노드가 됨, 보드 지원 확인 필요)
