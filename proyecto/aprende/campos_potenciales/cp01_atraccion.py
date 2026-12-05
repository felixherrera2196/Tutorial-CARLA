"""Ejercicio CP1 · La fuerza de atracción hacia la meta.

Dibuja el campo de atracción con dos formas comunes:
  - cuadrático: U = ½·k·d²   ->  F = -k·(q - meta)       (más fuerte lejos de la meta)
  - cónico:     U = k·d      ->  F = -k·(q - meta)/d     (magnitud constante; la del proyecto)

    python proyecto/aprende/campos_potenciales/cp01_atraccion.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import AZUL, VERDE, guardar, mostrar, plt  # noqa: E402

import numpy as np  # noqa: E402

K_ATT = 1.0
META = np.array([8.0, 8.0])


def fuerza_cuadratica(q):
    return -K_ATT * (q - META)


def fuerza_conica(q):
    d = np.linalg.norm(q - META)
    return -K_ATT * (q - META) / max(d, 1e-6)


# --- 1) Un solo punto: calcula a mano y compara ---
q = np.array([2.0, 3.0])
print("Robot en", q, " meta en", META)
print("  Fuerza cuadrática:", fuerza_cuadratica(q), " magnitud", np.linalg.norm(fuerza_cuadratica(q)).round(2))
print("  Fuerza cónica:    ", fuerza_conica(q).round(3), " magnitud", np.linalg.norm(fuerza_conica(q)).round(2))

# --- 2) El campo completo ---
xs = np.linspace(0, 10, 15)
X, Y = np.meshgrid(xs, xs)
fig, axes = plt.subplots(1, 2, figsize=(10, 4.6))
for ax, (nombre, f, U) in zip(axes, [
    ("Cuadrático:  U = ½·k·d²", fuerza_cuadratica, lambda d: 0.5 * K_ATT * d ** 2),
    ("Cónico:  U = k·d  (magnitud constante)", fuerza_conica, lambda d: K_ATT * d),
]):
    F = np.array([[f(np.array([x, y])) for x, y in zip(fila_x, fila_y)] for fila_x, fila_y in zip(X, Y)])
    malla = np.linspace(0, 10, 100)
    MX, MY = np.meshgrid(malla, malla)
    ax.contourf(MX, MY, U(np.hypot(MX - META[0], MY - META[1])), levels=20, cmap="Blues_r", alpha=0.6)
    ax.quiver(X, Y, F[..., 0], F[..., 1], color=AZUL)
    ax.plot(*META, "*", color=VERDE, ms=18, label="meta")
    ax.plot(*q, "o", color="k", ms=7, label="robot")
    ax.set_title(nombre)
    ax.set_aspect("equal")
    ax.legend(loc="lower right")
fig.suptitle("CP1 · Atracción: el potencial (color) baja hacia la meta y la fuerza (flechas) apunta hacia ella")
guardar(fig, "cp01_atraccion")
mostrar()
