"""
Capítulo 8 · Waypoints: generar una ruta sobre el carril, dibujarla y seguirla
con un controlador clásico (Pure Pursuit para el volante + PI para la velocidad).

    python python/06_waypoints.py
    python python/06_waypoints.py --distancia 300 --velocidad 30

Este script es la base del segundo artículo (seguir waypoints).
"""

import math

import carla

from carla_comun import argumentos, conectar, crear_vehiculo, destruir, modo_sincrono, seguir_con_camara

p = argumentos(__doc__)
p.add_argument("--salida", type=int, default=0)
p.add_argument("--distancia", type=float, default=200.0, help="largo de la ruta en metros")
p.add_argument("--separacion", type=float, default=2.0, help="metros entre waypoints")
p.add_argument("--velocidad", type=float, default=25.0, help="km/h objetivo")
args = p.parse_args()

DELTA = 0.05
LOOKAHEAD = 6.0      # metros: qué tan adelante "mira" el Pure Pursuit
DIST_EJES = 2.9      # distancia entre ejes aproximada (m)
MAX_GIRO = math.radians(70)

client, world = conectar(args)
original = modo_sincrono(world, delta=DELTA)
vehiculo = None

try:
    vehiculo = crear_vehiculo(world, args.salida)
    mapa = world.get_map()

    # 1) Generar la ruta: seguir el carril con wp.next()
    wp = mapa.get_waypoint(vehiculo.get_location())
    ruta = [wp]
    while len(ruta) * args.separacion < args.distancia:
        siguientes = wp.next(args.separacion)
        if not siguientes:
            break
        wp = siguientes[0]          # en una intersección hay varias opciones: tomamos la primera
        ruta.append(wp)
    print(f"Ruta con {len(ruta)} waypoints (calle {ruta[0].road_id}, carril {ruta[0].lane_id})")

    # 2) Dibujarla en el simulador (visible en la ventana de CARLA)
    for i, w in enumerate(ruta):
        world.debug.draw_point(w.transform.location + carla.Location(z=0.3), size=0.08,
                               color=carla.Color(0, 255, 0), life_time=120.0)
        if i % 10 == 0:
            world.debug.draw_string(w.transform.location + carla.Location(z=1.0), str(i),
                                    color=carla.Color(255, 255, 0), life_time=120.0)

    # 3) Seguirla
    integral = 0.0
    objetivo = args.velocidad / 3.6
    i_obj = 0
    for paso in range(int(120 / DELTA)):
        tf = vehiculo.get_transform()
        loc = tf.location
        yaw = math.radians(tf.rotation.yaw)

        # Siguiente waypoint que esté al menos LOOKAHEAD metros adelante
        while i_obj < len(ruta) - 1 and ruta[i_obj].transform.location.distance(loc) < LOOKAHEAD:
            i_obj += 1
        meta = ruta[i_obj].transform.location
        if i_obj == len(ruta) - 1 and meta.distance(loc) < 2.0:
            print("\n¡Ruta completada!")
            break

        # Pure Pursuit: ángulo hacia la meta en el marco del vehículo
        dx, dy = meta.x - loc.x, meta.y - loc.y
        alpha = math.atan2(dy, dx) - yaw
        alpha = math.atan2(math.sin(alpha), math.cos(alpha))   # normalizar a [-pi, pi]
        delta = math.atan2(2 * DIST_EJES * math.sin(alpha), LOOKAHEAD)
        volante = max(-1.0, min(1.0, delta / MAX_GIRO))

        # Control PI de velocidad
        v = vehiculo.get_velocity()
        rapidez = math.hypot(v.x, v.y)
        error = objetivo - rapidez
        integral = max(-10.0, min(10.0, integral + error * DELTA))
        u = 0.5 * error + 0.05 * integral
        control = carla.VehicleControl(throttle=max(0.0, min(1.0, u)),
                                       brake=max(0.0, min(1.0, -u)), steer=volante)
        vehiculo.apply_control(control)
        world.tick()
        seguir_con_camara(world, vehiculo)

        # Error lateral: distancia al waypoint más cercano del carril
        cercano = mapa.get_waypoint(loc).transform.location
        print(f"\rwaypoint {i_obj:3d}/{len(ruta) - 1}  {rapidez * 3.6:5.1f} km/h  "
              f"volante {volante:+.2f}  error lateral {cercano.distance(loc):4.2f} m", end="")
except KeyboardInterrupt:
    pass
finally:
    print()
    destruir(client, [vehiculo])
    world.apply_settings(original)
