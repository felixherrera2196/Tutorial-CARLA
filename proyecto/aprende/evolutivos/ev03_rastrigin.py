"""Ejercicio EV3 · El AG del proyecto en un problema difícil de 2 dimensiones.

Función de Rastrigin (la buscamos MINIMIZAR, así que la aptitud es -f):
    f(x, y) = 20 + x² + y² - 10·(cos 2πx + cos 2πy)
Tiene un mínimo global en (0, 0) rodeado de cientos de mínimos locales: igual que
una función de aptitud real, llena de "trampas".

Parte A: mira cómo se mueve la población.
Parte B: compara parámetros (σ y tamaño de población) con 20 semillas cada uno.

    python proyecto/aprende/evolutivos/ev03_rastrigin.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import AZUL, NARANJA, ROJO, VERDE, guardar, mostrar, plt  # noqa: E402

import numpy as np  # noqa: E402

from neuroevolucion import AlgoritmoGenetico, ConfigAG  # noqa: E402


def rastrigin(p):
    p = np.atleast_2d(p)
    return 20 + (p ** 2).sum(axis=1) - 10 * np.cos(2 * np.pi * p).sum(axis=1)


def correr(cfg, generaciones=100, guardar_en=()):
    ag = AlgoritmoGenetico(2, cfg)
    ag.poblacion *= 5                     # empezar en [-5, 5]
    curva, fotos = [], {}
    for g in range(generaciones + 1):
        apt = -rastrigin(ag.poblacion)
        curva.append(-apt.max())          # mejor valor de f (más bajo = mejor)
        if g in guardar_en:
            fotos[g] = ag.poblacion.copy()
        if g < generaciones:
            ag.siguiente_generacion(apt)
    return np.array(curva), fotos


# ---------------- Parte A ----------------
curva, fotos = correr(ConfigAG(poblacion=40, sigma=0.5, semilla=0), guardar_en=(0, 10, 40, 100))
print(f"Parte A: mejor f = {curva[-1]:.4f} (óptimo = 0)")

malla = np.linspace(-5, 5, 300)
MX, MY = np.meshgrid(malla, malla)
F = rastrigin(np.c_[MX.ravel(), MY.ravel()]).reshape(MX.shape)
fig, axes = plt.subplots(1, 4, figsize=(16, 4.2))
for ax, (g, pob) in zip(axes, fotos.items()):
    ax.contourf(MX, MY, F, levels=30, cmap="Greys")
    ax.plot(pob[:, 0], pob[:, 1], "o", color=NARANJA, ms=4)
    ax.plot(0, 0, "*", color=VERDE, ms=14)
    ax.set_title(f"Generación {g}")
    ax.set_aspect("equal")
fig.suptitle("EV3-A · Rastrigin: la población baja de las 'colinas' al mínimo global (estrella)")
guardar(fig, "ev03a_rastrigin_poblacion")

# ---------------- Parte B ----------------
VARIANTES = {
    "base\n(pob 40, σ 0.5)": (dict(poblacion=40, sigma=0.5), AZUL),
    "σ muy chico\n(0.05)": (dict(poblacion=40, sigma=0.05), ROJO),
    "población chica\n(10)": (dict(poblacion=10, sigma=0.5), NARANJA),
}
SEMILLAS = 20
fig, (ax, ax2) = plt.subplots(1, 2, figsize=(13, 4.2))
print(f"\nParte B ({SEMILLAS} semillas por variante):")
for nombre, (params, color) in VARIANTES.items():
    curvas = np.array([correr(ConfigAG(semilla=s, **params))[0] for s in range(SEMILLAS)])
    exito = 100 * np.mean(curvas[:, -1] < 0.01)          # encontró el mínimo global
    ax.plot(curvas.mean(axis=0), color=color, lw=2, label=nombre.replace("\n", " "))
    ax2.bar(nombre, exito, color=color)
    print(f"   {nombre.replace(chr(10), ' '):28s} f final promedio {curvas[:, -1].mean():6.3f}   "
          f"encontró el óptimo global en {exito:3.0f} % de las semillas")
ax.set_yscale("symlog", linthresh=0.1)
ax.set_xlabel("generación")
ax.set_ylabel("mejor f promedio (más bajo = mejor)")
ax.grid(alpha=0.3)
ax.legend()
ax.set_title("Convergencia promedio")
ax2.set_ylabel("% de semillas que llegan al óptimo global")
ax2.set_ylim(0, 105)
ax2.set_title("Confiabilidad")
fig.suptitle("EV3-B · ¿Qué pasa si cambio los parámetros?")
fig.tight_layout()
guardar(fig, "ev03b_rastrigin_parametros")
mostrar()
