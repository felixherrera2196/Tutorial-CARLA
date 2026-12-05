"""Junta los CSV de evaluación y arma la tabla de resultados del artículo.

    python proyecto/src/resumen.py resultados/evaluacion/*.csv

Imprime una tabla en Markdown y la guarda en resultados/tabla_resultados.md.
También compara los dos métodos en cada escenario con la prueba exacta de Fisher
(tasa de éxito) si scipy está instalado.
"""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

import numpy as np


def leer(archivos):
    filas = []
    for a in archivos:
        with open(a, newline="") as f:
            filas.extend(csv.DictReader(f))
    return filas


def media_desv(valores):
    if not valores:
        return "—"
    v = np.asarray(valores, dtype=float)
    return f"{v.mean():.1f} ± {v.std(ddof=1) if len(v) > 1 else 0.0:.1f}"


def main():
    p = argparse.ArgumentParser()
    p.add_argument("archivos", nargs="+")
    p.add_argument("--salida", default="resultados/tabla_resultados.md")
    args = p.parse_args()

    filas = leer(args.archivos)
    grupos = defaultdict(list)
    for f in filas:
        grupos[(f["escenario"], f["metodo"])].append(f)

    lineas = ["| Escenario | Método | N | Éxito (%) | Choque (%) | Atorado (%) | Avance (m) | Tiempo al llegar (s) | Distancia recorrida (m) |",
              "|---|---|---|---|---|---|---|---|---|"]
    for (esc, met), g in sorted(grupos.items()):
        n = len(g)
        pct = lambda r: 100.0 * sum(x["resultado"] == r for x in g) / n
        avance = [float(x["progress"]) for x in g]
        tiempo = [float(x["time"]) for x in g if x["resultado"] == "exito"]
        dist = [float(x["path_length"]) for x in g if x["resultado"] == "exito"]
        lineas.append(f"| {esc} | {met} | {n} | {pct('exito'):.0f} | {pct('choque'):.0f} | "
                      f"{pct('atorado'):.0f} | {media_desv(avance)} | {media_desv(tiempo)} | {media_desv(dist)} |")

    # Comparación estadística de la tasa de éxito por escenario
    try:
        from scipy.stats import fisher_exact

        lineas += ["", "| Escenario | Prueba de Fisher (éxito) | p |", "|---|---|---|"]
        metodos = sorted({m for _, m in grupos})
        if len(metodos) == 2:
            for esc in sorted({e for e, _ in grupos}):
                tabla = []
                for m in metodos:
                    g = grupos.get((esc, m), [])
                    ok = sum(x["resultado"] == "exito" for x in g)
                    tabla.append([ok, len(g) - ok])
                _, pval = fisher_exact(tabla)
                lineas.append(f"| {esc} | {metodos[0]} vs {metodos[1]} | {pval:.4f} |")
    except ImportError:
        lineas += ["", "(Instala scipy para agregar la prueba estadística: pip install scipy)"]

    texto = "\n".join(lineas)
    print(texto)
    Path(args.salida).parent.mkdir(parents=True, exist_ok=True)
    Path(args.salida).write_text(texto + "\n")
    print("\nGuardado en", args.salida)


if __name__ == "__main__":
    main()
