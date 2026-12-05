#!/usr/bin/env python3
"""Capítulo 12 · Convierte la nube de puntos del LiDAR de CARLA en 5 distancias por sector.

Escucha:  /carla/ego/lidar   (sensor_msgs/PointCloud2)  <- parámetro topic_lidar
Publica:  /carla/ego/sectores (std_msgs/Float32MultiArray), distancias normalizadas [0, 1]
          ordenadas de IZQUIERDA a DERECHA (igual que en el proyecto).

Ojo con los ejes: los mensajes de ROS siguen REP-103 (x adelante, y a la IZQUIERDA),
al revés que la API de Python de CARLA (y a la derecha). Por eso aquí el ángulo se invierte.
"""

import numpy as np
import rclpy
from rclpy.node import Node
from rclpy.qos import qos_profile_sensor_data
from sensor_msgs.msg import PointCloud2
from sensor_msgs_py import point_cloud2
from std_msgs.msg import Float32MultiArray


class SectoresLidar(Node):

    def __init__(self):
        super().__init__('sectores_lidar')
        self.declare_parameter('topic_lidar', '/carla/ego/lidar')
        self.declare_parameter('topic_salida', '/carla/ego/sectores')
        self.declare_parameter('rango', 30.0)          # m, para normalizar
        self.declare_parameter('n_sectores', 5)
        self.declare_parameter('fov', 180.0)           # grados al frente
        self.declare_parameter('altura_sensor', 1.8)   # m sobre el piso
        self.declare_parameter('margen_suelo', 0.3)    # m: más bajo que esto se ignora
        self.declare_parameter('radio_propio', 3.0)    # m: puntos más cerca son el propio auto

        entrada = self.get_parameter('topic_lidar').value
        salida = self.get_parameter('topic_salida').value
        self.pub = self.create_publisher(Float32MultiArray, salida, 10)
        self.create_subscription(PointCloud2, entrada, self.al_recibir, qos_profile_sensor_data)
        self.get_logger().info(f'Escuchando {entrada} -> publicando {salida}')

    def al_recibir(self, msg: PointCloud2):
        p = self.get_parameter
        rango = p('rango').value
        n = p('n_sectores').value
        fov = p('fov').value

        pts = point_cloud2.read_points_numpy(msg, field_names=('x', 'y', 'z'), skip_nans=True)
        x, y, z = pts[:, 0], pts[:, 1], pts[:, 2]

        dist = np.hypot(x, y)
        ok = (z > -p('altura_sensor').value + p('margen_suelo').value) & (dist > p('radio_propio').value)
        # REP-103: y positivo = izquierda. Invertimos para que positivo = derecha.
        ang = -np.degrees(np.arctan2(y[ok], x[ok]))
        dist = dist[ok]
        dentro = np.abs(ang) <= fov / 2
        ang, dist = ang[dentro], dist[dentro]

        sectores = np.full(n, rango, dtype=np.float32)
        if len(dist):
            idx = np.clip(((ang + fov / 2) / (fov / n)).astype(int), 0, n - 1)
            np.minimum.at(sectores, idx, dist.astype(np.float32))

        salida = Float32MultiArray()
        salida.data = (np.clip(sectores / rango, 0.0, 1.0)).tolist()
        self.pub.publish(salida)


def main(args=None):
    rclpy.init(args=args)
    nodo = SectoresLidar()
    try:
        rclpy.spin(nodo)
    except KeyboardInterrupt:
        pass
    finally:
        nodo.destroy_node()
        rclpy.try_shutdown()


if __name__ == '__main__':
    main()
