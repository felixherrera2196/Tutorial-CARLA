"""Ejercicio CP6 · Calibrar la línea base de forma justa.

Prueba una rejilla de valores de k_rep e influence SOLO en los escenarios fáciles
(abierto y disperso, con 5 variaciones de obstáculos) y muestra la tasa de éxito.
Así eliges los parámetros con un criterio que puedes reportar en el artículo.

    python proyecto/aprende/campos_potenciales/cp06_calibrar.py
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from comun import guardar, mostrar, plt  # noqa: E402

import numpy as np  # noqa: E402

from mundo_juguete import MundoJuguete, correr  # noqa: E402
from potential_fields import PFConfig, PotentialFieldController  # noqa: E402

K_REP = [0.005, 0.05, 0.5]
INFLUENCIA = [0.08, 0.15, 0.35, 0.7]
ESCENARIOS = ["abierto", "disperso"]
SEMILLAS = [None, 1, 2, 3, 4]

mundo = MundoJuguete()
exito = np.zeros((len(K_REP), len(INFLUENCIA)))
tiempo = np.zeros_like(exito)
for i, kr in enumerate(K_REP):
    for j, inf in enumerate(INFLUENCIA):
        ctrl = PotentialFieldController(cfg=PFConfig(k_rep=kr, influence=inf))
        oks, ts = 0, []
        for esc in ESCENARIOS:
            for s in SEMILLAS:
                info, _ = correr(mundo, ctrl, esc, s)
                oks += info["success"]
                if info["success"]:
                    ts.append(info["time"])
        exito[i, j] = 100 * oks / (len(ESCENARIOS) * len(SEMILLAS))
        tiempo[i, j] = np.mean(ts) if ts else np.nan
        print(f"k_rep={kr:<5} influence={inf:<5} éxito {exito[i, j]:5.1f} %  tiempo medio {tiempo[i, j]:5.1f} s")

fig, ax = plt.subplots(figsize=(6, 4.5))
im = ax.imshow(exito, cmap="RdYlGn", vmin=0, vmax=100)
ax.set_xticks(range(len(INFLUENCIA)), [str(v) for v in INFLUENCIA])
ax.set_yticks(range(len(K_REP)), [str(v) for v in K_REP])
ax.set_xlabel("influence (distancia normalizada)")
ax.set_ylabel("k_rep")
for i in range(len(K_REP)):
    for j in range(len(INFLUENCIA)):
        ax.text(j, i, f"{exito[i, j]:.0f}%\n{tiempo[i, j]:.1f}s", ha="center", va="center", fontsize=9)
fig.colorbar(im, ax=ax, label="tasa de éxito (%)")
ax.set_title("CP6 · Calibración en escenarios fáciles\n(% de éxito y tiempo medio al llegar)")
guardar(fig, "cp06_calibrar")
mostrar()

i, j = np.unravel_index(np.nanargmax(exito - 0.01 * np.nan_to_num(tiempo, nan=99)), exito.shape)
print(f"\nMejor combinación: k_rep={K_REP[i]}, influence={INFLUENCIA[j]} "
      "(máximo éxito; desempate por menor tiempo)")
