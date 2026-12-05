"""Pruebas que no necesitan CARLA: sectores del LiDAR y campos potenciales.

    python tests/test_sin_simulador.py
"""

import sys
import types
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
sys.modules.setdefault("carla", types.ModuleType("carla"))   # stub para importar scenarios sin CARLA

from lidar_utils import points_to_sectors, sector_centers  # noqa: E402
from neuroevolucion import (AlgoritmoGenetico, ConfigAG, RedNeuronal,  # noqa: E402
                            aptitud_episodio, vector_entrada)
from potential_fields import PotentialFieldController  # noqa: E402
from scenarios import SCENARIOS, jitter_layout  # noqa: E402

RANGE = 30.0


def pts(*xyz):
    return np.array([[x, y, z, 1.0] for x, y, z in xyz], dtype=np.float32)


def test_centros():
    c = np.degrees(sector_centers(5, 180))
    assert np.allclose(c, [-72, -36, 0, 36, 72])


def test_vacio_es_libre():
    assert np.allclose(points_to_sectors(np.zeros((0, 4)), RANGE), 1.0)


def test_obstaculo_al_frente():
    s = points_to_sectors(pts((6.0, 0.0, 0.0)), RANGE)
    assert np.isclose(s[2], 6.0 / RANGE) and np.allclose(np.delete(s, 2), 1.0)


def test_derecha_es_y_positivo():
    s = points_to_sectors(pts((5.0, 5.0, 0.0)), RANGE)  # 45° a la derecha
    assert s[3] < 1.0 and s[1] == 1.0


def test_filtra_suelo_y_vehiculo():
    s = points_to_sectors(pts((8.0, 0.0, -0.75), (1.0, 0.0, 0.0)), RANGE,
                          sensor_height=0.8, self_box=(0.0, 0.0, 2.7, 1.2))
    assert np.allclose(s, 1.0)


def test_ignora_detras():
    assert np.allclose(points_to_sectors(pts((-5.0, 0.0, 0.0)), RANGE), 1.0)


def obs(sectors, goal_angle=0.0, speed=5.0):
    return {"sectors": np.array(sectors, dtype=np.float32), "goal_angle": goal_angle, "speed": speed}


def test_pf_libre_va_recto():
    accel, steer = PotentialFieldController().act(obs([1, 1, 1, 1, 1]))
    assert abs(steer) < 1e-6 and accel > 0


def test_pf_esquiva_a_la_izquierda():
    # Obstáculo cerca, adelante a la derecha -> girar a la izquierda (steer < 0).
    _, steer = PotentialFieldController().act(obs([1, 1, 1, 0.1, 1]))
    assert steer < 0


def test_pf_frena_con_obstaculo_al_frente():
    accel, _ = PotentialFieldController().act(obs([1, 1, 0.05, 1, 1], speed=8.0))
    assert accel < 0


def test_pf_sigue_la_meta():
    _, steer = PotentialFieldController().act(obs([1, 1, 1, 1, 1], goal_angle=0.25))
    assert steer > 0


# ---------------------------- Neuroevolución ---------------------------- #
def test_red_tamano_y_rango():
    red = RedNeuronal((6, 8, 2))
    assert red.n_genes == 6 * 8 + 8 + 8 * 2 + 2
    red.set_genoma(np.random.default_rng(0).normal(0, 3, red.n_genes))
    a, v = red.act(obs([0.2, 0.5, 1, 0.3, 0.9], goal_angle=0.1))
    assert -1 <= a <= 1 and -1 <= v <= 1


def test_entrada_sin_meta():
    assert vector_entrada(obs([1, 1, 1, 1, 1]), usar_meta=False).shape == (5,)
    assert vector_entrada(obs([1, 1, 1, 1, 1]), usar_meta=True).shape == (6,)


def test_ag_optimiza_problema_simple():
    objetivo = np.linspace(-1, 1, 10)
    ag = AlgoritmoGenetico(10, ConfigAG(poblacion=30, semilla=1))
    inicial = max(-np.sum((g - objetivo) ** 2) for g in ag.poblacion)
    for _ in range(60):
        ag.siguiente_generacion([-np.sum((g - objetivo) ** 2) for g in ag.poblacion])
    final = max(-np.sum((g - objetivo) ** 2) for g in ag.poblacion)
    assert final > inicial and final > -0.5


def test_ag_elitismo_no_empeora():
    ag = AlgoritmoGenetico(4, ConfigAG(poblacion=10, elite=2, semilla=3))
    f = lambda g: -float(np.sum(g ** 2))
    mejor = max(f(g) for g in ag.poblacion)
    for _ in range(10):
        ag.siguiente_generacion([f(g) for g in ag.poblacion])
        nuevo = max(f(g) for g in ag.poblacion)
        assert nuevo >= mejor - 1e-6
        mejor = nuevo


def test_ag_guardar_y_continuar():
    a = AlgoritmoGenetico(5, ConfigAG(poblacion=6, semilla=7))
    a.siguiente_generacion(np.arange(6.0))
    b = AlgoritmoGenetico(5, ConfigAG(poblacion=6, semilla=99))
    b.cargar_estado(a.estado())
    a.siguiente_generacion(np.arange(6.0))
    b.siguiente_generacion(np.arange(6.0))
    assert np.allclose(a.poblacion, b.poblacion)


def info(progress=0.0, time=10.0, success=False, collision=False, stuck=False):
    return {"progress": progress, "time": time, "success": success, "collision": collision, "stuck": stuck}


def test_aptitud_ordena_bien():
    exito = aptitud_episodio(info(80, 12, success=True), 40)
    exito_lento = aptitud_episodio(info(80, 30, success=True), 40)
    choque_lejos = aptitud_episodio(info(60, 8, collision=True), 40)
    choque_cerca = aptitud_episodio(info(10, 3, collision=True), 40)
    quieto = aptitud_episodio(info(0.5, 4, stuck=True), 40)
    assert exito > exito_lento > choque_lejos > choque_cerca > quieto


# ------------------------------ Escenarios ------------------------------ #
def test_ruido_reproducible():
    base = SCENARIOS["disperso"]
    assert jitter_layout(base, 3) == jitter_layout(base, 3)
    assert jitter_layout(base, 3) != jitter_layout(base, 4)
    assert len(jitter_layout(SCENARIOS["trampa_u"], 1)) == len(SCENARIOS["trampa_u"])


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print("ok ", t.__name__)
    print(f"{len(tests)} pruebas pasaron")
