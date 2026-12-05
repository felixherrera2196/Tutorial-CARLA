# 21. Proyecto · Experimentos y resultados

[⬅️ Anterior](20_proyecto_neuroevolucion.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 22. Escribir el artículo](22_proyecto_articulo.md)

---

## 🎯 Objetivo

- [ ] Evaluar los dos métodos en las mismas condiciones.
- [ ] Obtener la tabla de resultados con prueba estadística.
- [ ] Generar las figuras y los videos para el artículo.

---

## 🛠️ Paso a paso

### Paso 1 · Evalúa los dos métodos

Mismos escenarios, mismos puntos de salida (el de entrenamiento **y** el nuevo) y mismas
semillas:

```bash
ESC="abierto disperso pasillo trampa_u"
SPAWNS="12 40"      # entrenamiento y prueba

python proyecto/src/evaluar.py --metodo cp  --escenarios $ESC --spawns $SPAWNS --episodios 10 --sin-render
python proyecto/src/evaluar.py --metodo red --entrenamiento resultados/entrenamiento_s1 \
    --escenarios $ESC --spawns $SPAWNS --episodios 10 --sin-render
```

Cada uno genera un CSV en `resultados/evaluacion/` con una fila por episodio.

> 💡 Si entrenaste con varias semillas, evalúa cada una con `--salida resultados/evaluacion_s2`,
> etc., y reporta el promedio entre semillas (o la mejor, diciendo cómo se eligió).

### Paso 2 · Tabla de resultados

```bash
python proyecto/src/resumen.py resultados/evaluacion/*.csv
```

```text
| Escenario | Método | N | Éxito (%) | Choque (%) | Atorado (%) | Avance (m) | Tiempo al llegar (s) | Distancia recorrida (m) |
|---|---|---|---|---|---|---|---|---|
| trampa_u | campos_potenciales | 20 | ... | ... | ... | ... | ... | ... |
| trampa_u | neuroevolucion     | 20 | ... | ... | ... | ... | ... | ... |
...
| Escenario | Prueba de Fisher (éxito) | p |
| trampa_u | campos_potenciales vs neuroevolucion | ... |
```

Se guarda en `resultados/tabla_resultados.md`; cópiala a tu artículo.

> 🤔 **¿Por qué la prueba exacta de Fisher?** Porque compara dos proporciones (éxitos /
> episodios) con muestras pequeñas. Si p < 0.05, la diferencia en la tasa de éxito entre los
> dos métodos en ese escenario es estadísticamente significativa.

### Paso 3 · Figuras

```bash
python proyecto/src/graficar.py curva resultados/entrenamiento_s*/progreso.csv
python proyecto/src/graficar.py exito resultados/evaluacion/*.csv
```

En `resultados/figuras/` quedan `curva_aprendizaje` y `tasa_exito` en PNG (300 dpi) y PDF.

### Paso 4 · Trayectorias y videos

Graba los episodios más ilustrativos (sobre todo la `trampa_u` con los dos métodos):

```bash
python proyecto/src/ver_individuo.py --metodo cp  --escenario trampa_u --spawn 40 --grabar
python proyecto/src/ver_individuo.py --metodo red --entrenamiento resultados/entrenamiento_s1 \
    --escenario trampa_u --spawn 40 --grabar
```

Luego reprodúcelos (capítulo 9) y haz capturas de pantalla desde arriba para una figura
con las dos trayectorias, o graba la pantalla para un video complementario.

### Paso 5 · Ablaciones (si las hiciste)

Evalúa cada variante con su propia carpeta de salida y agrega una tabla pequeña:

| Variante | Entradas | Parámetros | Éxito promedio (%) |
|---|---|---|---|
| Base | 5 sectores + meta | 74 | |
| Sin meta (como la tesis) | 5 sectores | 66 | |
| 9 sectores | 9 sectores + meta | 106 | |
| Oculta de 16 | 5 sectores + meta | 146 | |

---

## 📋 Checklist de reproducibilidad

Guarda y reporta:

- [ ] Versión de CARLA, mapa, puntos de salida y calidad gráfica.
- [ ] GPU, CPU, RAM y factor de tiempo real (capítulo 10).
- [ ] `config.json` de cada entrenamiento (ya incluye AG, aptitud y entorno).
- [ ] Valores finales de `PFConfig` y cómo se calibraron.
- [ ] Semillas de entrenamiento y de evaluación.
- [ ] Commit del repositorio con el que se obtuvieron los resultados (`git rev-parse HEAD`).

---

## ✅ Listo para continuar cuando

- Tienes la tabla de resultados, la prueba estadística, dos figuras y las grabaciones.

[⬅️ Anterior](20_proyecto_neuroevolucion.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 22. Escribir el artículo](22_proyecto_articulo.md)
