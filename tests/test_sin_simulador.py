"""Pruebas que no necesitan CARLA: sectores del LiDAR y campos potenciales.

    python tests/test_sin_simulador.py
"""

import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

from lidar_utils import points_to_sectors, sector_centers  # noqa: E402
from potential_fields import PotentialFieldController  # noqa: E402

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


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print("ok ", t.__name__)
    print(f"{len(tests)} pruebas pasaron")
