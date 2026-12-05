"""Prueba de humo de todo el flujo SIN CARLA: entrenar -> evaluar -> resumen -> gráficas.

Reemplaza CarlaEnv por un mundo 2D de juguete (modelo de bicicleta + obstáculos de los
mismos escenarios), así se puede revisar que el código del proyecto corre de principio a
fin antes de gastar horas de simulador.

    python proyecto/tests/test_flujo_simulado.py
"""

import math
import shutil
import sys
import tempfile
import types
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.modules.setdefault("carla", types.ModuleType("carla"))   # stub: no se usa en el mundo de juguete

from carla_env import EnvConfig  # noqa: E402
from lidar_utils import points_to_sectors  # noqa: E402
from scenarios import SCENARIOS, jitter_layout  # noqa: E402


class MundoJuguete:
    """Imita la interfaz de CarlaEnv: reset(), step(), close(). x adelante, y derecha."""

    def __init__(self, cfg: EnvConfig | None = None):
        self.cfg = cfg or EnvConfig()

    def reset(self, scenario="abierto", seed=None, spawn_index=None):
        layout = SCENARIOS[scenario]
        if seed is not None:
            layout = jitter_layout(layout, seed)
        # Cada obstáculo es un círculo de 0.6 m de radio, muestreado como puntos de LiDAR
        ang = np.linspace(0, 2 * np.pi, 16, endpoint=False)
        self.obs_xy = np.array(layout, dtype=float).reshape(-1, 2)
        circulo = 0.6 * np.c_[np.cos(ang), np.sin(ang)]
        self.puntos = (np.concatenate([c + circulo for c in self.obs_xy])
                       if len(self.obs_xy) else np.zeros((0, 2)))
        self.x = self.y = self.yaw = self.v = 0.0
        self.t, self.path = 0.0, 0.0
        self.hist = []
        return self._obs()

    def _obs(self):
        c = self.cfg
        if len(self.puntos):
            dx, dy = self.puntos[:, 0] - self.x, self.puntos[:, 1] - self.y
            cy, sy = math.cos(self.yaw), math.sin(self.yaw)
            lx, ly = dx * cy + dy * sy, -dx * sy + dy * cy
            pts = np.c_[lx, ly, np.zeros_like(lx), np.ones_like(lx)].astype(np.float32)
            pts = pts[np.hypot(lx, ly) < c.lidar_range]
        else:
            pts = np.zeros((0, 4), np.float32)
        sect = points_to_sectors(pts, c.lidar_range, c.n_sectors, c.sector_fov, c.lidar_height, -1.0)
        gx, gy = c.goal_distance - self.x, -self.y
        ga = math.atan2(-gx * math.sin(self.yaw) + gy * math.cos(self.yaw),
                        gx * math.cos(self.yaw) + gy * math.sin(self.yaw))
        return {"sectors": sect, "goal_angle": ga / math.pi, "goal_distance": math.hypot(gx, gy), "speed": self.v}

    def step(self, action):
        c = self.cfg
        a, s = float(np.clip(action[0], -1, 1)), float(np.clip(action[1], -1, 1))
        dt = c.fixed_delta
        self.v = max(0.0, self.v + (4.0 * a if a > 0 else 8.0 * a) * dt - 0.05 * self.v * dt)
        self.yaw += self.v / 2.9 * math.tan(s * math.radians(35)) * dt
        nx, ny = self.x + self.v * math.cos(self.yaw) * dt, self.y + self.v * math.sin(self.yaw) * dt
        self.path += math.hypot(nx - self.x, ny - self.y)
        self.x, self.y, self.t = nx, ny, self.t + dt
        self.hist.append((self.x, self.y))
        n_hist = int(c.stuck_seconds / dt)
        choque = bool(len(self.obs_xy)) and np.min(np.hypot(self.obs_xy[:, 0] - self.x,
                                                            self.obs_xy[:, 1] - self.y)) < 1.6
        atorado = len(self.hist) > n_hist and math.dist(self.hist[-n_hist], self.hist[-1]) < c.stuck_min_distance
        exito = self.x >= c.goal_distance
        tiempo = self.t >= c.max_seconds
        info = {"progress": self.x, "lateral_offset": abs(self.y), "path_length": self.path,
                "speed": self.v, "time": self.t, "collision": choque, "collision_with": "obstaculo" if choque else None,
                "stuck": atorado, "success": exito, "timeout": tiempo}
        return self._obs(), choque or atorado or exito or tiempo, info

    def close(self):
        pass


def main():
    import entrenar
    import evaluar
    import graficar
    import resumen

    entrenar.CarlaEnv = MundoJuguete
    evaluar.CarlaEnv = MundoJuguete

    tmp = Path(tempfile.mkdtemp())
    try:
        ent = tmp / "entrenamiento"
        sys.argv = ["entrenar", "--generaciones", "4", "--poblacion", "8",
                    "--escenarios", "disperso", "--salida", str(ent), "--ruido"]
        entrenar.main()
        assert (ent / "mejor_genoma.npy").exists() and (ent / "progreso.csv").exists()

        # Continuar el entrenamiento hasta 6 generaciones
        import json
        cfg = json.loads((ent / "config.json").read_text())
        cfg["generaciones"] = 6
        (ent / "config.json").write_text(json.dumps(cfg))
        sys.argv = ["entrenar", "--continuar", str(ent)]
        entrenar.main()
        assert len((ent / "progreso.csv").read_text().strip().splitlines()) == 7   # cabecera + 6

        ev = tmp / "evaluacion"
        for metodo in ("cp", "red"):
            sys.argv = ["evaluar", "--metodo", metodo, "--entrenamiento", str(ent),
                        "--escenarios", "abierto", "disperso", "trampa_u", "--episodios", "3", "--salida", str(ev)]
            evaluar.main()
        sys.argv = ["resumen", *map(str, ev.glob("*.csv")), "--salida", str(tmp / "tabla.md")]
        resumen.main()
        assert "trampa_u" in (tmp / "tabla.md").read_text()

        graficar.SALIDA = tmp / "figuras"
        graficar.curva([ent / "progreso.csv"])
        graficar.exito(list(ev.glob("*.csv")))
        assert (tmp / "figuras" / "curva_aprendizaje.png").exists()
        print("\nFLUJO COMPLETO OK")
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
