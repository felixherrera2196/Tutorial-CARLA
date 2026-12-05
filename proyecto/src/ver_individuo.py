"""Mira manejar a un controlador en un escenario (con ventana y cámara siguiéndolo).

    python proyecto/src/ver_individuo.py --metodo cp --escenario trampa_u --spawn 12
    python proyecto/src/ver_individuo.py --metodo red --entrenamiento resultados/entrenamiento_s1 \
        --escenario trampa_u --spawn 12 --grabar

Con --grabar guarda el episodio con el recorder de CARLA (capítulo 9) para hacer videos.
"""

import argparse
import json
from pathlib import Path

import carla
import numpy as np

from carla_env import CarlaEnv, EnvConfig
from experimento import resultado
from neuroevolucion import RedNeuronal
from potential_fields import PotentialFieldController
from scenarios import SCENARIOS


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--metodo", choices=["cp", "red"], required=True)
    p.add_argument("--entrenamiento", default=None)
    p.add_argument("--escenario", choices=SCENARIOS.keys(), default="disperso")
    p.add_argument("--spawn", type=int, default=0)
    p.add_argument("--semilla", type=int, default=None)
    p.add_argument("--grabar", action="store_true")
    args = p.parse_args()

    cfg = EnvConfig(spawn_index=args.spawn)
    if args.metodo == "cp":
        ctrl = PotentialFieldController(cfg.n_sectors, cfg.sector_fov)
    else:
        carpeta = Path(args.entrenamiento)
        c = json.loads((carpeta / "config.json").read_text())
        cfg.n_sectors = c["entorno"]["n_sectors"]
        ctrl = RedNeuronal(c["capas"], c["usar_meta"], np.load(carpeta / "mejor_genoma.npy"))

    env = CarlaEnv(cfg)
    try:
        obs = env.reset(args.escenario, seed=args.semilla)
        if args.grabar:
            nombre = f"{args.metodo}_{args.escenario}_s{args.spawn}.log"
            env.client.start_recorder(nombre, True)
            print("Grabando:", nombre)
        espectador = env.world.get_spectator()
        done, info = False, {}
        while not done:
            accion = ctrl.act(obs)
            obs, done, info = env.step(accion)
            tf = env.vehicle.get_transform()
            pos = tf.location + tf.get_forward_vector() * -10.0 + carla.Location(z=8.0)
            espectador.set_transform(carla.Transform(pos, carla.Rotation(pitch=-35, yaw=tf.rotation.yaw)))
            s = " ".join(f"{v:.2f}" for v in obs["sectors"])
            print(f"\rsectores [{s}]  acel {accion[0]:+.2f}  volante {accion[1]:+.2f}  "
                  f"avance {info['progress']:5.1f} m", end="")
        print(f"\nResultado: {resultado(info)}  avance {info['progress']:.1f} m  tiempo {info['time']:.1f} s")
    finally:
        if args.grabar:
            env.client.stop_recorder()
        env.close()


if __name__ == "__main__":
    main()
