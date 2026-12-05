"""
Capítulo 9 · Tráfico con el Traffic Manager y cambios de clima.

Crea N vehículos con piloto automático y va cambiando el clima cada pocos segundos.

    python python/07_trafico_y_clima.py --vehiculos 30
    python python/07_trafico_y_clima.py --vehiculos 50 --semilla 7

Ctrl + C para terminar (todo se destruye al salir).
"""

import random

import carla

from carla_comun import argumentos, conectar, destruir, modo_sincrono

p = argumentos(__doc__)
p.add_argument("--vehiculos", type=int, default=30)
p.add_argument("--semilla", type=int, default=0)
p.add_argument("--segundos-clima", type=float, default=8.0)
args = p.parse_args()

DELTA = 0.05
random.seed(args.semilla)

CLIMAS = {
    "Despejado al mediodía": carla.WeatherParameters.ClearNoon,
    "Nublado al mediodía": carla.WeatherParameters.CloudyNoon,
    "Lluvia fuerte": carla.WeatherParameters.HardRainNoon,
    "Mojado al atardecer": carla.WeatherParameters.WetSunset,
    "Noche despejada": carla.WeatherParameters(sun_altitude_angle=-30.0, cloudiness=10.0),
    "Niebla": carla.WeatherParameters(fog_density=60.0, fog_distance=5.0, sun_altitude_angle=40.0),
}

client, world = conectar(args)
original = modo_sincrono(world, delta=DELTA)
clima_original = world.get_weather()

tm = client.get_trafficmanager(8000)
tm.set_synchronous_mode(True)
tm.set_random_device_seed(args.semilla)          # tráfico reproducible
tm.set_global_distance_to_leading_vehicle(2.5)   # metros de separación
tm.global_percentage_speed_difference(10.0)      # 10 % más lento que el límite

ids = []
try:
    lib = world.get_blueprint_library()
    autos = [bp for bp in lib.filter("vehicle.*")
             if bp.has_attribute("number_of_wheels") and bp.get_attribute("number_of_wheels").as_int() == 4]
    puntos = world.get_map().get_spawn_points()
    random.shuffle(puntos)

    # Crear todos los vehículos en un solo lote (mucho más rápido que uno por uno)
    lote = []
    for tf in puntos[: args.vehiculos]:
        bp = random.choice(autos)
        if bp.has_attribute("color"):
            bp.set_attribute("color", random.choice(bp.get_attribute("color").recommended_values))
        lote.append(carla.command.SpawnActor(bp, tf)
                    .then(carla.command.SetAutopilot(carla.command.FutureActor, True, tm.get_port())))
    for r in client.apply_batch_sync(lote, True):
        if not r.error:
            ids.append(r.actor_id)
    print(f"{len(ids)} vehículos creados con piloto automático")

    nombres = list(CLIMAS)
    pasos_clima = int(args.segundos_clima / DELTA)
    paso = 0
    while True:
        if paso % pasos_clima == 0:
            nombre = nombres[(paso // pasos_clima) % len(nombres)]
            world.set_weather(CLIMAS[nombre])
            print("Clima:", nombre)
        world.tick()
        paso += 1
except KeyboardInterrupt:
    pass
finally:
    destruir(client, [world.get_actor(i) for i in ids])
    world.set_weather(clima_original)
    tm.set_synchronous_mode(False)
    world.apply_settings(original)
    print("Listo: tráfico destruido y clima restaurado.")
