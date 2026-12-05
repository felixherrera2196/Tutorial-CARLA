"""Figuras para el artículo.

    # Curva de aprendizaje (una o varias semillas)
    python proyecto/src/graficar.py curva resultados/entrenamiento_s*/progreso.csv

    # Tasa de éxito por escenario y método
    python proyecto/src/graficar.py exito resultados/evaluacion/*.csv

Las figuras se guardan en resultados/figuras/ en PNG (300 dpi) y PDF.
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np

SALIDA = Path("resultados/figuras")


def guardar(fig, nombre):
    SALIDA.mkdir(parents=True, exist_ok=True)
    for ext in ("png", "pdf"):
        fig.savefig(SALIDA / f"{nombre}.{ext}", dpi=300, bbox_inches="tight")
    print("Guardada:", SALIDA / f"{nombre}.png")


def curva(archivos):
    mejores, medias = [], []
    for a in archivos:
        with open(a, newline="") as f:
            filas = list(csv.DictReader(f))
        mejores.append([float(r["mejor"]) for r in filas])
        medias.append([float(r["media"]) for r in filas])
    n = min(len(m) for m in mejores)
    mejores = np.array([m[:n] for m in mejores])
    medias = np.array([m[:n] for m in medias])
    gen = np.arange(n)

    fig, ax = plt.subplots(figsize=(6, 3.5))
    for datos, etiqueta in ((mejores, "Mejor individuo"), (medias, "Media de la población")):
        m, s = datos.mean(axis=0), datos.std(axis=0)
        ax.plot(gen, m, label=etiqueta)
        if len(datos) > 1:
            ax.fill_between(gen, m - s, m + s, alpha=0.2)
    ax.set_xlabel("Generación")
    ax.set_ylabel("Aptitud")
    ax.grid(alpha=0.3)
    ax.legend()
    titulo = f"{len(archivos)} semilla(s)" if len(archivos) > 1 else ""
    ax.set_title(titulo)
    guardar(fig, "curva_aprendizaje")


def exito(archivos):
    tasa = defaultdict(dict)
    for a in archivos:
        with open(a, newline="") as f:
            filas = list(csv.DictReader(f))
        grupos = defaultdict(list)
        for r in filas:
            grupos[(r["escenario"], r["metodo"])].append(r["resultado"] == "exito")
        for (esc, met), v in grupos.items():
            tasa[esc][met] = 100.0 * np.mean(v)

    escenarios = sorted(tasa)
    metodos = sorted({m for d in tasa.values() for m in d})
    x = np.arange(len(escenarios))
    ancho = 0.8 / len(metodos)
    fig, ax = plt.subplots(figsize=(6, 3.5))
    for i, m in enumerate(metodos):
        ax.bar(x + i * ancho, [tasa[e].get(m, 0) for e in escenarios], ancho, label=m)
    ax.set_xticks(x + ancho * (len(metodos) - 1) / 2, escenarios)
    ax.set_ylabel("Tasa de éxito (%)")
    ax.set_ylim(0, 105)
    ax.grid(axis="y", alpha=0.3)
    ax.legend()
    guardar(fig, "tasa_exito")


def main():
    p = argparse.ArgumentParser()
    p.add_argument("tipo", choices=["curva", "exito"])
    p.add_argument("archivos", nargs="+")
    args = p.parse_args()
    curva(args.archivos) if args.tipo == "curva" else exito(args.archivos)


if __name__ == "__main__":
    main()
