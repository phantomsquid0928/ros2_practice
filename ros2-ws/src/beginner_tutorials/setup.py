from setuptools import find_packages, setup
import os
from glob import glob

package_name = 'beginner_tutorials'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        # launch 폴더 추가
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        # rviz 설정도 같이 설치 가능
        (os.path.join('share', package_name, 'rviz'), glob('rviz/*.rviz')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='b202',
    maintainer_email='b202@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'talker = beginner_tutorials.talker:main',
            'listener = beginner_tutorials.listener:main',
            'bridge_collision = beginner_tutorials.bridge_collision:main',
            's_drive = beginner_tutorials.s_drive:main',
            's_drive_straight = beginner_tutorials.straight:main',
            'camera_img = beginner_tutorials.camera:main',
            'gps_data_listener = beginner_tutorials.gps:main',
            'imu_data_listener = beginner_tutorials.imu:main',
            'lidar_listener = beginner_tutorials.lidar3d:main',
            'gps_parser = pjtII.gps_parser:main',
        ],
    },
)
