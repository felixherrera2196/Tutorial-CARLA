"""
Capítulo 11 · Vehículo "ego" con cámara y LiDAR publicados en ROS 2.

Requiere que el servidor se haya lanzado con ROS 2 activado:
    bash scripts/03_lanzar_carla.sh --ros2

Luego, en otra terminal (con el venv de CARLA, NO hace falta ROS 2 aquí):
    python python/10_ros2_ego.py

Y en una tercera terminal (con ROS 2):
    source /opt/ros/jazzy/setup.bash
    ros2 topic list

Ctrl + C para terminar.
"""

import time

import carla

from carla_comun import argumentos, blueprint_vehiculo, conectar, destruir, seguir_con_camara

p = argumentos(__doc__)
p.add_argument("--salida", type=int, default=0)
p.add_argument("--sin-piloto", action="store_true", help="no activar el piloto automático")
args = p.parse_args()

client, world = conectar(args)
actores = []

try:
    lib = world.get_blueprint_library()

    # 1) El vehículo: role_name "hero" y ros_name "ego" -> sus topics quedan bajo /carla/ego/...
    bp = blueprint_vehiculo(world)
    bp.set_attribute("role_name", "hero")
    if bp.has_attribute("ros_name"):
        bp.set_attribute("ros_name", "ego")
    else:
        print("[AVISO] Este blueprint no tiene 'ros_name'. ¿Tu CARLA tiene ROS 2 nativo?")
    ego = world.spawn_actor(bp, world.get_map().get_spawn_points()[args.salida])
    actores.append(ego)

    # 2) Sensores con su propio ros_name
    def sensor(tipo, nombre, montaje, **atributos):
        sbp = lib.find(tipo)
        for k, v in atributos.items():
            sbp.set_attribute(k, str(v))
        if sbp.has_attribute("ros_name"):
            sbp.set_attribute("ros_name", nombre)
        s = world.spawn_actor(sbp, montaje, attach_to=ego)
        s.enable_for_ros()           # publicar este sensor en ROS 2
        actores.append(s)
        return s

    sensor("sensor.camera.rgb", "camara_frontal",
           carla.Transform(carla.Location(x=1.5, z=2.4)), image_size_x=800, image_size_y=450)
    sensor("sensor.lidar.ray_cast", "lidar",
           carla.Transform(carla.Location(z=1.8)), channels=32, range=50,
           points_per_second=300000, rotation_frequency=20, upper_fov=10, lower_fov=-30)

    if not args.sin_piloto:
        ego.set_autopilot(True, client.get_trafficmanager(8000).get_port())

    print("Ego creado. Revisa los topics con:  ros2 topic list | grep carla")
    while True:
        world.wait_for_tick()
        seguir_con_camara(world, ego)
except KeyboardInterrupt:
    pass
finally:
    destruir(client, actores)
    time.sleep(0.5)
    print("Actores destruidos.")
