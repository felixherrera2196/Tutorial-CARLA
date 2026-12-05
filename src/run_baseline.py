"""Corre el controlador de campos potenciales en un escenario y guarda resultados.

Ejemplos:
    python src/run_baseline.py --scenario disperso --episodes 5
    python src/run_baseline.py --scenario trampa_u --no-render --spawn 12
"""

import argparse
import csv
from pathlib import Path

from carla_env import CarlaEnv, EnvConfig
from potential_fields import PotentialFieldController
from scenarios import SCENARIOS


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--scenario", choices=SCENARIOS.keys(), default="disperso")
    p.add_argument("--episodes", type=int, default=3)
    p.add_argument("--spawn", type=int, default=0)
    p.add_argument("--map", default=None)
    p.add_argument("--no-render", action="store_true")
    args = p.parse_args()

    cfg = EnvConfig(spawn_index=args.spawn, map_name=args.map, no_rendering=args.no_render)
    env = CarlaEnv(cfg)
    ctrl = PotentialFieldController(cfg.n_sectors, cfg.sector_fov)

    out = Path("results")
    out.mkdir(exist_ok=True)
    csv_path = out / f"campos_potenciales_{args.scenario}.csv"
    rows = []

    try:
        for ep in range(args.episodes):
            obs = env.reset(args.scenario)
            done = False
            while not done:
                obs, done, info = env.step(ctrl.act(obs))

            status = ("exito" if info["success"] else "choque" if info["collision"]
                      else "atorado" if info["stuck"] else "tiempo")
            print(f"Episodio {ep + 1}: {status:8s} | avance {info['progress']:6.1f} m | "
                  f"recorrido {info['path_length']:6.1f} m | tiempo {info['time']:5.1f} s")
            rows.append({"episodio": ep + 1, "resultado": status, **info})
    finally:
        env.close()

    with open(csv_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    print(f"Resultados guardados en {csv_path}")


if __name__ == "__main__":
    main()
