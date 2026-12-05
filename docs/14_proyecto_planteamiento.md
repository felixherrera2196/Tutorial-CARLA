# 14. Proyecto · Planteamiento del artículo y diseño experimental

[⬅️ Anterior](13_solucion_problemas.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 15. Aprende campos potenciales](15_aprende_campos_potenciales.md)

---

> 🧭 **Aquí empieza la parte del proyecto.** Los capítulos 14 a 22 llevan, paso a paso, de la
> teoría al código y del código al artículo. Los capítulos 15 y 16 enseñan **campos potenciales**
> y **algoritmos evolutivos** desde cero con ejercicios que no necesitan CARLA; del 17 en
> adelante se aplica todo en el simulador. El objetivo: comparar una **red neuronal entrenada con un algoritmo genético
> (neuroevolución)** contra un método clásico (**campos potenciales**) para **evadir
> obstáculos con LiDAR** en CARLA 1.0.

## 🎯 Objetivo

- [ ] Tener clara la pregunta de investigación y la contribución.
- [ ] Definir el diseño experimental **antes** de entrenar nada.
- [ ] Conocer la estructura del código del proyecto.

---

## 🧠 El artículo en una página

**Pregunta.** ¿Puede un controlador reactivo aprendido por neuroevolución, con la misma
percepción mínima (5 sectores de LiDAR), evadir obstáculos mejor que los campos potenciales
en escenarios donde estos fallan (mínimos locales, pasillos estrechos)?

**Hipótesis.**
- H1: en escenarios simples (`abierto`, `disperso`) ambos métodos tienen tasas de éxito similares.
- H2: en la `trampa_u` y el `pasillo` la red tiene mayor tasa de éxito que los campos potenciales.
- H3: la red generaliza a un punto de salida y a variaciones de obstáculos no vistas en el entrenamiento.

**Contribución** (lo que lo hace publicable):
1. Comparación directa y **justa**: misma observación, mismo vehículo, mismos escenarios y
   semillas para los dos métodos.
2. Escenarios diseñados para provocar las fallas conocidas de los campos potenciales.
3. Implementación en **CARLA 1.0** (Unreal Engine 5, física Chaos), con código abierto y
   reproducible.
4. Una red diminuta (≈ 70 parámetros) que se puede explicar y correr en cualquier computadora.

---

## 🛠️ Diseño experimental

### Variables

| Tipo | Variable | Valores |
|---|---|---|
| Independiente | Método | Campos potenciales, Neuroevolución |
| Independiente | Escenario | `abierto`, `disperso`, `pasillo`, `trampa_u` |
| Control | Vehículo, LiDAR, mapa, `fixed_delta`, meta (80 m), tiempo máximo (40 s) | Fijos |
| Dependiente | Tasa de éxito, tasa de choques, atascos, avance, tiempo al llegar, distancia recorrida | Medidas |

### Protocolo de entrenamiento y prueba

| | Entrenamiento | Prueba |
|---|---|---|
| Punto de salida | Uno (ej. `spawn 12`) | El de entrenamiento **y otro nuevo** (ej. `spawn 40`) |
| Escenarios | `abierto`, `disperso`, `pasillo` | Los cuatro, **incluida `trampa_u`** (nunca vista) |
| Obstáculos | Con ruido (`--ruido`) | Exactos (episodio 0) + 9 variaciones con semilla |
| Repeticiones | 3 a 5 semillas del AG | 10 episodios por escenario y punto de salida |

> 🤔 **¿Por qué dejar la `trampa_u` fuera del entrenamiento?** Porque si la red la resuelve
> sin haberla visto, demuestra que aprendió un comportamiento general (H3) y no que memorizó
> el escenario. Es un resultado mucho más fuerte.

### Ablaciones (opcionales, suman al artículo)

- Número de sectores: 5, 9 y 15 (`--sectores`).
- Con y sin ángulo a la meta como entrada (`--sin-meta`, como en tu tesis).
- Tamaño de la capa oculta: 4, 8 y 16 neuronas (`--ocultas`).

---

## 🗂️ Estructura del código

```text
proyecto/
├── requirements.txt
├── aprende/                   ← ejercicios de los capítulos 15 y 16 (sin CARLA)
│   ├── campos_potenciales/    ← cp01 ... cp06
│   └── evolutivos/            ← ev01 ... ev06
├── src/
│   ├── carla_env.py           ← entorno: vehículo, LiDAR, colisión, obstáculos, fin de episodio
│   ├── lidar_utils.py         ← nube de puntos -> sectores (sin CARLA)
│   ├── scenarios.py           ← escenarios y ruido de obstáculos
│   ├── potential_fields.py    ← método clásico (sin CARLA)
│   ├── neuroevolucion.py      ← red neuronal + algoritmo genético + aptitud (sin CARLA)
│   ├── experimento.py         ← correr un episodio
│   ├── entrenar.py            ← entrenamiento con el AG
│   ├── evaluar.py             ← evaluación de cualquiera de los dos métodos -> CSV
│   ├── resumen.py             ← tabla de resultados + prueba estadística
│   ├── graficar.py            ← figuras para el artículo
│   ├── ver_individuo.py       ← ver manejar a un método (y grabarlo)
│   ├── mundo_juguete.py       ← mundo 2D con la misma interfaz que CarlaEnv (sin CARLA)
│   ├── buscar_spawn_recto.py  ← encontrar calles rectas
│   └── check_speed.py         ← velocidad de simulación del entorno
└── tests/
    ├── test_sin_simulador.py  ← pruebas unitarias (sin CARLA)
    └── test_flujo_simulado.py ← todo el flujo con un mundo 2D de juguete (sin CARLA)
```

Las partes marcadas "sin CARLA" se prueban en segundos sin abrir el simulador:

```bash
source ~/carla_venv/bin/activate
pip install -r proyecto/requirements.txt
python proyecto/tests/test_sin_simulador.py
python proyecto/tests/test_flujo_simulado.py
```

> 💡 `test_flujo_simulado.py` corre **entrenamiento, evaluación, tabla y gráficas** con un
> mundo de juguete. Si pasa, sabes que el código del proyecto funciona antes de gastar horas
> de simulador.

---

## 📅 Plan de trabajo sugerido

| Semana | Capítulos | Entregable |
|---|---|---|
| 1 | 0–10 | CARLA funcionando y entendido |
| 2 | 14–16 | Teoría y ejercicios de campos potenciales y algoritmos evolutivos (sin CARLA) |
| 3 | 17–19 | Entorno, campos potenciales calibrados, escenarios probados |
| 4 | 20 | Entrenamientos (corren solos, de noche) |
| 5 | 21 | Evaluación, tabla, figuras y videos |
| 6 | 22 | Artículo escrito |

En paralelo, desde la semana 1: elige el congreso o revista y su fecha límite, y lee 5 a 8
artículos para el estado del arte (capítulo 22).

---

## ✅ Listo para continuar cuando

- Puedes explicar la pregunta, las hipótesis y la contribución en 1 minuto.
- Las dos pruebas sin simulador pasan.

[⬅️ Anterior](13_solucion_problemas.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 15. Aprende campos potenciales](15_aprende_campos_potenciales.md)
