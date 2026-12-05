"""
Capítulo 5 · Tu primer script: conectarte y conocer el mundo.

Imprime la versión, el mapa, los mapas disponibles, cuántos puntos de salida hay,
qué tipos de blueprints existen y el clima actual.

    python python/01_hola_carla.py
    python python/01_hola_carla.py --mapa Town03_Opt
"""

from collections import Counter

from carla_comun import argumentos, conectar

args = argumentos(__doc__).parse_args()
client, world = conectar(args)

print("Versión del servidor:", client.get_server_version())
print("Mapa actual:         ", world.get_map().name)

print("\nMapas disponibles:")
for nombre in sorted(client.get_available_maps()):
    print("  ", nombre.split("/")[-1])

puntos = world.get_map().get_spawn_points()
print(f"\nPuntos de salida para vehículos: {len(puntos)}")
print("  El primero está en", puntos[0].location)

lib = world.get_blueprint_library()
categorias = Counter(bp.id.split(".")[0] for bp in lib)
print("\nBlueprints por categoría:")
for cat, n in categorias.most_common():
    print(f"   {cat:10s} {n}")

print("\nAlgunos vehículos:", [bp.id for bp in lib.filter("vehicle.*")][:8])
print("Sensores:", sorted(bp.id for bp in lib.filter("sensor.*")))

actores = world.get_actors()
print(f"\nActores en el mundo ahora: {len(actores)}")
print("  Vehículos:", len(actores.filter("vehicle.*")), "| Peatones:", len(actores.filter("walker.*")))

print("\nClima actual:", world.get_weather())
