"""Ejercicio EV6 · Cuidado con la función de aptitud: el AG hace "trampa" si lo dejas.

Entrena dos veces la misma red en el mismo mundo, cambiando SOLO la aptitud:
  A) "tiempo sin chocar": parece razonable (un buen conductor no choca)... pero la forma
     más fácil de no chocar es casi no moverse. Llegar a la meta además TERMINA el episodio,
     así que ni siquiera conviene llegar.
  B) la aptitud del proyecto: avance HACIA la meta + premio por llegar - castigos.

El AG optimiza exactamente lo que le pides, no lo que quisiste decir.

    python proyecto/aprende/evolutivos/ev06_aptitud_tramposa.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import AZUL, ROJO, guardar, mostrar, plt  # noqa: E402

import numpy as np  # noqa: E402

from mundo_juguete import MundoJuguete, correr, dibujar_escenario  # noqa: E402
from neuroevolucion import AlgoritmoGenetico, ConfigAG, RedNeuronal, aptitud_episodio  # noqa: E402

ESCENARIOS = ["abierto", "disperso"]
mundo = MundoJuguete()
red = RedNeuronal((6, 8, 2))

APTITUDES = {
    "A) tiempo sin chocar": lambda info: info["time"],
    "B) aptitud del proyecto": lambda info: aptitud_episodio(info, mundo.cfg.max_seconds),
}


def entrenar(f_aptitud, generaciones=40, semilla=1):
    ag = AlgoritmoGenetico(red.n_genes, ConfigAG(poblacion=24, semilla=semilla))
    for g in range(generaciones):
        apts = []
        for genoma in ag.poblacion:
            red.set_genoma(genoma)
            apts.append(np.mean([f_aptitud(correr(mundo, red, e, g)[0]) for e in ESCENARIOS]))
        ag.siguiente_generacion(np.array(apts))
    return ag.poblacion[0]          # el élite de la última generación


fig, axes = plt.subplots(1, 2, figsize=(9, 6.5), sharey=True)
for ax, (nombre, f), color in zip(axes, APTITUDES.items(), (ROJO, AZUL)):
    red.set_genoma(entrenar(f))
    info, tray = correr(mundo, red, "disperso")
    res = "éxito" if info["success"] else "choque" if info["collision"] else "atorado" if info["stuck"] else "se acabó el tiempo"
    print(f"{nombre:26s}: {res:18s} recorrió {info['path_length']:6.1f} m, avanzó {info['progress']:5.1f} m")
    dibujar_escenario(ax, mundo)
    ax.plot(tray[:, 1], tray[:, 0], color=color, lw=1.5)
    ax.set_xlim(-10, 10)
    ax.set_ylim(-5, 85)
    ax.set_title(f"{nombre}\n{res}: recorrió {info['path_length']:.0f} m, avanzó {info['progress']:.0f} m")
axes[1].set_ylabel("")
fig.suptitle("EV6 · Misma red, mismo AG, distinta aptitud")
guardar(fig, "ev06_aptitud_tramposa")
mostrar()
