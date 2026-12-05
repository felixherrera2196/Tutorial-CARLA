# 15. Aprende · Campos potenciales desde cero

[⬅️ Anterior](14_proyecto_planteamiento.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 16. Aprende algoritmos evolutivos](16_aprende_evolutivos.md)

---

## 🎯 Objetivo

Aprender el método clásico que vas a usar como **línea base** del artículo, desde la idea
hasta el controlador que corre en CARLA:

- [ ] Entender la **atracción** hacia la meta y la **repulsión** de los obstáculos.
- [ ] Hacer que un robot punto llegue a la meta esquivando obstáculos.
- [ ] Ver con tus propios ojos sus **tres fallas clásicas** (la motivación de tu artículo).
- [ ] Pasar del robot punto a un **auto con 5 sectores de LiDAR**, exactamente como en el proyecto.
- [ ] **Calibrarlo** de forma justa y reportable.

> 💻 **No necesitas CARLA en este capítulo.** Todos los ejercicios corren con Python, NumPy y
> matplotlib en segundos. Están en `proyecto/aprende/campos_potenciales/`.

```bash
cd Tutorial-CARLA
source ~/carla_venv/bin/activate
pip install -r proyecto/requirements.txt      # numpy, matplotlib, scipy
```

Cada ejercicio imprime resultados en la terminal, abre una ventana con la figura y la guarda
en `proyecto/aprende/figuras/`.

---

## 🧠 La idea en una imagen

Imagina el mapa como un **terreno con relieve**:

- La **meta** está en el fondo de un valle: todo "rueda" hacia ella.
- Cada **obstáculo** es una montaña: nada puede subirla.
- El robot es una **canica** que siempre rueda cuesta abajo.

Matemáticamente, el relieve es el **potencial** $U(q)$ y la canica sigue la **fuerza**
$F = -\nabla U$ (la dirección en que el potencial baja más rápido):

$$
U(q) = U_{att}(q) + \sum_i U_{rep,i}(q) \qquad\Rightarrow\qquad F(q) = F_{att}(q) + \sum_i F_{rep,i}(q)
$$

Es un método **reactivo**: no planea una ruta completa, solo decide en cada instante con lo
que ve. Es rapidísimo, no necesita mapa ni entrenamiento, y por eso es una línea base muy
usada (Khatib, 1986).

---

## 🛠️ Paso a paso

### Ejercicio CP1 · La atracción

```bash
python proyecto/aprende/campos_potenciales/cp01_atraccion.py
```

<p align="center"><img src="img/aprende/cp01_atraccion.png" alt="Campo de atracción cuadrático y cónico" width="90%"></p>

Hay dos formas comunes:

| Forma | Potencial | Fuerza | Comportamiento |
|---|---|---|---|
| Cuadrática | $U = \frac{1}{2}k\,d^2$ | $F = -k\,(q - q_{meta})$ | Más fuerte lejos de la meta; puede "aplastar" a la repulsión |
| **Cónica** | $U = k\,d$ | $F = -k\,\dfrac{q - q_{meta}}{d}$ | **Magnitud constante** $k$: solo indica la dirección |

En la terminal verás que en el punto `(2, 3)` la cuadrática vale **7.81** y la cónica **1.0**.

> 🤔 **¿Por qué el proyecto usa la cónica?** Porque con magnitud constante la atracción
> nunca crece tanto como para ignorar a un obstáculo cercano, y el parámetro `k_att` es
> fácil de interpretar.

### Ejercicio CP2 · La repulsión

```bash
python proyecto/aprende/campos_potenciales/cp02_repulsion.py
```

<p align="center"><img src="img/aprende/cp02_repulsion.png" alt="Repulsión de un obstáculo" width="90%"></p>

$$
U_{rep} = \begin{cases} \frac{1}{2}\eta\left(\frac{1}{\rho} - \frac{1}{\rho_0}\right)^2 & \rho < \rho_0 \\ 0 & \rho \ge \rho_0 \end{cases}
\qquad
|F_{rep}| = \eta\left(\frac{1}{\rho} - \frac{1}{\rho_0}\right)\frac{1}{\rho^2}
$$

- $\rho$: distancia al obstáculo. $\rho_0$: **radio de influencia** (más lejos, no empuja).
- $\eta$: qué tan fuerte empuja.

Fíjate en la tabla de la terminal: a 2 m la fuerza es **0.042**, a 1 m **0.667** y a 0.5 m
**6.667**. Al acercarse crece muy rápido: por eso el robot casi nunca toca un obstáculo... si
la fuerza le alcanza para darse la vuelta a tiempo.

### Ejercicio CP3 · Todo junto: el robot punto

```bash
python proyecto/aprende/campos_potenciales/cp03_robot_punto.py
```

<p align="center"><img src="img/aprende/cp03_robot_punto.png" alt="Robot punto rodando cuesta abajo hacia la meta" width="55%"></p>

El robot da pasos pequeños en la dirección de la fuerza total:

```python
f = fuerza_total(q)
q = q + 0.05 * f / np.linalg.norm(f)     # paso de 5 cm en la dirección de la fuerza
```

El color es el potencial: amarillo = alto (obstáculos), morado = bajo (meta). El camino es
literalmente "cuesta abajo".

Prueba cambiar los parámetros desde la línea de comandos:

```bash
python proyecto/aprende/campos_potenciales/cp03_robot_punto.py --eta 8          # repulsión fuerte
python proyecto/aprende/campos_potenciales/cp03_robot_punto.py --rho0 0.8       # influencia corta
```

### Ejercicio CP4 · Las tres fallas clásicas

```bash
python proyecto/aprende/campos_potenciales/cp04_problemas.py
```

<p align="center"><img src="img/aprende/cp04_problemas.png" alt="Fallas de los campos potenciales" width="100%"></p>

| Falla | Qué pasa | Escenario del proyecto |
|---|---|---|
| **a) Mínimo local** | Dentro de la U, la atracción hacia adelante y la repulsión de la pared se **cancelan**: fuerza cero, el robot se queda quieto | `trampa_u` |
| **b) Pasillo estrecho** | La repulsión de las dos paredes es mayor que la atracción: **no puede entrar** (y si un auto logra entrar, suele **oscilar** de pared a pared) | `pasillo` |
| **c) Obstáculo justo enfrente** | Todo es simétrico: la repulsión apunta exactamente hacia atrás y no hay nada que decida si esquivar por la izquierda o la derecha | (lo evitamos en los escenarios) |

> 💡 **Esta es la motivación de tu artículo.** El robot no "sabe" que tiene que retroceder o
> rodear: solo sigue la pendiente local. Una red neuronal entrenada puede aprender
> comportamientos que no son "cuesta abajo", como desviarse antes de entrar a la trampa.

### Ejercicio CP5 · Del robot punto al auto con LiDAR

```bash
python proyecto/aprende/campos_potenciales/cp05_del_punto_al_auto.py
```

<p align="center"><img src="img/aprende/cp05_del_punto_al_auto.png" alt="Campos potenciales con un auto y 5 sectores" width="100%"></p>

Dos diferencias con CP3 que hacen el problema más realista (y son las del proyecto):

1. **No conoce los obstáculos:** solo ve **5 sectores** del LiDAR (la distancia mínima en
   cada uno). Cada sector se trata como un obstáculo en la dirección de su centro.
2. **Es un auto:** no puede moverse de lado. La fuerza total se convierte en un ángulo, y el
   ángulo en volante; la velocidad baja si el frente está ocupado.

```python
# potential_fields.py (resumido)
fuerza = k_att * [cos(φ_meta), sin(φ_meta)]
for θ, d in zip(centros_de_sectores, sectores):
    if d < influence:
        fuerza -= k_rep * (1/d - 1/influence) / d**2 * [cos θ, sin θ]
volante = clip(steer_gain * atan2(fuerza_y, fuerza_x) / 90°, -1, 1)
```

Corre en el **mundo 2D de juguete** (`proyecto/src/mundo_juguete.py`): un modelo de bicicleta
con banquetas a ±8 m, los mismos escenarios y la misma función de sectores que en CARLA.
Resultado: llega en `abierto` y `disperso`, pero **choca** en `pasillo` (se desvía para no
entrar y pega con la banqueta) y en la `trampa_u` (entra y no logra salir).

> ⚠️ El mundo de juguete sirve para **aprender y depurar**, no para el artículo: la física,
> los obstáculos y el LiDAR de CARLA son mucho más realistas. Los resultados del artículo
> salen de CARLA (capítulo 21).

### Ejercicio CP6 · Calibrar de forma justa

```bash
python proyecto/aprende/campos_potenciales/cp06_calibrar.py
```

<p align="center"><img src="img/aprende/cp06_calibrar.png" alt="Calibración de k_rep e influence" width="55%"></p>

Prueba una rejilla de `k_rep` × `influence` **solo en los escenarios fáciles** (`abierto` y
`disperso`, con 5 variaciones de obstáculos cada uno) y elige la mejor combinación.

- Con `influence` muy chico (0.08 = 2.4 m) el auto ve los obstáculos demasiado tarde y choca.
- De 0.35 en adelante casi todas las combinaciones logran el 90 %: el método es poco sensible
  a `k_rep` en este rango. Los valores por defecto del proyecto (`k_rep = 0.05`,
  `influence = 0.35`) están en esa zona.

> ⚠️ **Regla de oro:** nunca calibres mirando `pasillo` ni `trampa_u`. Si ajustas la línea
> base para que pase la prueba, ya no mides el método, mides tu ajuste. En el artículo
> escribe: *"los parámetros se seleccionaron por búsqueda en rejilla en los escenarios
> abierto y disperso"* y pon la figura o la tabla.

---

## 🧪 Retos

- ⭐ En CP1, cambia la meta a `(2, 8)` y el robot a `(9, 1)`. ¿Cambia la magnitud de la fuerza cónica?
- ⭐ En CP3, ¿cuál es el valor más chico de `--rho0` con el que el robot todavía llega sin tocar ningún obstáculo?
- ⭐⭐ En CP4, prueba la trampa en U con `ETA = 0.3`. ¿Sale de la trampa? ¿Por qué no basta con cambiar parámetros?
- ⭐⭐ En CP4 (c), mueve el obstáculo a `(5.0, 5.1)`. ¿Ahora sí lo esquiva? ¿Por qué un desplazamiento tan pequeño cambia todo?
- ⭐⭐⭐ En CP5, agrega a `SCENARIOS` (en `proyecto/src/scenarios.py`) un escenario `zigzag` y
  observa cómo se comporta el controlador.
- ⭐⭐⭐ Implementa una **mejora conocida**: si el auto lleva 2 segundos casi sin avanzar,
  suma una fuerza aleatoria (*random walk*) para escapar del mínimo local. ¿Resuelve la
  `trampa_u`? (Esto sería otra línea base para comparar en el artículo).

<details>
<summary>💡 Pistas</summary>

- CP1: la fuerza cónica siempre mide `k_att`, sin importar la distancia.
- CP4 (a): con menos repulsión el robot entra más a la U (se detiene en x ≈ 3.9 en vez de
  3.5), pero sigue atorado: el potencial dentro de la U no tiene salida "cuesta abajo".
- CP4 (c): rompe la simetría; la repulsión ya tiene una componente lateral.
</details>

---

## ✅ Listo para continuar cuando

- Puedes dibujar en un papel la atracción, la repulsión y la fuerza total para un caso sencillo.
- Puedes explicar con tus palabras por qué falla en la trampa en U.
- Corriste CP5 y CP6, y entiendes cómo se pasa del robot punto al auto con 5 sectores.

[⬅️ Anterior](14_proyecto_planteamiento.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 16. Aprende algoritmos evolutivos](16_aprende_evolutivos.md)
