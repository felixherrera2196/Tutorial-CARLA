"""
Capítulo 5 · Crear un vehículo, activarle el piloto automático y seguirlo con la cámara.

    python python/02_primer_vehiculo.py
    python python/02_primer_vehiculo.py --segundos 60 --salida 10

Ctrl + C para terminar (el vehículo se destruye al salir).
"""

import time

from carla_comun import argumentos, conectar, crear_vehiculo, destruir, seguir_con_camara

p = argumentos(__doc__)
p.add_argument("--segundos", type=float, default=30.0)
p.add_argument("--salida", type=int, default=None, help="índice del punto de salida")
args = p.parse_args()

client, world = conectar(args)
vehiculo = None
try:
    vehiculo = crear_vehiculo(world, args.salida)

    # El piloto automático lo maneja el Traffic Manager (puerto 8000 por defecto).
    tm = client.get_trafficmanager(8000)
    vehiculo.set_autopilot(True, tm.get_port())

    inicio = time.time()
    while time.time() - inicio < args.segundos:
        world.wait_for_tick()               # espera al siguiente paso del simulador
        seguir_con_camara(world, vehiculo)
        v = vehiculo.get_velocity()
        rapidez = 3.6 * (v.x**2 + v.y**2 + v.z**2) ** 0.5
        print(f"\rVelocidad: {rapidez:5.1f} km/h  Posición: {vehiculo.get_location()}", end="")
except KeyboardInterrupt:
    pass
finally:
    print("\nDestruyendo el vehículo...")
    destruir(client, [vehiculo])
