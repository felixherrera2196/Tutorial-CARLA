#!/usr/bin/env python3
"""Capítulo 12 · Velocímetro: lee la odometría del vehículo ego y muestra la velocidad.

Escucha: /carla/ego/odometry (nav_msgs/Odometry)  <- parámetro topic_odometria
"""

import math

import rclpy
from nav_msgs.msg import Odometry
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data


class Velocimetro(Node):

    def __init__(self):
        super().__init__('velocimetro')
        self.declare_parameter('topic_odometria', '/carla/ego/odometry')
        topic = self.get_parameter('topic_odometria').value
        self.create_subscription(Odometry, topic, self.al_recibir, qos_profile_sensor_data)
        self.get_logger().info(f'Escuchando {topic}')

    def al_recibir(self, msg):
        v = msg.twist.twist.linear
        kmh = 3.6 * math.sqrt(v.x ** 2 + v.y ** 2 + v.z ** 2)
        p = msg.pose.pose.position
        self.get_logger().info(f'{kmh:5.1f} km/h   x={p.x:7.1f}  y={p.y:7.1f}',
                               throttle_duration_sec=0.5)


def main(args=None):
    rclpy.init(args=args)
    nodo = Velocimetro()
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
