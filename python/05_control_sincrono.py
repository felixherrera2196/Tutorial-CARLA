"""
Capítulo 7 · Modo síncrono y control manual del vehículo desde código.

El auto sigue un "guion" de acciones (acelerar, girar, frenar) y se detecta
cualquier choque. Si lo corres dos veces, el resultado es el mismo: eso es lo
que nos da el modo síncrono.

    python python/05_control_sincrono.py
    python python/05_control_sincrono.py --salida 3 --sin-render
"""

import carla

from carla_comun import argumentos, conectar, crear_vehiculo, destruir, modo_sincrono, seguir_con_camara

p = argumentos(__doc__)
p.add_argument("--salida", type=int, default=0)
p.add_argument("--sin-render", action="store_true")
args = p.parse_args()

DELTA = 0.05

# Guion: (segundos, acelerador, volante, freno)
GUION = [
    (3.0, 0.6, 0.0, 0.0),   # arrancar recto
    (2.0, 0.4, 0.3, 0.0),   # girar a la derecha (volante > 0)
    (2.0, 0.4, -0.3, 0.0),  # girar a la izquierda (volante < 0)
    (2.0, 0.0, 0.0, 1.0),   # frenar a fondo
]

client, world = conectar(args)
original = modo_sincrono(world, delta=DELTA, sin_render=args.sin_render)
vehiculo = sensor_choque = None
choques = []

try:
    vehiculo = crear_vehiculo(world, args.salida)
    bp = world.get_blueprint_library().find("sensor.other.collision")
    sensor_choque = world.spawn_actor(bp, carla.Transform(), attach_to=vehiculo)
    sensor_choque.listen(lambda e: choques.append(e.other_actor.type_id))

    # Unos pasos quieto para que el auto "caiga" al piso
    for _ in range(10):
        world.tick()

    t = 0.0
    for duracion, acel, volante, freno in GUION:
        control = carla.VehicleControl(throttle=acel, steer=volante, brake=freno)
        for _ in range(int(duracion / DELTA)):
            vehiculo.apply_control(control)
            world.tick()
            t += DELTA
            seguir_con_camara(world, vehiculo)
        v = vehiculo.get_velocity()
        loc = vehiculo.get_location()
        print(f"t={t:4.1f}s  acel={acel:.1f} volante={volante:+.1f} freno={freno:.1f}  "
              f"-> {3.6 * (v.x**2 + v.y**2) ** 0.5:5.1f} km/h  en ({loc.x:7.2f}, {loc.y:7.2f})")

    print("Choques:", choques if choques else "ninguno")
finally:
    destruir(client, [sensor_choque, vehiculo])
    world.apply_settings(original)
