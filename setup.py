from glob import glob

from setuptools import find_packages, setup

package_name = 'usv_camera'

setup(
    name=package_name,
    version='0.1.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        ('share/' + package_name + '/launch', glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='junhyun',
    maintainer_email='skawnsgus03@gmail.com',
    description='수상드론(USV) 웹캠 스트리밍: 카메라 퍼블리셔 + 뷰어',
    license='MIT',
    entry_points={
        'console_scripts': [
            'camera_publisher = usv_camera.camera_publisher:main',
            'camera_viewer = usv_camera.camera_viewer:main',
        ],
    },
)
