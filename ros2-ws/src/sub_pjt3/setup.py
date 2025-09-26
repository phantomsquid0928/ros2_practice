from setuptools import find_packages, setup

package_name = 'sub_pjt3'

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages',
            ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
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
            'image_parser = sub_pjt3.image_parser:main',
            'image_parser_hsv = sub_pjt3.image_parser_hsv:main',
            'image_parser_binarization = sub_pjt3.image_parser_binarization:main',
            'image_lane_roi = sub_pjt3.image_lane_roi:main',
            'image_lane_bev = sub_pjt3.image_lane_bev:main',
        ],
    },
)
