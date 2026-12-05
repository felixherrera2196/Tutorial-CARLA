"""Ejercicio EV4 · La red neuronal del proyecto: del genoma a la decisión de manejo.

  1. Una pasada hacia adelante calculada a mano, paso a paso.
  2. Cómo un vector de números (genoma) se convierte en pesos.
  3. Qué "comportamiento" tienen redes con genomas al azar vs. una red diseñada a mano
     (vehículo de Braitenberg: si hay algo a la derecha, gira a la izquierda).

    python proyecto/aprende/evolutivos/ev04_red_neuronal.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import guardar, mostrar, plt  # noqa: E402

import numpy as np  # noqa: E402

from neuroevolucion import RedNeuronal  # noqa: E402

np.set_printoptions(precision=2, suppress=True)

# ---------- 1) Una red mini: 2 entradas -> 2 ocultas -> 1 salida ----------
print("1) Red mini (2 -> 2 -> 1), a mano:")
x = np.array([0.8, 0.2])                        # izquierda libre (0.8), derecha cerca (0.2)
W1 = np.array([[1.0, -1.0], [-1.0, 1.0]]); b1 = np.zeros(2)
W2 = np.array([[-1.0], [1.0]]); b2 = np.zeros(1)
z1 = x @ W1 + b1; h = np.tanh(z1)
z2 = h @ W2 + b2; y = np.tanh(z2)
print(f"   entrada x = {x}")
print(f"   capa oculta: z = x·W1 + b1 = {z1}  ->  tanh(z) = {h}")
print(f"   salida:      z = h·W2 + b2 = {z2}  ->  tanh(z) = {y}   (volante < 0 = izquierda ✔)")

# ---------- 2) Genoma -> pesos ----------
red = RedNeuronal((6, 8, 2))
print(f"\n2) La red del proyecto {red.capas} tiene {red.n_genes} genes:")
for i, (a, b) in enumerate(red.formas):
    print(f"   capa {i + 1}: W de {a}x{b} = {a * b} pesos + {b} sesgos")
genoma = np.random.default_rng(0).normal(0, 1, red.n_genes)
red.set_genoma(genoma)
print("   primeros 10 genes:", genoma[:10])
print("   -> son la primera fila de W1:", red.params[0][0][0], "y 2 de la segunda")

# ---------- 3) Comportamiento: volante según distancias izquierda/derecha ----------
def mapa_volante(red):
    """Volante de la red cuando varían el sector izq-frente (s1) y der-frente (s3)."""
    vals = np.linspace(0, 1, 41)
    V = np.zeros((41, 41))
    for i, s3 in enumerate(vals):
        for j, s1 in enumerate(vals):
            obs = {"sectors": np.array([1, s1, 1, s3, 1], np.float32), "goal_angle": 0.0}
            V[i, j] = red.act(obs)[1]
    return V


braitenberg = np.zeros(red.n_genes)              # todo en cero...
red_b = RedNeuronal((6, 8, 2))
W1 = np.zeros((6, 8)); W1[1, 0], W1[3, 0] = 2.0, -2.0   # neurona 0 = (izq libre) - (der libre)
W2 = np.zeros((8, 2)); W2[0, 1] = -2.0                  # volante = -neurona 0
braitenberg[:48] = W1.ravel(); braitenberg[56:72] = W2.ravel()
red_b.set_genoma(braitenberg)

fig, axes = plt.subplots(1, 4, figsize=(16, 4))
redes = [RedNeuronal((6, 8, 2), genoma=np.random.default_rng(s).normal(0, 1, 74)) for s in (1, 2, 3)]
titulos = ["Genoma al azar #1", "Genoma al azar #2", "Genoma al azar #3", "Diseñada a mano (Braitenberg)"]
for ax, r, t in zip(axes, redes + [red_b], titulos):
    im = ax.imshow(mapa_volante(r), origin="lower", extent=(0, 1, 0, 1), cmap="coolwarm", vmin=-1, vmax=1)
    ax.set_xlabel("sector izq-frente s1 (0 = muy cerca)")
    ax.set_title(t)
axes[0].set_ylabel("sector der-frente s3 (0 = muy cerca)")
fig.colorbar(im, ax=axes, label="volante (− izquierda, + derecha)", shrink=0.8)
fig.suptitle("EV4 · Cada genoma es un 'comportamiento' distinto. El AG busca el bueno entre millones.")
guardar(fig, "ev04_red_neuronal")
mostrar()
