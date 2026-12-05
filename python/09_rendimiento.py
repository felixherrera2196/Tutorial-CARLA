"""
Capítulo 10 · Medir qué tan rápido simula tu equipo.

Corre N pasos en modo síncrono con un vehículo y un LiDAR, y reporta pasos por
segundo y el "factor de tiempo real". Prueba con y sin render para comparar.

    python python/09_rendimiento.py
    python python/09_rendimiento.py --sin-render
    python python/09_rendimiento.py --sin-lidar --sin-render
"""

import queue
import time

import carla

from carla_comun import argumentos, conectar, crear_vehiculo, destruir, modo_sincrono

p = argumentos(__doc__)
p.add_argument("--pasos", type=int, default=400)
p.add_argument("--delta", type=float, default=0.05)
p.add_argument("--sin-render", action="store_true")
p.add_argument("--sin-lidar", action="store_true")
args = p.parse_args()

client, world = conectar(args)
original = modo_sincrono(world, delta=args.delta, sin_render=args.sin_render)
tm = client.get_trafficmanager(8000)
tm.set_synchronous_mode(True)
vehiculo = lidar = None

try:
    vehiculo = crear_vehiculo(world)
    vehiculo.set_autopilot(True, tm.get_port())
    cola = queue.Queue()
    if not args.sin_lidar:
        bp = world.get_blueprint_library().find("sensor.lidar.ray_cast")
        bp.set_attribute("channels", "16")
        bp.set_attribute("range", "30")
        bp.set_attribute("points_per_second", "300000")
        bp.set_attribute("rotation_frequency", str(1.0 / args.delta))
        lidar = world.spawn_actor(bp, carla.Transform(carla.Location(z=1.8)), attach_to=vehiculo)
        lidar.listen(cola.put)

    for _ in range(20):                 # calentamiento
        world.tick()
        if lidar:
            cola.get(timeout=5.0)

    t0 = time.perf_counter()
    puntos = 0
    for _ in range(args.pasos):
        world.tick()
        if lidar:
            puntos += len(cola.get(timeout=5.0))
    seg = time.perf_counter() - t0
finally:
    destruir(client, [lidar, vehiculo])
    tm.set_synchronous_mode(False)
    world.apply_settings(original)

simulado = args.pasos * args.delta
print(f"Render: {'NO' if args.sin_render else 'sí'} | LiDAR: {'NO' if args.sin_lidar else 'sí'}")
print(f"{args.pasos} pasos en {seg:.1f} s  ->  {args.pasos / seg:.1f} pasos/s")
print(f"Factor de tiempo real: {simulado / seg:.2f}x  (> 1 = más rápido que la realidad)")
if not args.sin_lidar:
    print(f"Puntos de LiDAR por paso (promedio): {puntos / args.pasos:.0f}")
