from setuptools import find_packages, setup

package_name = 'sub_pjt2'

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
            'gps_parser = sub_pjt2.gps_parser:main',
            'gpsimu_parser = sub_pjt2.gpsimu_parser:main',
            'tf_pub = sub_pjt2.tf_pub:main',
            'mgeo_pub = sub_pjt2.mgeo_pub:main',
            'path_maker = sub_pjt2.path_maker:main',
            'local_path_pub = sub_pjt2.local_path_pub:main',
            'global_path_pub = sub_pjt2.global_path_pub:main',
            'tf_static = sub_pjt2.tf_static:main',
        ],
    },
)
