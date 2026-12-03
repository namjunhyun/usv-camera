"""수상드론 카메라 런치.

  ros2 launch usv_camera camera.launch.py                  # 웹캠 /dev/video0
  ros2 launch usv_camera camera.launch.py video_device:=-1  # 테스트 패턴
  ros2 launch usv_camera camera.launch.py view:=true        # 뷰어 창까지 실행
"""

from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.conditions import IfCondition
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node
from launch_ros.parameter_descriptions import ParameterValue


def generate_launch_description():
    return LaunchDescription([
        DeclareLaunchArgument('video_device', default_value='0',
                              description='/dev/video<N> 번호, -1이면 테스트 패턴'),
        DeclareLaunchArgument('width', default_value='640'),
        DeclareLaunchArgument('height', default_value='480'),
        DeclareLaunchArgument('fps', default_value='30.0'),
        DeclareLaunchArgument('view', default_value='false',
                              description='true면 camera_viewer 창도 실행'),

        Node(
            package='usv_camera',
            executable='camera_publisher',
            namespace='usv/camera',
            name='camera_publisher',
            output='screen',
            parameters=[{
                'video_device': ParameterValue(
                    LaunchConfiguration('video_device'), value_type=int),
                'width': ParameterValue(
                    LaunchConfiguration('width'), value_type=int),
                'height': ParameterValue(
                    LaunchConfiguration('height'), value_type=int),
                'fps': ParameterValue(
                    LaunchConfiguration('fps'), value_type=float),
            }],
        ),

        Node(
            package='usv_camera',
            executable='camera_viewer',
            namespace='usv/camera',
            name='camera_viewer',
            output='screen',
            condition=IfCondition(LaunchConfiguration('view')),
        ),
    ])
