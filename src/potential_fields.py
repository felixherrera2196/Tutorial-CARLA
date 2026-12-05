"""Controlador clásico de campos potenciales artificiales.

Usa exactamente la misma observación que la red neuronal:
los sectores del LiDAR, el ángulo hacia la meta y la velocidad.
No depende de CARLA.
"""

import math
from dataclasses import dataclass

import numpy as np

from lidar_utils import sector_centers


@dataclass
class PFConfig:
    k_att: float = 1.0        # fuerza de atracción hacia la meta
    k_rep: float = 0.05       # fuerza de repulsión de los obstáculos
    influence: float = 0.35   # distancia normalizada a partir de la cual repele (0.35 * 30 m = 10.5 m)
    steer_gain: float = 1.5   # ganancia del volante
    v_max: float = 8.0        # m/s
    v_min: float = 2.0        # m/s
    slow_dist: float = 0.3    # distancia normalizada al frente donde empieza a frenar
    k_speed: float = 0.5      # ganancia proporcional de velocidad


class PotentialFieldController:
    def __init__(self, n_sectors: int = 5, fov_deg: float = 180.0, cfg: PFConfig | None = None):
        self.cfg = cfg or PFConfig()
        self.centers = sector_centers(n_sectors, fov_deg)
        self.n = n_sectors

    def forces(self, obs: dict) -> np.ndarray:
        """Fuerza total (x hacia adelante, y a la derecha)."""
        c = self.cfg
        phi = obs["goal_angle"] * math.pi  # goal_angle viene normalizado en [-1, 1]
        force = c.k_att * np.array([math.cos(phi), math.sin(phi)])

        for theta, d in zip(self.centers, obs["sectors"]):
            if d < c.influence:
                d = max(float(d), 1e-3)
                mag = c.k_rep * (1.0 / d - 1.0 / c.influence) / d**2
                force -= mag * np.array([math.cos(theta), math.sin(theta)])
        return force

    def act(self, obs: dict) -> tuple[float, float]:
        """Devuelve (acelerador/freno, volante), ambos en [-1, 1]."""
        c = self.cfg
        fx, fy = self.forces(obs)
        heading = math.atan2(fy, fx)  # > 0 = a la derecha
        steer = float(np.clip(c.steer_gain * heading / (math.pi / 2), -1.0, 1.0))

        # Velocidad objetivo según lo libre que esté el frente.
        mid = self.n // 2
        front = float(np.min(obs["sectors"][max(mid - 1, 0): mid + 2]))
        v_target = c.v_min + (c.v_max - c.v_min) * float(np.clip(front / c.slow_dist, 0.0, 1.0))
        accel = float(np.clip(c.k_speed * (v_target - obs["speed"]), -1.0, 1.0))
        return accel, steer
