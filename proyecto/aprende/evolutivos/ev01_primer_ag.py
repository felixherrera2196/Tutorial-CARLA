"""Ejercicio EV1 · Tu primer algoritmo genético, escrito desde cero.

Problema: encontrar la x en [-1, 2] que maximiza
    f(x) = x · sen(10·π·x) + 1
Tiene muchos picos (máximos locales); el máximo global está cerca de x = 1.85.

Todo el algoritmo está aquí, en ~30 líneas, sin librerías especiales:
    población aleatoria -> evaluar -> seleccionar -> cruzar -> mutar -> repetir

    python proyecto/aprende/evolutivos/ev01_primer_ag.py
    python proyecto/aprende/evolutivos/ev01_primer_ag.py --poblacion 6 --generaciones 40
"""

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import AZUL, NARANJA, ROJO, guardar, mostrar, plt  # noqa: E402

import numpy as np  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--poblacion", type=int, default=20)
p.add_argument("--generaciones", type=int, default=30)
p.add_argument("--sigma", type=float, default=0.1, help="tamaño de la mutación")
p.add_argument("--semilla", type=int, default=0)
p.add_argument("--sin-ventana", action="store_true")
args = p.parse_args()

rng = np.random.default_rng(args.semilla)
LIM = (-1.0, 2.0)


def f(x):
    return x * np.sin(10 * np.pi * x) + 1.0


# 1) Población inicial: números al azar en el intervalo
pob = rng.uniform(*LIM, args.poblacion)
historia, mejores = {0: pob.copy()}, []

for g in range(1, args.generaciones + 1):
    apt = f(pob)                                   # 2) Evaluar: la aptitud de cada individuo
    mejores.append(apt.max())
    elite = pob[np.argmax(apt)]                    # 3) Elitismo: el mejor pasa tal cual

    nueva = [elite]
    while len(nueva) < args.poblacion:
        # 4) Selección por torneo: de 3 al azar, gana el de mayor aptitud
        a = pob[max(rng.choice(args.poblacion, 3, replace=False), key=lambda i: apt[i])]
        b = pob[max(rng.choice(args.poblacion, 3, replace=False), key=lambda i: apt[i])]
        # 5) Cruce aritmético: el hijo queda en algún punto entre los padres
        w = rng.random()
        hijo = w * a + (1 - w) * b
        # 6) Mutación gaussiana: un empujoncito al azar
        hijo += rng.normal(0, args.sigma)
        nueva.append(np.clip(hijo, *LIM))
    pob = np.array(nueva)
    historia[g] = pob.copy()

mejor = pob[np.argmax(f(pob))]
print(f"Mejor x = {mejor:.4f}   f(x) = {f(mejor):.4f}   (máximo global ≈ f(1.8505) = 2.8503)")

# --- Figura: la población sobre la función en varias generaciones ---
xs = np.linspace(*LIM, 1000)
gens = [0, 2, 5, args.generaciones]
fig, axes = plt.subplots(1, len(gens) + 1, figsize=(17, 3.6))
for ax, g in zip(axes, gens):
    ax.plot(xs, f(xs), color=AZUL, lw=1)
    ax.plot(historia[g], f(historia[g]), "o", color=NARANJA, ms=6, alpha=0.8)
    ax.set_title(f"Generación {g}")
    ax.set_xlabel("x")
axes[0].set_ylabel("f(x)")
axes[-1].plot(range(1, args.generaciones + 1), mejores, color=ROJO)
axes[-1].axhline(2.8503, ls="--", color="k", lw=0.8)
axes[-1].set_title("Mejor aptitud por generación")
axes[-1].set_xlabel("generación")
fig.suptitle("EV1 · La población (puntos naranjas) se concentra en el pico más alto")
fig.tight_layout()
guardar(fig, "ev01_primer_ag")
mostrar()
