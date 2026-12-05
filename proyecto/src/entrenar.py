"""Entrena la red neuronal con el algoritmo genético en CARLA.

Ejemplos:
    # Prueba rápida (para ver que todo funciona)
    python proyecto/src/entrenar.py --generaciones 3 --poblacion 6 --escenarios disperso --spawn 12

    # Entrenamiento del artículo
    python proyecto/src/entrenar.py --generaciones 60 --poblacion 30 \
        --escenarios abierto disperso pasillo --spawn 12 --ruido --sin-render --semilla 1

    # Continuar uno interrumpido
    python proyecto/src/entrenar.py --continuar resultados/entrenamiento_s1

Genera en la carpeta de salida:
    config.json          parámetros usados (para el artículo)
    progreso.csv         mejor / media / desviación de la aptitud por generación
    mejor_genoma.npy     el mejor individuo encontrado hasta ahora
    estado.npz           población completa para continuar
"""

import argparse
import csv
import json
import time
from dataclasses import asdict
from pathlib import Path

import numpy as np

from carla_env import CarlaEnv, EnvConfig
from experimento import correr_episodio, resultado
from neuroevolucion import AlgoritmoGenetico, ConfigAG, ConfigAptitud, RedNeuronal, aptitud_episodio
from scenarios import SCENARIOS


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--generaciones", type=int, default=50)
    p.add_argument("--poblacion", type=int, default=30)
    p.add_argument("--ocultas", type=int, nargs="*", default=[8], help="neuronas por capa oculta")
    p.add_argument("--sin-meta", action="store_true", help="la red solo ve los sectores (como en la tesis)")
    p.add_argument("--sectores", type=int, default=5, help="número de sectores del LiDAR (entradas de la red)")
    p.add_argument("--escenarios", nargs="+", default=["abierto", "disperso", "pasillo"], choices=SCENARIOS.keys())
    p.add_argument("--spawn", type=int, default=0)
    p.add_argument("--ruido", action="store_true",
                   help="mover un poco los obstáculos en cada generación (mejor generalización)")
    p.add_argument("--semilla", type=int, default=0)
    p.add_argument("--sin-render", action="store_true")
    p.add_argument("--port", type=int, default=2000)
    p.add_argument("--salida", default=None)
    p.add_argument("--continuar", default=None, help="carpeta de un entrenamiento anterior")
    args = p.parse_args()

    # --- Configuración (nueva o la del entrenamiento a continuar) ---
    if args.continuar:
        salida = Path(args.continuar)
        cfg = json.loads((salida / "config.json").read_text())
    else:
        salida = Path(args.salida or f"resultados/entrenamiento_s{args.semilla}")
        salida.mkdir(parents=True, exist_ok=True)
        n_in = args.sectores + (0 if args.sin_meta else 1)
        cfg = {
            "capas": [n_in, *args.ocultas, 2],
            "usar_meta": not args.sin_meta,
            "escenarios": args.escenarios,
            "spawn": args.spawn,
            "ruido": args.ruido,
            "generaciones": args.generaciones,
            "ag": asdict(ConfigAG(poblacion=args.poblacion, semilla=args.semilla)),
            "aptitud": asdict(ConfigAptitud()),
            "entorno": asdict(EnvConfig(spawn_index=args.spawn, no_rendering=args.sin_render, port=args.port,
                                        n_sectors=args.sectores)),
        }
        (salida / "config.json").write_text(json.dumps(cfg, indent=2))

    red = RedNeuronal(cfg["capas"], cfg["usar_meta"])
    ag = AlgoritmoGenetico(red.n_genes, ConfigAG(**cfg["ag"]))
    cfg_apt = ConfigAptitud(**cfg["aptitud"])
    env_cfg = EnvConfig(**{**cfg["entorno"], "vehicle_filters": tuple(cfg["entorno"]["vehicle_filters"])})

    mejor_global = -np.inf
    progreso = salida / "progreso.csv"
    if args.continuar and (salida / "estado.npz").exists():
        est = np.load(salida / "estado.npz", allow_pickle=True)
        ag.cargar_estado({k: est[k].item() if est[k].shape == () else est[k] for k in est.files})
        mejor_global = float(est["mejor_global"])
        print(f"Continuando desde la generación {ag.generacion}")
    elif not progreso.exists():
        with open(progreso, "w", newline="") as f:
            csv.writer(f).writerow(["generacion", "mejor", "media", "desv", "sigma", "exitos_mejor", "segundos"])

    print(f"Red {cfg['capas']} -> {red.n_genes} genes | población {ag.cfg.poblacion} | "
          f"escenarios {cfg['escenarios']}")
    env = CarlaEnv(env_cfg)
    try:
        while ag.generacion < cfg["generaciones"]:
            t0 = time.time()
            g = ag.generacion
            semilla_gen = (cfg["ag"]["semilla"] * 10_000 + g) if cfg["ruido"] else None
            aptitudes, exitos = [], []
            for i, genoma in enumerate(ag.poblacion):
                red.set_genoma(genoma)
                total, ok = 0.0, 0
                for esc in cfg["escenarios"]:
                    info = correr_episodio(env, red, esc, semilla=semilla_gen)
                    total += aptitud_episodio(info, env_cfg.max_seconds, cfg_apt)
                    ok += resultado(info) == "exito"
                aptitudes.append(total / len(cfg["escenarios"]))
                exitos.append(ok)
                print(f"\r  gen {g:3d}  individuo {i + 1:3d}/{len(ag.poblacion)}  aptitud {aptitudes[-1]:8.1f}",
                      end="", flush=True)

            aptitudes = np.array(aptitudes)
            ib = int(np.argmax(aptitudes))
            if aptitudes[ib] > mejor_global:
                mejor_global = float(aptitudes[ib])
                np.save(salida / "mejor_genoma.npy", ag.poblacion[ib])
            seg = time.time() - t0
            print(f"\rgen {g:3d}  mejor {aptitudes[ib]:8.1f}  media {aptitudes.mean():8.1f}  "
                  f"sigma {ag.sigma:.3f}  éxitos del mejor {exitos[ib]}/{len(cfg['escenarios'])}  ({seg:.0f} s)")
            with open(progreso, "a", newline="") as f:
                csv.writer(f).writerow([g, f"{aptitudes[ib]:.3f}", f"{aptitudes.mean():.3f}",
                                        f"{aptitudes.std():.3f}", f"{ag.sigma:.4f}", exitos[ib], f"{seg:.1f}"])

            ag.siguiente_generacion(aptitudes)
            np.savez(salida / "estado.npz", mejor_global=mejor_global, **ag.estado())
    except KeyboardInterrupt:
        print("\nInterrumpido. Continúa con:  --continuar", salida)
    finally:
        env.close()
    print("Mejor aptitud:", mejor_global, "| genoma en", salida / "mejor_genoma.npy")


if __name__ == "__main__":
    main()
