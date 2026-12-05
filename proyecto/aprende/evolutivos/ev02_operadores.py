"""Ejercicio EV2 · Los tres operadores, uno por uno: selección, cruce y mutación.

Usa la clase AlgoritmoGenetico del proyecto (neuroevolucion.py) para ver qué hace
cada operador con datos pequeños que puedes revisar a mano.

    python proyecto/aprende/evolutivos/ev02_operadores.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import AZUL, GRIS, NARANJA, ROJO, VERDE, guardar, mostrar, plt  # noqa: E402

import numpy as np  # noqa: E402

from neuroevolucion import AlgoritmoGenetico, ConfigAG  # noqa: E402

ag = AlgoritmoGenetico(n_genes=8, cfg=ConfigAG(poblacion=10, torneo=3, semilla=0))

# ---------- 1) Selección por torneo ----------
aptitudes = np.arange(10.0)               # individuo i tiene aptitud i (el 9 es el mejor)
conteo = np.zeros(10)
for _ in range(20000):
    elegido = ag._torneo(aptitudes)
    conteo[np.where((ag.poblacion == elegido).all(axis=1))[0][0]] += 1
prob = conteo / conteo.sum()
print("1) Probabilidad de ser elegido por torneo (aptitud 0 a 9):")
print("   ", " ".join(f"{p:.2f}" for p in prob))
print("   -> los mejores se eligen más, pero individuos medianos también tienen oportunidad (diversidad).")
print("      Los 2 peores nunca ganan: en un torneo de 3 siempre hay alguien mejor que ellos.")

# ---------- 2) Cruce uniforme ----------
p1, p2 = np.zeros(8, np.float32), np.ones(8, np.float32)
hijo = ag._cruce(p1, p2)
print("\n2) Cruce uniforme: cada gen se copia de uno de los dos padres al azar")
print("    padre 1:", p1, "\n    padre 2:", p2, "\n    hijo:   ", hijo)

# ---------- 3) Mutación gaussiana ----------
print("\n3) Mutación: cada gen cambia con probabilidad", ag.cfg.prob_mutacion, "sumándole N(0, σ)")
base = np.zeros(8, np.float32)
for sigma in (0.05, 0.3, 1.0):
    ag.sigma = sigma
    print(f"    σ={sigma:<4}:", np.round(ag._mutar(base), 2))

# ---------- Figura ----------
fig, axes = plt.subplots(1, 3, figsize=(15, 3.8))
axes[0].bar(range(10), prob, color=AZUL)
axes[0].set_xlabel("aptitud del individuo")
axes[0].set_ylabel("probabilidad de ser padre")
axes[0].set_title("Selección por torneo (k = 3)")

filas = np.vstack([p1, p2, hijo])
axes[1].imshow(filas, cmap="coolwarm", vmin=0, vmax=1)
axes[1].set_yticks([0, 1, 2], ["padre 1", "padre 2", "hijo"])
axes[1].set_xticks(range(8), [f"g{i}" for i in range(8)])
axes[1].set_title("Cruce uniforme: genes de uno u otro padre")

rng = np.random.default_rng(1)
for sigma, color in ((0.05, VERDE), (0.3, NARANJA), (1.0, ROJO)):
    axes[2].hist(rng.normal(0, sigma, 5000), bins=80, range=(-3, 3), histtype="step", lw=2,
                 color=color, density=True, label=f"σ = {sigma}")
axes[2].axvline(0, color=GRIS, lw=0.8)
axes[2].set_xlabel("cambio que se suma a un gen")
axes[2].set_title("Mutación gaussiana: σ chico = ajuste fino")
axes[2].legend()
fig.suptitle("EV2 · Operadores del algoritmo genético")
fig.tight_layout()
guardar(fig, "ev02_operadores")
mostrar()
