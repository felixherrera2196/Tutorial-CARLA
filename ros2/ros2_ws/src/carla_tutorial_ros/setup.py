import os
from glob import glob

from setuptools import find_packages, setup

package_name = 'carla_tutorial_ros'

setup(
    name=package_name,
    version='1.0.0',
    packages=find_packages(exclude=['test']),
    data_files=[
        ('share/ament_index/resource_index/packages', ['resource/' + package_name]),
        ('share/' + package_name, ['package.xml']),
        (os.path.join('share', package_name, 'launch'), glob('launch/*.launch.py')),
        (os.path.join('share', package_name, 'config'), glob('config/*.yaml')),
    ],
    install_requires=['setuptools'],
    zip_safe=True,
    maintainer='Felix Alejandro Herrera Atilano',
    maintainer_email='felixherrera2196@users.noreply.github.com',
    description='Nodos de ROS 2 del Tutorial CARLA',
    license='MIT',
    entry_points={
        'console_scripts': [
            # Capítulo 12
            'sectores_lidar = carla_tutorial_ros.sectores_lidar:main',
            'radar_sectores = carla_tutorial_ros.radar_sectores:main',
            'velocimetro = carla_tutorial_ros.velocimetro:main',
        ],
    },
)
