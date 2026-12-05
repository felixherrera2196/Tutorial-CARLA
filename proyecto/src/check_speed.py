"""Mide cuántos pasos por segundo da la simulación en tu equipo.

Ese número decide cuántas evaluaciones (individuos x generaciones) puedes
correr en un tiempo razonable.

    python src/check_speed.py --steps 400
    python src/check_speed.py --steps 400 --no-render
"""

import argparse
import time

from carla_env import CarlaEnv, EnvConfig


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--steps", type=int, default=400)
    p.add_argument("--spawn", type=int, default=0)
    p.add_argument("--no-render", action="store_true")
    args = p.parse_args()

    cfg = EnvConfig(spawn_index=args.spawn, no_rendering=args.no_render, max_seconds=1e9)
    env = CarlaEnv(cfg)
    try:
        obs = env.reset("abierto")
        print("Sectores iniciales (izq -> der):", [round(float(s), 2) for s in obs["sectors"]])
        t0 = time.perf_counter()
        n = 0
        for _ in range(args.steps):
            obs, done, _ = env.step((0.3, 0.0))
            n += 1
            if done:
                obs = env.reset("abierto")
        wall = time.perf_counter() - t0
    finally:
        env.close()

    sim_time = n * cfg.fixed_delta
    print(f"{n} pasos en {wall:.1f} s -> {n / wall:.1f} pasos/s")
    print(f"Factor de tiempo real: {sim_time / wall:.2f}x "
          "(> 1 significa más rápido que el tiempo real)")


if __name__ == "__main__":
    main()
