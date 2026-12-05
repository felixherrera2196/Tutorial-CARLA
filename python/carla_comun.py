"""
Funciones compartidas por los ejemplos: argumentos comunes, conexión y limpieza.

Todos los scripts aceptan:
  --host H       dirección del servidor de CARLA (por defecto localhost)
  --port N       puerto del servidor (por defecto 2000)
  --mapa NOMBRE  cargar otro mapa antes de empezar (ej. Town03_Opt). Sin esto se usa el que ya está cargado
"""

import argparse
import random
import sys

try:
    import carla
except ImportError:  # mensaje claro en vez de un traceback
    print("[ERROR] No se pudo importar carla.\n"
          "  1) ¿Activaste el entorno?   source ~/carla_venv/bin/activate\n"
          "  2) ¿Instalaste el cliente?  bash scripts/02_crear_entorno_python.sh")
    sys.exit(1)


def argumentos(descripcion: str) -> argparse.ArgumentParser:
    """Parser con las opciones comunes. Cada script puede agregar las suyas."""
    p = argparse.ArgumentParser(description=descripcion)
    p.add_argument("--host", default="localhost")
    p.add_argument("--port", type=int, default=2000)
    p.add_argument("--mapa", default=None, help="ej. Town03_Opt, Town10HD")
    return p


def conectar(args, timeout: float = 30.0):
    """Devuelve (client, world). Carga otro mapa si se pidió con --mapa."""
    client = carla.Client(args.host, args.port)
    client.set_timeout(timeout)
    try:
        if args.mapa:
            print(f"Cargando mapa {args.mapa} (puede tardar)...")
            world = client.load_world(args.mapa)
        else:
            world = client.get_world()
    except RuntimeError as e:
        print(f"[ERROR] No hay conexión con CARLA en {args.host}:{args.port}.\n"
              f"  ¿Está corriendo el servidor? (bash scripts/03_lanzar_carla.sh)\n  Detalle: {e}")
        sys.exit(1)
    return client, world


def blueprint_vehiculo(world, preferidos=("vehicle.lincoln.*", "vehicle.dodge.*", "vehicle.mini.*")):
    """Un vehículo de 4 ruedas. Prueba primero los preferidos, si no, cualquiera."""
    lib = world.get_blueprint_library()
    for patron in preferidos:
        encontrados = lib.filter(patron)
        if encontrados:
            return encontrados[0]
    autos = [bp for bp in lib.filter("vehicle.*")
             if bp.has_attribute("number_of_wheels")
             and bp.get_attribute("number_of_wheels").as_int() == 4]
    return random.choice(autos)


def crear_vehiculo(world, indice_salida=None, rol="hero"):
    """Crea un vehículo en un punto de salida (aleatorio si no se indica)."""
    bp = blueprint_vehiculo(world)
    if bp.has_attribute("role_name"):
        bp.set_attribute("role_name", rol)
    puntos = world.get_map().get_spawn_points()
    orden = [indice_salida] if indice_salida is not None else random.sample(range(len(puntos)), len(puntos))
    for i in orden:
        vehiculo = world.try_spawn_actor(bp, puntos[i])
        if vehiculo is not None:
            print(f"Vehículo {vehiculo.type_id} (id {vehiculo.id}) en el punto de salida {i}")
            return vehiculo
    raise RuntimeError("No se pudo crear el vehículo: todos los puntos de salida están ocupados.")


def seguir_con_camara(world, actor, distancia=8.0, altura=3.0):
    """Coloca la cámara del espectador detrás del actor (vista en tercera persona)."""
    tf = actor.get_transform()
    atras = tf.get_forward_vector() * -distancia
    pos = tf.location + atras + carla.Location(z=altura)
    world.get_spectator().set_transform(
        carla.Transform(pos, carla.Rotation(pitch=-15.0, yaw=tf.rotation.yaw)))


def modo_sincrono(world, delta=0.05, sin_render=False):
    """Activa el modo síncrono y devuelve la configuración original para restaurarla."""
    original = world.get_settings()
    s = world.get_settings()
    s.synchronous_mode = True
    s.fixed_delta_seconds = delta
    s.no_rendering_mode = sin_render
    world.apply_settings(s)
    return original


def destruir(client, actores):
    """Destruye una lista de actores (sensores primero)."""
    vivos = [a for a in actores if a is not None]
    for a in vivos:
        if a.type_id.startswith("sensor.") and a.is_listening:
            a.stop()
    if vivos:
        client.apply_batch([carla.command.DestroyActor(a) for a in vivos])
