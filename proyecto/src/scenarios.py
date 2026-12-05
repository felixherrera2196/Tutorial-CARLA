"""Escenarios de obstáculos estáticos.

Cada obstáculo se define como (adelante_m, lateral_m) respecto al punto de
salida del vehículo: adelante sigue la dirección inicial del auto y lateral
positivo es a la derecha. Así el mismo escenario se puede poner en cualquier
mapa o punto de salida, y siempre queda igual.
"""

from __future__ import annotations

import carla


def _wall(forward_from, forward_to, lateral, step=1.5):
    """Fila de obstáculos paralela a la dirección de avance."""
    pts, f = [], forward_from
    while f <= forward_to + 1e-6:
        pts.append((f, lateral))
        f += step
    return pts


def _cross_wall(forward, lateral_from, lateral_to, step=1.5):
    """Fila de obstáculos perpendicular a la dirección de avance."""
    pts, l = [], lateral_from
    while l <= lateral_to + 1e-6:
        pts.append((forward, l))
        l += step
    return pts


SCENARIOS = {
    # Sin obstáculos: sirve para revisar que el vehículo avanza y para medir velocidad.
    "abierto": [],
    # Obstáculos sueltos alternando de lado.
    "disperso": [(20.0, 0.0), (35.0, -2.5), (50.0, 2.0), (65.0, -1.0)],
    # Pasillo estrecho: los campos potenciales tienden a oscilar aquí.
    "pasillo": _wall(25.0, 55.0, -2.4) + _wall(25.0, 55.0, 2.4),
    # Trampa en "U" abierta hacia el auto: mínimo local clásico de los campos potenciales.
    "trampa_u": _cross_wall(35.0, -4.5, 4.5) + _wall(26.0, 34.0, -4.5) + _wall(26.0, 34.0, 4.5),
}

# Blueprints que se intentan en orden. Si ninguno existe en tu versión
# de CARLA, se usan vehículos estacionados.
OBSTACLE_BLUEPRINTS = (
    "static.prop.streetbarrier",
    "static.prop.constructioncone",
    "static.prop.trafficcone01",
)


def obstacle_blueprint(bp_lib):
    for name in OBSTACLE_BLUEPRINTS:
        found = bp_lib.filter(name)
        if found:
            return found[0], False
    vehicles = [bp for bp in bp_lib.filter("vehicle.*")
                if bp.has_attribute("number_of_wheels")
                and bp.get_attribute("number_of_wheels").as_int() == 4]
    return vehicles[0], True


def jitter_layout(layout, seed, forward_std=1.0, lateral_std=0.4):
    """Mueve un poco cada obstáculo (ruido gaussiano reproducible con la semilla).

    Las paredes (pasillo, trampa) se mueven en bloque para que no se abran huecos:
    se aplica el mismo desplazamiento a todo el escenario más un ruido chico por pieza.
    """
    import numpy as np

    rng = np.random.default_rng(seed)
    shift_f = rng.normal(0.0, forward_std)
    shift_l = rng.normal(0.0, lateral_std)
    out = []
    for f, l in layout:
        out.append((f + shift_f + rng.normal(0.0, 0.1), l + shift_l + rng.normal(0.0, 0.05)))
    return out


def spawn_obstacles(world, bp_lib, start: carla.Transform, layout):
    """Coloca los obstáculos y devuelve la lista de actores creados."""
    bp, is_vehicle = obstacle_blueprint(bp_lib)
    fwd = start.get_forward_vector()
    right = start.get_right_vector()
    actors, failed = [], 0

    for f, l in layout:
        loc = carla.Location(
            x=start.location.x + fwd.x * f + right.x * l,
            y=start.location.y + fwd.y * f + right.y * l,
            z=start.location.z + 0.3,
        )
        tf = carla.Transform(loc, carla.Rotation(yaw=start.rotation.yaw))
        actor = world.try_spawn_actor(bp, tf)
        if actor is None:
            failed += 1
            continue
        if is_vehicle:
            actor.set_simulate_physics(False)
        actors.append(actor)

    if failed:
        print(f"[aviso] {failed} obstáculo(s) no se pudieron colocar "
              "(chocan con algo del mapa). Prueba otro punto de salida.")
    return actors
