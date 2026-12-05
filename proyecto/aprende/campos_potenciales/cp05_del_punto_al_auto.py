"""Ejercicio CP5 · Del robot punto al auto: el controlador del proyecto en el mundo 2D.

Dos cambios respecto a CP3:
  1. El robot es un AUTO (modelo de bicicleta): no puede moverse de lado, solo acelerar,
     frenar y girar el volante. La fuerza total se convierte en un ángulo de volante.
  2. No conoce la posición de los obstáculos: solo ve 5 SECTORES de LiDAR, como en CARLA.

Usa exactamente potential_fields.py y los escenarios del proyecto.

    python proyecto/aprende/campos_potenciales/cp05_del_punto_al_auto.py
    python proyecto/aprende/campos_potenciales/cp05_del_punto_al_auto.py --k-rep 0.2 --influencia 0.5
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import AZUL, ROJO, guardar, mostrar, plt  # noqa: E402

from mundo_juguete import MundoJuguete, correr, dibujar_escenario  # noqa: E402
from potential_fields import PFConfig, PotentialFieldController  # noqa: E402
from scenarios import SCENARIOS  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--k-rep", type=float, default=PFConfig.k_rep)
p.add_argument("--influencia", type=float, default=PFConfig.influence)
p.add_argument("--sin-ventana", action="store_true")
args = p.parse_args()

ctrl = PotentialFieldController(cfg=PFConfig(k_rep=args.k_rep, influence=args.influencia))
mundo = MundoJuguete()

# --- Un vistazo a lo que "ve" y decide el controlador en el primer instante ---
obs = mundo.reset("disperso")
print("Sectores (izq -> der):", [round(float(s), 2) for s in obs["sectors"]],
      "| ángulo a la meta:", obs["goal_angle"])
print("Acción (acel, volante):", tuple(round(a, 2) for a in ctrl.act(obs)))

fig, axes = plt.subplots(1, 4, figsize=(15, 6), sharey=True)
for ax, esc in zip(axes, SCENARIOS):
    info, tray = correr(mundo, ctrl, esc)
    res = "éxito" if info["success"] else "CHOQUE" if info["collision"] else "ATORADO" if info["stuck"] else "tiempo"
    dibujar_escenario(ax, mundo)
    ax.plot(tray[:, 1], tray[:, 0], color=AZUL if info["success"] else ROJO, lw=2)
    ax.set_xlim(-12, 12)
    ax.set_ylim(-3, 85)
    ax.set_title(f"{esc}\n{res} · avance {info['progress']:.0f} m")
    print(f"{esc:9s}: {res:8s} avance {info['progress']:5.1f} m  tiempo {info['time']:4.1f} s")
    if ax is not axes[0]:
        ax.set_ylabel("")

fig.suptitle(f"CP5 · Campos potenciales con 5 sectores de LiDAR y un auto "
             f"(k_rep={args.k_rep}, influence={args.influencia})")
guardar(fig, "cp05_del_punto_al_auto")
mostrar()
