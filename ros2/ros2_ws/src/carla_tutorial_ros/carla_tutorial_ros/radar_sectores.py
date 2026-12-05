#!/usr/bin/env python3
"""Capítulo 12 · Muestra los 5 sectores como barras en la terminal.

Escucha: /carla/ego/sectores (std_msgs/Float32MultiArray)
"""

import rclpy
from rclpy.node import Node
from std_msgs.msg import Float32MultiArray

NOMBRES = ['izq ', 'i-f ', 'frente', 'd-f ', 'der ']


class RadarSectores(Node):

    def __init__(self):
        super().__init__('radar_sectores')
        self.declare_parameter('rango', 30.0)
        self.create_subscription(Float32MultiArray, '/carla/ego/sectores', self.al_recibir, 10)
        self.get_logger().info('Radar de sectores encendido 📡')

    def al_recibir(self, msg):
        rango = self.get_parameter('rango').value
        lineas = []
        for i, d in enumerate(msg.data):
            llenos = int(15 * (1.0 - d))              # más cerca = barra más larga
            nombre = NOMBRES[i] if i < len(NOMBRES) else f's{i}'
            lineas.append(f'{nombre:6s} {"█" * llenos}{"░" * (15 - llenos)} {d * rango:5.1f} m')
        minimo = min(msg.data) if msg.data else 1.0
        texto = '\n' + '\n'.join(lineas)
        if minimo < 0.15:
            self.get_logger().error(texto + '\n  ¡¡OBSTÁCULO MUY CERCA!! 🚨', throttle_duration_sec=0.5)
        else:
            self.get_logger().info(texto, throttle_duration_sec=0.5)


def main(args=None):
    rclpy.init(args=args)
    nodo = RadarSectores()
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
