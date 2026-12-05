"""Mundo 2D de juguete con la MISMA interfaz que CarlaEnv: reset(), step(), close().

Sirve para aprender y depurar sin abrir CARLA:
  - el vehículo es un modelo de bicicleta (acelerador/freno y volante),
  - los obstáculos son círculos colocados con los mismos escenarios de scenarios.py,
  - la calle tiene bordes (como las banquetas en CARLA): tocarlos cuenta como choque,
  - el "LiDAR" son puntos sobre el borde de cada obstáculo, convertidos a sectores
    con la misma función que en CARLA (lidar_utils.points_to_sectors).

Ejes: x adelante (hacia la meta), y a la derecha, igual que en CARLA.
"""

from __future__ import annotations

import math
import sys
import types

import numpy as np

sys.modules.setdefault("carla", types.ModuleType("carla"))   # no se necesita CARLA aquí

from carla_env import EnvConfig  # noqa: E402
from lidar_utils import points_to_sectors  # noqa: E402
from scenarios import SCENARIOS, jitter_layout  # noqa: E402

RADIO_OBSTACULO = 0.6   # m
RADIO_CHOQUE = 1.6      # m: distancia centro-auto a centro-obstáculo que cuenta como choque
DIST_EJES = 2.9         # m
GIRO_MAX = math.radians(35)
MEDIO_ANCHO_AUTO = 1.0  # m


class MundoJuguete:
    def __init__(self, cfg: EnvConfig | None = None, medio_ancho_calle: float = 8.0):
        self.cfg = cfg or EnvConfig()
        self.medio_ancho_calle = medio_ancho_calle   # m desde el centro hasta cada banqueta
        self.trayectoria = []

    def reset(self, scenario="abierto", seed=None, spawn_index=None):
        layout = SCENARIOS[scenario] if isinstance(scenario, str) else scenario
        if seed is not None:
            layout = jitter_layout(layout, seed)
        self.obs_xy = np.array(layout, dtype=float).reshape(-1, 2)
        ang = np.linspace(0, 2 * np.pi, 24, endpoint=False)
        circulo = RADIO_OBSTACULO * np.c_[np.cos(ang), np.sin(ang)]
        partes = [c + circulo for c in self.obs_xy]
        bordes_x = np.arange(-10.0, self.cfg.goal_distance + 30.0, 0.5)
        for lado in (-1, 1):                                        # banquetas izquierda y derecha
            partes.append(np.c_[bordes_x, np.full_like(bordes_x, lado * self.medio_ancho_calle)])
        self.puntos = np.concatenate(partes)
        self.x = self.y = self.yaw = self.v = 0.0
        self.t, self.path = 0.0, 0.0
        self.trayectoria = [(0.0, 0.0)]
        return self._obs()

    def _obs(self):
        c = self.cfg
        if len(self.puntos):
            dx, dy = self.puntos[:, 0] - self.x, self.puntos[:, 1] - self.y
            cy, sy = math.cos(self.yaw), math.sin(self.yaw)
            lx, ly = dx * cy + dy * sy, -dx * sy + dy * cy          # al marco del vehículo
            cerca = np.hypot(lx, ly) < c.lidar_range
            pts = np.c_[lx[cerca], ly[cerca], np.zeros(cerca.sum()), np.ones(cerca.sum())].astype(np.float32)
        else:
            pts = np.zeros((0, 4), np.float32)
        sectores = points_to_sectors(pts, c.lidar_range, c.n_sectors, c.sector_fov,
                                     c.lidar_height, -1.0)          # sin suelo en 2D
        gx, gy = c.goal_distance - self.x, -self.y
        ga = math.atan2(-gx * math.sin(self.yaw) + gy * math.cos(self.yaw),
                        gx * math.cos(self.yaw) + gy * math.sin(self.yaw))
        return {"sectors": sectores, "goal_angle": ga / math.pi,
                "goal_distance": math.hypot(gx, gy), "speed": self.v}

    def step(self, action):
        c = self.cfg
        a = float(np.clip(action[0], -1, 1))
        s = float(np.clip(action[1], -1, 1))
        dt = c.fixed_delta
        acel = 4.0 * a if a > 0 else 8.0 * a                       # m/s²: frena más fuerte de lo que acelera
        self.v = max(0.0, self.v + (acel - 0.05 * self.v) * dt)
        self.yaw += self.v / DIST_EJES * math.tan(s * GIRO_MAX) * dt
        nx = self.x + self.v * math.cos(self.yaw) * dt
        ny = self.y + self.v * math.sin(self.yaw) * dt
        self.path += math.hypot(nx - self.x, ny - self.y)
        self.x, self.y, self.t = nx, ny, self.t + dt
        self.trayectoria.append((self.x, self.y))

        n = int(c.stuck_seconds / dt)
        choque = (bool(len(self.obs_xy)) and float(
            np.min(np.hypot(self.obs_xy[:, 0] - self.x, self.obs_xy[:, 1] - self.y))) < RADIO_CHOQUE) \
            or abs(self.y) > self.medio_ancho_calle - MEDIO_ANCHO_AUTO
        atorado = len(self.trayectoria) > n and math.dist(self.trayectoria[-n], self.trayectoria[-1]) < c.stuck_min_distance
        exito = self.x >= c.goal_distance
        tiempo = self.t >= c.max_seconds
        info = {"progress": self.x, "lateral_offset": abs(self.y), "path_length": self.path,
                "speed": self.v, "time": self.t, "collision": choque,
                "collision_with": "obstaculo" if choque else None,
                "stuck": atorado, "success": exito, "timeout": tiempo}
        return self._obs(), choque or atorado or exito or tiempo, info

    def close(self):
        pass


def correr(mundo: MundoJuguete, controlador, escenario="disperso", seed=None):
    """Corre un episodio y devuelve (info, trayectoria como arreglo N x 2)."""
    obs = mundo.reset(escenario, seed=seed)
    done, info = False, {}
    while not done:
        obs, done, info = mundo.step(controlador.act(obs))
    return info, np.array(mundo.trayectoria)


def dibujar_escenario(ax, mundo: MundoJuguete, meta=True):
    """Dibuja obstáculos (vista desde arriba: x hacia arriba, y hacia la derecha)."""
    import matplotlib.patches as mpatches

    for fx, ly in mundo.obs_xy:
        ax.add_patch(mpatches.Circle((ly, fx), RADIO_OBSTACULO, color="#555555"))
    for lado in (-1, 1):
        ax.axvline(lado * mundo.medio_ancho_calle, color="#999999", lw=3)   # banquetas
    if meta:
        ax.axhline(mundo.cfg.goal_distance, color="#2a9d8f", ls="--", lw=1)
        ax.text(0, mundo.cfg.goal_distance + 1.5, "meta", ha="center", color="#2a9d8f")
    ax.set_aspect("equal")
    ax.set_xlabel("lateral y (m) →  derecha")
    ax.set_ylabel("adelante x (m)")
