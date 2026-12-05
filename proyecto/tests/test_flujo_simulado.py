"""Prueba de humo de todo el flujo SIN CARLA: entrenar -> evaluar -> resumen -> gráficas.

Reemplaza CarlaEnv por un mundo 2D de juguete (modelo de bicicleta + obstáculos de los
mismos escenarios), así se puede revisar que el código del proyecto corre de principio a
fin antes de gastar horas de simulador.

    python proyecto/tests/test_flujo_simulado.py
"""

import shutil
import sys
import tempfile
import types
from pathlib import Path

import numpy as np

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "src"))
sys.modules.setdefault("carla", types.ModuleType("carla"))   # stub: no se usa en el mundo de juguete

from mundo_juguete import MundoJuguete  # noqa: E402


def main():
    import entrenar
    import evaluar
    import graficar
    import resumen

    entrenar.CarlaEnv = MundoJuguete
    evaluar.CarlaEnv = MundoJuguete

    tmp = Path(tempfile.mkdtemp())
    try:
        ent = tmp / "entrenamiento"
        sys.argv = ["entrenar", "--generaciones", "4", "--poblacion", "8",
                    "--escenarios", "disperso", "--salida", str(ent), "--ruido"]
        entrenar.main()
        assert (ent / "mejor_genoma.npy").exists() and (ent / "progreso.csv").exists()

        # Continuar el entrenamiento hasta 6 generaciones
        import json
        cfg = json.loads((ent / "config.json").read_text())
        cfg["generaciones"] = 6
        (ent / "config.json").write_text(json.dumps(cfg))
        sys.argv = ["entrenar", "--continuar", str(ent)]
        entrenar.main()
        assert len((ent / "progreso.csv").read_text().strip().splitlines()) == 7   # cabecera + 6

        ev = tmp / "evaluacion"
        for metodo in ("cp", "red"):
            sys.argv = ["evaluar", "--metodo", metodo, "--entrenamiento", str(ent),
                        "--escenarios", "abierto", "disperso", "trampa_u", "--episodios", "3", "--salida", str(ev)]
            evaluar.main()
        sys.argv = ["resumen", *map(str, ev.glob("*.csv")), "--salida", str(tmp / "tabla.md")]
        resumen.main()
        assert "trampa_u" in (tmp / "tabla.md").read_text()

        graficar.SALIDA = tmp / "figuras"
        graficar.curva([ent / "progreso.csv"])
        graficar.exito(list(ev.glob("*.csv")))
        assert (tmp / "figuras" / "curva_aprendizaje.png").exists()
        print("\nFLUJO COMPLETO OK")
    finally:
        shutil.rmtree(tmp)


if __name__ == "__main__":
    main()
