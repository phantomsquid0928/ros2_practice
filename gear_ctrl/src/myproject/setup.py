from setuptools import find_packages, setup
import os

package_name = 'myproject'

# 소스 트리에서 mgeo_data 루트
MGEODATA_SRC = os.path.join(package_name, 'lib', 'mgeo_data')

def walk_data_dir(root_dir: str):
    """root_dir 이하 모든 파일을 data_files 형식으로 전개."""
    entries = []
    if not os.path.isdir(root_dir):
        return entries
    for cur, _dirs, files in os.walk(root_dir):
        if not files:
            continue
        rel = os.path.relpath(cur, root_dir)  # '' 또는 'sub/dir'
        install_dir = os.path.join('share', package_name, 'mgeo_data', rel)
        file_list = [os.path.join(cur, f) for f in files]
        entries.append((install_dir, file_list))
    return entries

data_files = [
    # ament 인덱스(패키지 인식용 마커)
    ('share/ament_index/resource_index/packages', [os.path.join('resource', package_name)]),
    # package.xml
    ('share/' + package_name, ['package.xml']),
]
# mgeo_data 전체 복사
data_files += walk_data_dir(MGEODATA_SRC)

setup(
    name=package_name,
    version='0.0.0',
    packages=find_packages(exclude=['test']),
    data_files=data_files,  # ← 콤마 필수!
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='squid0928',
    maintainer_email='squid0928@todo.todo',
    description='TODO: Package description',
    license='TODO: License declaration',
    extras_require={
        'test': ['pytest'],
    },
    entry_points={
        'console_scripts': [
            'morai_pub = myproject.test:main',
            'lidar = myproject.lidar3d:main',
            'map = myproject.map:main',
            'path = myproject.dijkstra:main',
            'gps = myproject.gpsimuparser:main',
            'cast = myproject.caster:main',
        ],
    },
)
