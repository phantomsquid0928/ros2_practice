import os
from glob import glob
from setuptools import find_packages, setup

package_name = 'beginner_tutorials'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='eunjee',
    maintainer_email='eunjee@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    tests_require=['pytest'],
    entry_points={
        'console_scripts': [
            'talker = beginner_tutorials.talker:main',
            'listener = beginner_tutorials.listener:main',
            'camera_img = beginner_tutorials.camera:main',
            'gps_data_listener = beginner_tutorials.gps:main',
            'imu_data_listener = beginner_tutorials.imu:main',
            'lidar3D_data_listener = beginner_tutorials.lidar3D:main',
        ],
    },
)
