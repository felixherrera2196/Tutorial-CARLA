"""Ejercicio CP3 · Atracción + repulsión: un robot punto llega a la meta esquivando obstáculos.

El robot da pasos pequeños en la dirección de la fuerza total:
    q ← q + paso · F_total / |F_total|

    python proyecto/aprende/campos_potenciales/cp03_robot_punto.py
    python proyecto/aprende/campos_potenciales/cp03_robot_punto.py --eta 5 --rho0 1.5
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import AZUL, GRIS, VERDE, guardar, mostrar, plt  # noqa: E402

import numpy as np  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--k", type=float, default=1.0, help="ganancia de atracción")
p.add_argument("--eta", type=float, default=2.0, help="ganancia de repulsión")
p.add_argument("--rho0", type=float, default=2.5, help="radio de influencia (m)")
p.add_argument("--sin-ventana", action="store_true")
args = p.parse_args()

INICIO = np.array([1.0, 1.0])
META = np.array([9.0, 9.0])
OBSTACULOS = np.array([[3.0, 3.5], [5.5, 5.0], [7.5, 6.5], [4.0, 7.5]])
RADIO = 0.4


def fuerza_total(q):
    d = np.linalg.norm(META - q)
    f = args.k * (META - q) / max(d, 1e-6)                        # atracción cónica
    for o in OBSTACULOS:
        v = q - o
        rho = max(np.linalg.norm(v) - RADIO, 1e-3)                 # distancia al borde
        if rho < args.rho0:
            f += args.eta * (1 / rho - 1 / args.rho0) / rho ** 2 * v / np.linalg.norm(v)
    return f


def potencial(q):
    u = args.k * np.linalg.norm(META - q)
    for o in OBSTACULOS:
        rho = max(np.linalg.norm(q - o) - RADIO, 1e-2)
        if rho < args.rho0:
            u += 0.5 * args.eta * (1 / rho - 1 / args.rho0) ** 2
    return min(u, 25.0)                                            # recortar para que se vea el color


q, camino = INICIO.copy(), [INICIO.copy()]
for paso in range(2000):
    f = fuerza_total(q)
    q = q + 0.05 * f / np.linalg.norm(f)
    camino.append(q.copy())
    if np.linalg.norm(q - META) < 0.1:
        print(f"¡Llegó a la meta en {paso + 1} pasos!")
        break
else:
    print("No llegó a la meta (revisa el ejercicio CP4: mínimos locales)")
camino = np.array(camino)

malla = np.linspace(0, 10, 160)
MX, MY = np.meshgrid(malla, malla)
U = np.vectorize(lambda x, y: potencial(np.array([x, y])))(MX, MY)

fig, ax = plt.subplots(figsize=(6, 6))
cs = ax.contourf(MX, MY, U, levels=30, cmap="viridis")
fig.colorbar(cs, ax=ax, label="potencial U")
for o in OBSTACULOS:
    ax.add_patch(plt.Circle(o, RADIO, color=GRIS))
ax.plot(camino[:, 0], camino[:, 1], color="w", lw=2.5)
ax.plot(camino[:, 0], camino[:, 1], color=AZUL, lw=1.2, label="camino del robot")
ax.plot(*INICIO, "o", color="k", ms=8, label="inicio")
ax.plot(*META, "*", color=VERDE, ms=18, label="meta")
ax.set_aspect("equal")
ax.legend(loc="lower right")
ax.set_title(f"CP3 · Campo total (k={args.k}, η={args.eta}, ρ0={args.rho0})\n"
             "el robot 'rueda cuesta abajo' hacia la meta")
guardar(fig, "cp03_robot_punto")
mostrar()
