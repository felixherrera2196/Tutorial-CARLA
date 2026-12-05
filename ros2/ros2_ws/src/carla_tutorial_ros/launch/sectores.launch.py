"""Capítulo 12 · Arranca el cálculo de sectores, el radar y el velocímetro con un solo comando.

    ros2 launch carla_tutorial_ros sectores.launch.py
    ros2 launch carla_tutorial_ros sectores.launch.py topic_lidar:=/carla/ego/lidar/point_cloud
"""

import os

from ament_index_python.packages import get_package_share_directory
from launch import LaunchDescription
from launch.actions import DeclareLaunchArgument
from launch.substitutions import LaunchConfiguration
from launch_ros.actions import Node


def generate_launch_description():
    config = os.path.join(get_package_share_directory('carla_tutorial_ros'), 'config', 'sectores.yaml')
    topic_lidar = LaunchConfiguration('topic_lidar')
    sim_time = {'use_sim_time': True}   # usar el reloj de CARLA (/clock)

    return LaunchDescription([
        DeclareLaunchArgument('topic_lidar', default_value='/carla/ego/lidar'),
        Node(package='carla_tutorial_ros', executable='sectores_lidar', name='sectores_lidar',
             parameters=[config, sim_time, {'topic_lidar': topic_lidar}]),
        Node(package='carla_tutorial_ros', executable='radar_sectores', name='radar_sectores',
             parameters=[config, sim_time], output='screen'),
        Node(package='carla_tutorial_ros', executable='velocimetro', name='velocimetro',
             parameters=[sim_time], output='screen'),
    ])
