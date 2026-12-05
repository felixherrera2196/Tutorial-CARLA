"""
Capítulo 9 · Grabar una simulación y volver a verla (recorder de CARLA).

La grabación guarda posiciones de todos los actores, no video. Se reproduce
dentro del simulador y la puedes ver desde cualquier ángulo.

    # 1) Graba 20 s de un auto con piloto automático
    python python/08_grabar_reproducir.py grabar --segundos 20

    # 2) Muestra qué hay en la grabación
    python python/08_grabar_reproducir.py info

    # 3) Reprodúcela siguiendo al vehículo (usa el id que imprimió "grabar")
    python python/08_grabar_reproducir.py reproducir --seguir <ID>
"""

import time

from carla_comun import argumentos, conectar, crear_vehiculo, destruir

ARCHIVO = "tutorial_grabacion.log"   # el servidor la guarda en su propia carpeta

p = argumentos(__doc__)
p.add_argument("accion", choices=["grabar", "info", "reproducir"])
p.add_argument("--segundos", type=float, default=20.0)
p.add_argument("--seguir", type=int, default=0, help="id del actor a seguir con la cámara (0 = libre)")
args = p.parse_args()

client, world = conectar(args)

if args.accion == "grabar":
    vehiculo = None
    try:
        vehiculo = crear_vehiculo(world)
        vehiculo.set_autopilot(True, client.get_trafficmanager(8000).get_port())
        ruta = client.start_recorder(ARCHIVO, True)   # True = guardar también colisiones y más detalle
        print("Grabando en:", ruta or ARCHIVO, "| id del vehículo:", vehiculo.id)
        time.sleep(args.segundos)
    finally:
        client.stop_recorder()
        destruir(client, [vehiculo])
        print("Grabación terminada.")

elif args.accion == "info":
    print(client.show_recorder_file_info(ARCHIVO, False))
    print("\nChoques registrados:")
    print(client.show_recorder_collisions(ARCHIVO, "v", "a"))

else:
    # reproducir(archivo, inicio, duración (0 = todo), id a seguir)
    print(client.replay_file(ARCHIVO, 0.0, 0.0, args.seguir))
