# 22. Proyecto · Escribir el artículo

[⬅️ Anterior](21_proyecto_experimentos.md) · [🏠 Inicio](../README.md)

---

## 🎯 Objetivo

- [ ] Tener la estructura del artículo con lo que va en cada sección.
- [ ] Saber qué figuras y tablas usar.
- [ ] Elegir dónde publicarlo.

---

## 🧠 Estructura (formato IEEE de congreso, 4–6 páginas)

| Sección | Extensión | Qué escribir | De dónde sale |
|---|---|---|---|
| **Título** | 1 línea | Método + tarea + simulador. Ej.: *"Neuroevolución de controladores reactivos para evasión de obstáculos con LiDAR: comparación con campos potenciales en CARLA"* | Cap. 14 |
| **Resumen** | 150–250 palabras | Problema, método, escenarios, resultado principal con números, conclusión | Tabla del cap. 21 |
| **I. Introducción** | ~1 columna | Por qué la evasión reactiva importa; límites de los campos potenciales (mínimos locales, oscilaciones); qué propones; lista de contribuciones | Cap. 14 |
| **II. Trabajo relacionado** | ~1 columna | Campos potenciales y sus variantes; redes evolutivas para evasión (p. ej. Eraqi et al., 2016); NEAT y neuroevolución vs. RL con gradiente; simuladores (CARLA) | Lectura |
| **III. Método** | 1–1.5 columnas | Entorno y observación (sectores, meta), acción, red (74 parámetros), AG (tabla de parámetros), función de aptitud (tabla), campos potenciales (ecuación y parámetros) | Caps. 17, 18, 20 |
| **IV. Configuración experimental** | ~0.5 columna | CARLA 1.0, mapa, puntos de salida, escenarios (figura), protocolo de entrenamiento/prueba, semillas, hardware y factor de tiempo real | Caps. 10, 19, 21 |
| **V. Resultados** | 1–1.5 columnas | Curva de aprendizaje, tabla de resultados con p-valores, figura de tasa de éxito, trayectorias en la `trampa_u`, ablaciones | Cap. 21 |
| **VI. Discusión** | ~0.5 columna | Por qué la red evita el mínimo local; dónde falla; costo de entrenamiento vs. cero entrenamiento del clásico; limitaciones (obstáculos estáticos, un vehículo, simulación) | Tus resultados |
| **VII. Conclusiones y trabajo futuro** | 1 párrafo | Resumen + siguiente paso: seguimiento de waypoints, obstáculos dinámicos, comparación con PPO/SAC, pasar a un vehículo real con ROS 2 (caps. 11–12) | |

### Figuras y tablas sugeridas

1. **Fig. 1:** diagrama del sistema (LiDAR → 5 sectores → red / campos potenciales → acción).
2. **Fig. 2:** los cuatro escenarios vistos desde arriba.
3. **Tabla I:** parámetros del AG y de la aptitud.
4. **Fig. 3:** curva de aprendizaje (media ± desviación entre semillas).
5. **Tabla II:** resultados por escenario y método con prueba de Fisher.
6. **Fig. 4:** trayectorias de los dos métodos en la `trampa_u`.

### Frases que los revisores buscan

- *Cómo se aseguró una comparación justa:* misma observación, mismo vehículo, mismas semillas.
- *Cómo se calibró la línea base:* solo en escenarios fáciles, valores reportados.
- *Generalización:* escenario y punto de salida no vistos en el entrenamiento.
- *Reproducibilidad:* código abierto y configuración completa (enlace a este repositorio).

---

## 🛠️ Paso a paso

### Paso 1 · Estado del arte

Busca en Google Scholar, IEEE Xplore y arXiv, por ejemplo:

- `"potential field" "local minima" obstacle avoidance`
- `neuroevolution obstacle avoidance LiDAR`
- `evolutionary neural network collision avoidance vehicle`
- `CARLA simulator reinforcement learning obstacle avoidance`

Lee 5 a 8 artículos y anota para cada uno: método, sensor, simulador, métrica, resultado.
Esa tabla se vuelve la sección II.

Cita siempre el artículo original de CARLA:

```bibtex
@inproceedings{Dosovitskiy17,
  title     = {{CARLA}: {An} Open Urban Driving Simulator},
  author    = {Alexey Dosovitskiy and German Ros and Felipe Codevilla and Antonio Lopez and Vladlen Koltun},
  booktitle = {Proceedings of the 1st Annual Conference on Robot Learning},
  pages     = {1--16},
  year      = {2017}
}
```

### Paso 2 · Plantilla

Usa la plantilla de IEEE para congresos (*IEEE Conference Template*, en LaTeX u Overleaf).
Revisa en la página del congreso si piden otro formato o límite de páginas.

### Paso 3 · Escribe en este orden

1. Método y configuración experimental (ya los tienes definidos).
2. Resultados (tablas y figuras primero, luego el texto que las describe).
3. Discusión y conclusiones.
4. Introducción y trabajo relacionado.
5. Resumen y título, al final.

### Paso 4 · ¿Dónde publicar rápido?

Para un primer artículo con pocos meses, conviene un **congreso con memorias indexadas**
(por ejemplo en IEEE Xplore) antes que una revista: la revisión es de semanas, no de meses.
Busca congresos de robótica, control, computación o inteligencia artificial con fecha límite
cercana (los congresos latinoamericanos suelen tener revisiones más cortas) y revisa:

- [ ] Fecha límite y fecha de notificación.
- [ ] Si las memorias quedan indexadas (IEEE Xplore, Scopus).
- [ ] Formato y número de páginas.
- [ ] Costo de inscripción y si exigen presentar en persona.

### Paso 5 · Antes de enviar

- [ ] Todas las figuras se leen en blanco y negro y con letra ≥ 8 pt.
- [ ] Cada número del resumen coincide con la tabla.
- [ ] El repositorio está público y el enlace funciona.
- [ ] Alguien de tu grupo lo leyó completo.

---

## 🏆 Checklist final del proyecto

- [ ] Entorno, línea base y escenarios funcionando (caps. 17–19).
- [ ] Entrenamientos con 3–5 semillas (cap. 20).
- [ ] Tabla, prueba estadística, figuras y videos (cap. 21).
- [ ] Artículo escrito y enviado (cap. 22).

**Siguiente proyecto:** seguimiento de waypoints con neuroevolución contra Pure Pursuit
(la base está en `python/06_waypoints.py`, capítulo 8).

[⬅️ Anterior](21_proyecto_experimentos.md) · [🏠 Inicio](../README.md)
