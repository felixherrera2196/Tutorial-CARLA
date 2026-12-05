# 20. Proyecto · Neuroevolución: entrenar la red con un algoritmo genético

[⬅️ Anterior](19_proyecto_escenarios.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 21. Experimentos y resultados](21_proyecto_experimentos.md)

---

## 🎯 Objetivo

- [ ] Entender la red, el genoma, el algoritmo genético y la función de aptitud.
- [ ] Lanzar un entrenamiento de prueba y uno completo.
- [ ] Leer la curva de aprendizaje y saber continuar un entrenamiento interrumpido.

---

## 🧠 Cómo funciona

> 📘 Si todavía no lo hiciste, primero sigue el [capítulo 16](16_aprende_evolutivos.md): ahí
> se construye todo esto paso a paso con ejercicios, y el ejercicio EV5 es este mismo
> entrenamiento en un mundo 2D.

### La red

```
 entradas (6)          oculta (8)          salidas (2)
 s0 ─┐
 s1 ─┤                  ○                    ○ → acel/freno  [-1, 1]
 s2 ─┼──── W1, b1 ────► ○ ──── W2, b2 ─────►
 s3 ─┤      tanh        ○        tanh        ○ → volante     [-1, 1]
 s4 ─┤                  ...
 meta┘
```

- Perceptrón multicapa con `tanh` en todas las capas, así las salidas quedan en `[-1, 1]`.
- `(6, 8, 2)` tiene 6·8 + 8 + 8·2 + 2 = **74 parámetros**.
- Todos los pesos viven en un solo vector: el **genoma**. El algoritmo genético no sabe que
  es una red; solo busca el vector de 74 números con mejor aptitud.

### El algoritmo genético (`AlgoritmoGenetico`)

```mermaid
flowchart LR
    P[Población<br/>30 genomas] --> E[Evaluar cada uno<br/>en CARLA]
    E --> A[Aptitud]
    A --> S[Elitismo: los 2 mejores pasan]
    A --> T[Torneo de 3: elegir padres]
    T --> C[Cruce uniforme]
    C --> M[Mutación gaussiana<br/>σ decrece cada generación]
    S --> N[Nueva población]
    M --> N
    N --> E
```

| Parámetro (`ConfigAG`) | Valor | Qué hace |
|---|---|---|
| `poblacion` | 30 | Individuos por generación |
| `elite` | 2 | Los mejores pasan sin cambios (la mejor aptitud nunca empeora) |
| `torneo` | 3 | Presión de selección |
| `prob_cruce` | 0.8 | Probabilidad de cruzar dos padres |
| `prob_mutacion` | 0.15 | Probabilidad de mutar cada gen |
| `sigma` | 0.3 → 0.02 | Tamaño de la mutación; se multiplica por 0.98 cada generación |

### La función de aptitud (`aptitud_episodio`)

Es la misma idea de tu tesis, ordenada:

| Término | Valor | Para qué |
|---|---|---|
| + avance hacia la meta | 1 punto por metro | Premia avanzar en la dirección correcta (no dar vueltas) |
| + llegar a la meta | +100 | Objetivo principal |
| + rapidez al llegar | +1 por segundo sobrante | Desempata entre los que llegan |
| − choque | −50 | |
| − atorado | −30 | Quedarse en el mismo lugar |
| − lento | −20 | Velocidad media < 2 m/s |

La aptitud de un individuo es el **promedio** sobre los escenarios de entrenamiento.

> 🤔 **¿Por qué avance hacia la meta y no distancia recorrida?** Porque con distancia
> recorrida el agente aprende a dar vueltas en círculos sin chocar. Es un comportamiento
> degenerado muy común; menciónalo en el artículo como decisión de diseño.

---

## 🛠️ Paso a paso

### Paso 1 · Prueba de humo (sin CARLA)

```bash
python proyecto/tests/test_flujo_simulado.py
```

Entrena unas generaciones en el mundo 2D de juguete. Si termina con `FLUJO COMPLETO OK`, el
código está bien y puedes pasar al simulador.

### Paso 2 · Entrenamiento corto en CARLA

**🖥️ Terminal 1:** `bash scripts/03_lanzar_carla.sh --offscreen --low`
**🖥️ Terminal 2:**

```bash
python proyecto/src/entrenar.py --generaciones 3 --poblacion 6 \
    --escenarios disperso --spawn 12 --sin-render --salida resultados/prueba
```

```text
Red [6, 8, 2] -> 74 genes | población 6 | escenarios ['disperso']
gen   0  mejor     31.2  media    -18.4  sigma 0.300  éxitos del mejor 0/1  (95 s)
gen   1  mejor     58.9  media     -2.1  sigma 0.294  éxitos del mejor 0/1  (88 s)
gen   2  mejor    187.5  media     20.3  sigma 0.288  éxitos del mejor 1/1  (91 s)
```

Con los segundos por generación calcula cuánto tardará el entrenamiento completo:
`segundos × (30 / 6) × (3 escenarios / 1) × generaciones`.

### Paso 3 · Entrenamiento completo (déjalo corriendo de noche)

```bash
python proyecto/src/entrenar.py --generaciones 60 --poblacion 30 \
    --escenarios abierto disperso pasillo --spawn 12 --ruido --sin-render --semilla 1
```

Para el artículo repite con **3 a 5 semillas** (`--semilla 2`, `--semilla 3`, ...): así
demuestras que el resultado no fue suerte.

> 💡 Para que no se corte si cierras la terminal:
> `nohup python proyecto/src/entrenar.py ... > entrenamiento_s1.log 2>&1 &`
> y revisa el avance con `tail -f entrenamiento_s1.log`.

### Paso 4 · Si se interrumpe, continúa

```bash
python proyecto/src/entrenar.py --continuar resultados/entrenamiento_s1
```

Se guarda el estado completo cada generación (población, σ y generador aleatorio), así que
continúa exactamente donde se quedó.

### Paso 5 · Revisa el progreso

```bash
python proyecto/src/graficar.py curva resultados/entrenamiento_s*/progreso.csv
```

Genera `resultados/figuras/curva_aprendizaje.png` (y `.pdf` para el artículo).

| Si la curva... | Probablemente... |
|---|---|
| Sube y se aplana arriba | Bien: convergió |
| Se aplana muy pronto y abajo | Poca diversidad: sube `sigma` o `poblacion` |
| Sube y baja mucho | Ruido en la evaluación: más escenarios por individuo |
| La media nunca mejora pero el mejor sí | Normal al inicio; si persiste, baja `sigma` |

### Paso 6 · Mira al mejor

```bash
python proyecto/src/ver_individuo.py --metodo red --entrenamiento resultados/entrenamiento_s1 \
    --escenario trampa_u --spawn 12
```

¡La `trampa_u` no la vio nunca al entrenar!

---

## 🧪 Variantes (ablaciones para el artículo)

```bash
# Igual que en tu tesis: solo los 5 sectores, sin meta
python proyecto/src/entrenar.py ... --sin-meta --salida resultados/sin_meta_s1

# Más resolución de LiDAR
python proyecto/src/entrenar.py ... --sectores 9 --salida resultados/sectores9_s1

# Red más grande
python proyecto/src/entrenar.py ... --ocultas 16 --salida resultados/oculta16_s1
```

---

## ✅ Listo para continuar cuando

- Terminaste al menos un entrenamiento completo y la curva de aprendizaje convergió.
- El mejor individuo llega a la meta en `abierto`, `disperso` y `pasillo`.

[⬅️ Anterior](19_proyecto_escenarios.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 21. Experimentos y resultados](21_proyecto_experimentos.md)
