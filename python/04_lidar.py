"""
Capítulo 6 · LiDAR: leer la nube de puntos y dibujarla vista desde arriba.

Además imprime la distancia mínima en 5 sectores frontales, que es exactamente
la entrada que usaremos en el proyecto.

    python python/04_lidar.py
    python python/04_lidar.py --rango 30 --canales 32

Tecla q (sobre la ventana) para terminar.
"""

import queue

import carla
import cv2
import numpy as np

from carla_comun import argumentos, conectar, crear_vehiculo, destruir, modo_sincrono, seguir_con_camara

p = argumentos(__doc__)
p.add_argument("--rango", type=float, default=30.0)
p.add_argument("--canales", type=int, default=32)
args = p.parse_args()

DELTA = 0.05
ALTURA = 1.8
PIXELES = 600                       # tamaño de la imagen de vista superior
ESCALA = PIXELES / (2 * args.rango)  # pixeles por metro

client, world = conectar(args)
original = modo_sincrono(world, delta=DELTA)
tm = client.get_trafficmanager(8000)
tm.set_synchronous_mode(True)

vehiculo = lidar = None
try:
    vehiculo = crear_vehiculo(world)
    vehiculo.set_autopilot(True, tm.get_port())

    bp = world.get_blueprint_library().find("sensor.lidar.ray_cast")
    bp.set_attribute("range", str(args.rango))
    bp.set_attribute("channels", str(args.canales))
    bp.set_attribute("points_per_second", "500000")
    bp.set_attribute("upper_fov", "10")
    bp.set_attribute("lower_fov", "-30")
    bp.set_attribute("rotation_frequency", str(1.0 / DELTA))  # una vuelta por paso
    lidar = world.spawn_actor(bp, carla.Transform(carla.Location(z=ALTURA)), attach_to=vehiculo)

    cola = queue.Queue()
    lidar.listen(cola.put)

    while True:
        world.tick()
        medicion = cola.get(timeout=5.0)
        seguir_con_camara(world, vehiculo)

        # Cada punto: x (adelante), y (derecha), z (arriba), intensidad
        puntos = np.frombuffer(medicion.raw_data, dtype=np.float32).reshape(-1, 4)

        # Quitar el suelo: puntos a menos de 30 cm del piso
        obstaculos = puntos[puntos[:, 2] > -ALTURA + 0.3]

        # --- Vista superior ---
        img = np.zeros((PIXELES, PIXELES, 3), dtype=np.uint8)
        u = (PIXELES / 2 + puntos[:, 1] * ESCALA).astype(int)    # columna: y (derecha)
        v = (PIXELES / 2 - puntos[:, 0] * ESCALA).astype(int)    # fila: x (adelante = arriba)
        ok = (u >= 0) & (u < PIXELES) & (v >= 0) & (v < PIXELES)
        img[v[ok], u[ok]] = (90, 90, 90)                          # suelo y todo en gris
        u = (PIXELES / 2 + obstaculos[:, 1] * ESCALA).astype(int)
        v = (PIXELES / 2 - obstaculos[:, 0] * ESCALA).astype(int)
        ok = (u >= 0) & (u < PIXELES) & (v >= 0) & (v < PIXELES)
        img[v[ok], u[ok]] = (0, 255, 255)                         # obstáculos en amarillo
        cv2.circle(img, (PIXELES // 2, PIXELES // 2), 5, (0, 0, 255), -1)  # el auto

        # --- 5 sectores frontales (de izquierda a derecha) ---
        x, y = obstaculos[:, 0], obstaculos[:, 1]
        ang = np.degrees(np.arctan2(y, x))
        dist = np.hypot(x, y)
        lejos = dist > 3.0                                        # ignora el propio auto
        sectores = []
        for a0 in range(-90, 90, 36):
            m = lejos & (ang >= a0) & (ang < a0 + 36)
            sectores.append(dist[m].min() if m.any() else args.rango)
        texto = "  ".join(f"{d:5.1f}" for d in sectores)
        cv2.putText(img, f"Sectores [m]: {texto}", (10, 25),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
        cv2.putText(img, f"Puntos: {len(puntos)}", (10, 50),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

        cv2.imshow("LiDAR vista superior (q para salir)", img)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
except KeyboardInterrupt:
    pass
finally:
    cv2.destroyAllWindows()
    destruir(client, [lidar, vehiculo])
    tm.set_synchronous_mode(False)
    world.apply_settings(original)
