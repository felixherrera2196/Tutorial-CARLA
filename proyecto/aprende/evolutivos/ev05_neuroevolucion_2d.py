"""Ejercicio EV5 · Neuroevolución completa en el mundo 2D: ¡tu artículo en miniatura!

Junta todo:
  - la red de EV4 (6 -> 8 -> 2),
  - el algoritmo genético de EV2/EV3,
  - la función de aptitud del proyecto (avance, éxito, choque, atasco, lentitud),
  - el mundo 2D con los mismos escenarios y sectores de LiDAR que en CARLA.

Entrena con abierto, disperso y pasillo (con ruido), y prueba en los cuatro escenarios,
incluida la trampa_u que la red NUNCA vio. Al final compara contra campos potenciales.
Tarda alrededor de un minuto.

    python proyecto/aprende/evolutivos/ev05_neuroevolucion_2d.py
    python proyecto/aprende/evolutivos/ev05_neuroevolucion_2d.py --generaciones 40 --semilla 2
"""

import argparse
import sys
import time
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import AZUL, FIGURAS, NARANJA, ROJO, guardar, mostrar, plt  # noqa: E402

import numpy as np  # noqa: E402

from mundo_juguete import MundoJuguete, correr, dibujar_escenario  # noqa: E402
from neuroevolucion import AlgoritmoGenetico, ConfigAG, RedNeuronal, aptitud_episodio  # noqa: E402
from potential_fields import PotentialFieldController  # noqa: E402
from scenarios import SCENARIOS  # noqa: E402

p = argparse.ArgumentParser()
p.add_argument("--generaciones", type=int, default=60)
p.add_argument("--poblacion", type=int, default=30)
p.add_argument("--semilla", type=int, default=1)
p.add_argument("--sin-ventana", action="store_true")
args = p.parse_args()

ENTRENAMIENTO = ["abierto", "disperso", "pasillo"]
mundo = MundoJuguete()
red = RedNeuronal((6, 8, 2))
ag = AlgoritmoGenetico(red.n_genes, ConfigAG(poblacion=args.poblacion, semilla=args.semilla))
max_s = mundo.cfg.max_seconds

curva_mejor, curva_media = [], []
t0 = time.time()
for g in range(args.generaciones):
    # Ruido distinto en cada generación (2 variaciones por escenario): la red no puede memorizar
    semillas = [1000 * args.semilla + 2 * g, 1000 * args.semilla + 2 * g + 1]
    apts = []
    for genoma in ag.poblacion:
        red.set_genoma(genoma)
        apts.append(np.mean([aptitud_episodio(correr(mundo, red, e, s)[0], max_s)
                             for e in ENTRENAMIENTO for s in semillas]))
    apts = np.array(apts)
    curva_mejor.append(apts.max())
    curva_media.append(apts.mean())
    print(f"gen {g:3d}  mejor {apts.max():7.1f}  media {apts.mean():7.1f}  σ {ag.sigma:.3f}  "
          f"({time.time() - t0:.0f} s)")
    ag.siguiente_generacion(apts)


# Elegir al mejor de la población final con una "validación": escenarios de entrenamiento
# con 5 variaciones que no se usaron al entrenar (semillas 9001-9005).
def validar(genoma):
    red.set_genoma(genoma)
    return np.mean([aptitud_episodio(correr(mundo, red, e, s)[0], max_s)
                    for e in ENTRENAMIENTO for s in range(9001, 9006)])


vals = [validar(gn) for gn in ag.poblacion]
mejor_g = ag.poblacion[int(np.argmax(vals))].copy()
print(f"\nMejor en validación: {max(vals):.1f}")

FIGURAS.mkdir(exist_ok=True)
np.save(FIGURAS / "ev05_mejor_genoma.npy", mejor_g)

# --- Curva de aprendizaje ---
fig, ax = plt.subplots(figsize=(6.5, 3.8))
ax.plot(curva_mejor, color=AZUL, label="mejor individuo")
ax.plot(curva_media, color=NARANJA, label="media de la población")
ax.set_xlabel("generación")
ax.set_ylabel("aptitud")
ax.grid(alpha=0.3)
ax.legend()
ax.set_title("EV5 · Curva de aprendizaje en el mundo 2D")
guardar(fig, "ev05a_curva")

# --- Prueba: red vs. campos potenciales en los 4 escenarios (sin ruido) ---
red.set_genoma(mejor_g)
cp = PotentialFieldController()
fig, axes = plt.subplots(1, 4, figsize=(15, 6), sharey=True)
print("\nPrueba (la trampa_u nunca se vio al entrenar):")
for ax, esc in zip(axes, SCENARIOS):
    for nombre, ctrl, color in (("red", red, AZUL), ("campos pot.", cp, ROJO)):
        info, tray = correr(mundo, ctrl, esc)
        res = "éxito" if info["success"] else "choque" if info["collision"] else "atorado" if info["stuck"] else "tiempo"
        ax.plot(tray[:, 1], tray[:, 0], color=color, lw=2, label=f"{nombre}: {res}")
        print(f"   {esc:9s} {nombre:12s} {res:8s} avance {info['progress']:5.1f} m")
    dibujar_escenario(ax, mundo)
    ax.set_xlim(-10, 10)
    ax.set_ylim(-3, 85)
    ax.set_title(esc + (" (no vista)" if esc not in ENTRENAMIENTO else ""))
    ax.legend(loc="lower center", fontsize=8)
    if ax is not axes[0]:
        ax.set_ylabel("")
fig.suptitle("EV5 · Red neuronal evolucionada (azul) vs. campos potenciales (rojo)")
guardar(fig, "ev05b_red_vs_cp")
mostrar()
