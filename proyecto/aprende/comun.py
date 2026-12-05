"""Funciones compartidas por los ejercicios de aprendizaje (no necesitan CARLA).

Cada ejercicio guarda sus figuras en proyecto/aprende/figuras/ y, si hay pantalla,
también las muestra en una ventana. Con --sin-ventana solo las guarda.
"""

import os
import sys
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "src"))          # para importar el código del proyecto

import matplotlib  # noqa: E402

MOSTRAR = bool(os.environ.get("DISPLAY")) and "--sin-ventana" not in sys.argv
if not MOSTRAR:
    matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402

FIGURAS = AQUI / "figuras"

# Colores usados en todo el tutorial
AZUL, NARANJA, VERDE, ROJO, GRIS = "#2b6cb0", "#dd6b20", "#2a9d8f", "#c53030", "#555555"


def guardar(fig, nombre: str):
    FIGURAS.mkdir(exist_ok=True)
    ruta = FIGURAS / f"{nombre}.png"
    fig.savefig(ruta, dpi=110, bbox_inches="tight")
    print("Figura guardada en", ruta)


def mostrar():
    if MOSTRAR:
        plt.show()
