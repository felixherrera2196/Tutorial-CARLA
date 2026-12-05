"""Ejercicio CP2 · La fuerza de repulsión de un obstáculo.

    U_rep = ½·η·(1/ρ - 1/ρ0)²   si ρ < ρ0   (ρ = distancia al obstáculo, ρ0 = radio de influencia)
    F_rep = η·(1/ρ - 1/ρ0)·(1/ρ²)           apuntando lejos del obstáculo
    (más allá de ρ0 la repulsión es cero)

    python proyecto/aprende/campos_potenciales/cp02_repulsion.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import GRIS, NARANJA, ROJO, guardar, mostrar, plt  # noqa: E402

import numpy as np  # noqa: E402

ETA = 1.0
OBSTACULO = np.array([5.0, 5.0])


def magnitud(rho, rho0):
    rho = np.maximum(rho, 1e-3)
    return np.where(rho < rho0, ETA * (1 / rho - 1 / rho0) / rho ** 2, 0.0)


def fuerza(q, rho0):
    v = q - OBSTACULO
    rho = np.linalg.norm(v)
    return magnitud(rho, rho0) * v / max(rho, 1e-6)


print("Magnitud de la repulsión con ρ0 = 3 m:")
for rho in [0.5, 1.0, 2.0, 2.9, 3.5]:
    print(f"  a {rho:3.1f} m del obstáculo: {float(magnitud(rho, 3.0)):8.3f}")

fig, axes = plt.subplots(1, 2, figsize=(10, 4.4))

# --- 1) Magnitud contra distancia, para varios radios de influencia ---
rho = np.linspace(0.3, 6, 300)
for rho0, color in [(1.5, GRIS), (3.0, NARANJA), (5.0, ROJO)]:
    axes[0].plot(rho, magnitud(rho, rho0), color=color, label=f"ρ0 = {rho0} m")
axes[0].set_ylim(0, 6)
axes[0].set_xlabel("distancia al obstáculo ρ (m)")
axes[0].set_ylabel("|F_rep|")
axes[0].set_title("Crece muy rápido al acercarse; es cero después de ρ0")
axes[0].legend()
axes[0].grid(alpha=0.3)

# --- 2) El campo alrededor del obstáculo ---
xs = np.linspace(0, 10, 21)
X, Y = np.meshgrid(xs, xs)
F = np.array([[fuerza(np.array([x, y]), 3.0) for x, y in zip(fx, fy)] for fx, fy in zip(X, Y)])
mag = np.linalg.norm(F, axis=-1)
dentro = np.hypot(X - OBSTACULO[0], Y - OBSTACULO[1]) < 0.6            # puntos dentro del obstáculo
escala = np.where((mag > 0) & ~dentro, np.minimum(mag, 0.45) / np.maximum(mag, 1e-9), 0)  # recorta flechas enormes
axes[1].quiver(X, Y, F[..., 0] * escala, F[..., 1] * escala, color=NARANJA,
               angles="xy", scale_units="xy", scale=1, width=0.004)
axes[1].add_patch(plt.Circle(OBSTACULO, 0.5, color=GRIS))
axes[1].add_patch(plt.Circle(OBSTACULO, 3.0, fill=False, ls="--", color=ROJO))
axes[1].text(OBSTACULO[0], OBSTACULO[1] + 3.2, "ρ0 = 3 m", ha="center", color=ROJO)
axes[1].set_aspect("equal")
axes[1].set_title("Las flechas empujan lejos del obstáculo")

fig.suptitle("CP2 · Repulsión")
guardar(fig, "cp02_repulsion")
mostrar()
