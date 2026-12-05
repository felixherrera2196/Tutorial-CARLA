"""Evalúa un método en varios escenarios, puntos de salida y semillas, y guarda un CSV.

Ejemplos:
    # Campos potenciales
    python proyecto/src/evaluar.py --metodo cp --escenarios abierto disperso pasillo trampa_u \
        --spawns 12 40 --episodios 10

    # Red neuronal entrenada
    python proyecto/src/evaluar.py --metodo red --entrenamiento resultados/entrenamiento_s1 \
        --escenarios abierto disperso pasillo trampa_u --spawns 12 40 --episodios 10

El episodio 0 usa el escenario exacto; los demás mueven un poco los obstáculos
(semilla = número de episodio), así los dos métodos ven exactamente los mismos casos.
"""

import argparse
import csv
import json
from pathlib import Path

import numpy as np

from carla_env import CarlaEnv, EnvConfig
from experimento import correr_episodio, resultado
from neuroevolucion import RedNeuronal
from potential_fields import PotentialFieldController
from scenarios import SCENARIOS


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--metodo", choices=["cp", "red"], required=True)
    p.add_argument("--entrenamiento", default=None, help="carpeta con config.json y mejor_genoma.npy")
    p.add_argument("--escenarios", nargs="+", default=list(SCENARIOS), choices=SCENARIOS.keys())
    p.add_argument("--spawns", type=int, nargs="+", default=[0])
    p.add_argument("--episodios", type=int, default=10)
    p.add_argument("--sin-render", action="store_true")
    p.add_argument("--port", type=int, default=2000)
    p.add_argument("--sectores", type=int, default=5, help="solo para cp; la red usa los de su entrenamiento")
    p.add_argument("--salida", default="resultados/evaluacion")
    args = p.parse_args()

    if args.metodo == "cp":
        env_cfg = EnvConfig(no_rendering=args.sin_render, port=args.port, n_sectors=args.sectores)
        ctrl = PotentialFieldController(env_cfg.n_sectors, env_cfg.sector_fov)
        nombre = "campos_potenciales"
    else:
        if not args.entrenamiento:
            p.error("--metodo red necesita --entrenamiento")
        carpeta = Path(args.entrenamiento)
        cfg = json.loads((carpeta / "config.json").read_text())
        env_cfg = EnvConfig(no_rendering=args.sin_render, port=args.port,
                            n_sectors=cfg["entorno"]["n_sectors"])
        ctrl = RedNeuronal(cfg["capas"], cfg["usar_meta"], np.load(carpeta / "mejor_genoma.npy"))
        nombre = "neuroevolucion"

    salida = Path(args.salida)
    salida.mkdir(parents=True, exist_ok=True)
    archivo = salida / f"{nombre}.csv"
    columnas = ["metodo", "escenario", "spawn", "episodio", "resultado", "progress", "path_length",
                "time", "lateral_offset", "collision", "stuck", "success", "collision_with"]

    env = CarlaEnv(env_cfg)
    filas = []
    try:
        for spawn in args.spawns:
            for esc in args.escenarios:
                for ep in range(args.episodios):
                    semilla = None if ep == 0 else ep
                    info = correr_episodio(env, ctrl, esc, semilla=semilla, spawn=spawn)
                    fila = {"metodo": nombre, "escenario": esc, "spawn": spawn, "episodio": ep,
                            "resultado": resultado(info), **{k: info[k] for k in columnas if k in info}}
                    filas.append(fila)
                    print(f"{nombre:18s} spawn {spawn:3d} {esc:9s} ep {ep:2d}: {fila['resultado']:8s} "
                          f"avance {info['progress']:6.1f} m  tiempo {info['time']:5.1f} s")
    finally:
        env.close()
        if filas:
            with open(archivo, "w", newline="") as f:
                w = csv.DictWriter(f, fieldnames=columnas)
                w.writeheader()
                w.writerows(filas)
            print("Guardado en", archivo)


if __name__ == "__main__":
    main()
