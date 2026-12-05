"""Ejercicio CP4 · Los tres problemas clásicos de los campos potenciales.

  a) Mínimo local en una trampa en U: atracción y repulsión se cancelan.
  b) Pasillo estrecho: la repulsión de las dos paredes es mayor que la atracción -> no entra.
     (Con un auto real, si logra entrar, suele oscilar de pared a pared.)
  c) Obstáculo justo enfrente de la meta: la repulsión apunta exactamente hacia atrás.

Estos son los casos que el proyecto usa para comparar contra la red neuronal.

    python proyecto/aprende/campos_potenciales/cp04_problemas.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import AZUL, GRIS, ROJO, VERDE, guardar, mostrar, plt  # noqa: E402

import numpy as np  # noqa: E402

K, ETA, RHO0, RADIO = 1.0, 1.5, 2.0, 0.3


def pared(p0, p1, sep=0.5):
    n = max(int(np.linalg.norm(np.subtract(p1, p0)) / sep), 1)
    return [np.add(p0, t * np.subtract(p1, p0)) for t in np.linspace(0, 1, n + 1)]


def simular(inicio, meta, obstaculos, pasos=1500, paso=0.05):
    q, camino = np.array(inicio, float), [np.array(inicio, float)]
    for _ in range(pasos):
        f = K * (meta - q) / max(np.linalg.norm(meta - q), 1e-6)
        for o in obstaculos:
            v = q - o
            rho = max(np.linalg.norm(v) - RADIO, 1e-3)
            if rho < RHO0:
                f += ETA * (1 / rho - 1 / RHO0) / rho ** 2 * v / np.linalg.norm(v)
        if np.linalg.norm(f) < 1e-6:
            break
        q = q + paso * f / np.linalg.norm(f)
        camino.append(q.copy())
        if np.linalg.norm(q - meta) < 0.1:
            break
    return np.array(camino)


CASOS = [
    ("a) Trampa en U: mínimo local",
     [0, 5], [10, 5], pared([5, 2.5], [5, 7.5]) + pared([2.5, 2.5], [5, 2.5]) + pared([2.5, 7.5], [5, 7.5])),
    ("b) Pasillo estrecho: no puede entrar",
     [0, 5.3], [10, 5], pared([2, 4], [8, 4]) + pared([2, 6], [8, 6])),
    ("c) Obstáculo justo enfrente",
     [0, 5], [10, 5], [np.array([5.0, 5.0])]),
]

fig, axes = plt.subplots(1, 3, figsize=(14, 4.6))
for ax, (titulo, inicio, meta, obst) in zip(axes, CASOS):
    camino = simular(inicio, np.array(meta, float), obst)
    llego = np.linalg.norm(camino[-1] - meta) < 0.1
    for o in obst:
        ax.add_patch(plt.Circle(o, RADIO, color=GRIS))
    ax.plot(camino[:, 0], camino[:, 1], color=AZUL if llego else ROJO, lw=1.5)
    ax.plot(*inicio, "o", color="k", ms=7)
    ax.plot(*meta, "*", color=VERDE, ms=16)
    if not llego:
        ax.plot(*camino[-1], "x", color=ROJO, ms=14, mew=3)
    ax.set_xlim(-0.5, 10.5)
    ax.set_ylim(1, 9)
    ax.set_aspect("equal")
    ax.set_title(f"{titulo}\n{'llegó' if llego else 'NO llegó'} en {len(camino) - 1} pasos")
    print(f"{titulo:32s} -> {'llegó' if llego else 'se atoró'}  (final en {camino[-1].round(2)})")

fig.suptitle("CP4 · Las fallas típicas de los campos potenciales")
guardar(fig, "cp04_problemas")
mostrar()
