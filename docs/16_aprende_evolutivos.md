# 16. Aprende · Algoritmos evolutivos y neuroevolución desde cero

[⬅️ Anterior](15_aprende_campos_potenciales.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 17. Entorno base](17_proyecto_entorno.md)

---

## 🎯 Objetivo

- [ ] Escribir un algoritmo genético desde cero y entender cada paso.
- [ ] Entender los operadores: **selección, cruce, mutación y elitismo**.
- [ ] Saber qué pasa al cambiar sus parámetros (y por qué se usan varias semillas).
- [ ] Entender cómo un vector de números (**genoma**) se convierte en una **red neuronal que maneja**.
- [ ] Entrenar una red que esquiva obstáculos en el mundo 2D: **tu artículo en miniatura**.
- [ ] Aprender a diseñar la **función de aptitud** sin que el algoritmo "haga trampa".

> 💻 **No necesitas CARLA en este capítulo.** Los ejercicios están en
> `proyecto/aprende/evolutivos/` y tardan de segundos a un minuto.

---

## 🧠 La idea: evolución en la computadora

Un **algoritmo genético** (AG) imita la selección natural para buscar buenas soluciones sin
necesidad de derivadas ni de saber cómo es el problema por dentro:

```mermaid
flowchart LR
    A[Población al azar] --> B[Evaluar la aptitud<br/>de cada individuo]
    B --> C[Seleccionar padres<br/>los mejores tienen más probabilidad]
    C --> D[Cruzar<br/>mezclar dos padres]
    D --> E[Mutar<br/>pequeños cambios al azar]
    E --> F[Nueva generación<br/>+ élite intacta]
    F --> B
```

| Biología | Algoritmo genético | En tu proyecto |
|---|---|---|
| Individuo | Una solución candidata | Una red neuronal |
| Genes / genoma | Los números que describen la solución | Los 74 pesos de la red |
| Aptitud (*fitness*) | Qué tan buena es la solución | Qué tan bien maneja (avanza, llega, no choca) |
| Generación | Una iteración del algoritmo | Evaluar 30 redes en CARLA |

> 🤔 **¿Por qué un AG y no descenso por gradiente?** Porque la aptitud de manejar (llegar
> o chocar) no es una función derivable de los pesos: viene de una simulación. Al AG solo le
> importa **comparar** qué individuo es mejor.

---

## 🛠️ Paso a paso

### Ejercicio EV1 · Tu primer AG en 30 líneas

```bash
python proyecto/aprende/evolutivos/ev01_primer_ag.py
```

Buscamos la $x \in [-1, 2]$ que maximiza $f(x) = x\,\sin(10\pi x) + 1$, una función con
muchos picos. El máximo global está en $x \approx 1.85$.

<p align="center"><img src="img/aprende/ev01_primer_ag.png" alt="Primer algoritmo genético" width="100%"></p>

Todo el algoritmo, sin librerías especiales:

```python
pob = rng.uniform(-1, 2, 20)                       # 1) población inicial al azar
for g in range(30):
    apt = f(pob)                                   # 2) evaluar
    nueva = [pob[np.argmax(apt)]]                  # 3) elitismo: el mejor pasa tal cual
    while len(nueva) < 20:
        a = torneo(pob, apt); b = torneo(pob, apt) # 4) selección por torneo
        w = rng.random(); hijo = w*a + (1-w)*b     # 5) cruce aritmético
        hijo += rng.normal(0, 0.1)                 # 6) mutación gaussiana
        nueva.append(hijo)
    pob = np.array(nueva)
```

En la generación 0 los individuos están por todos lados; para la 5 ya se agrupan en los
picos altos de la derecha, y para la 30 están en el más alto. La curva roja (el mejor) nunca
baja gracias al **elitismo**.

Prueba con una población diminuta:

```bash
python proyecto/aprende/evolutivos/ev01_primer_ag.py --poblacion 4 --semilla 0
```

Con solo 4 individuos se queda en el pico de $x \approx -0.85$ ($f = 1.85$), muy lejos del
máximo global: no hubo suficiente diversidad para descubrir los picos de la derecha.

### Ejercicio EV2 · Los operadores, uno por uno

```bash
python proyecto/aprende/evolutivos/ev02_operadores.py
```

<p align="center"><img src="img/aprende/ev02_operadores.png" alt="Operadores del AG" width="100%"></p>

Usa la clase `AlgoritmoGenetico` del proyecto (`proyecto/src/neuroevolucion.py`):

| Operador | Cómo funciona en el proyecto | Para qué |
|---|---|---|
| **Torneo** (k = 3) | Toma 3 individuos al azar; gana el de mayor aptitud | Los buenos se reproducen más, pero los medianos también tienen oportunidad → **diversidad** |
| **Cruce uniforme** | Cada gen del hijo viene de un padre o del otro (50 %) | Combinar "buenas partes" de dos soluciones |
| **Mutación gaussiana** | Cada gen, con probabilidad 0.15, recibe un cambio $\mathcal{N}(0, \sigma)$ | **Explorar**: probar cosas nuevas |
| **Elitismo** (2) | Los 2 mejores pasan sin cambios | No perder nunca la mejor solución encontrada |
| **σ decreciente** | $\sigma \leftarrow 0.98\,\sigma$ cada generación (de 0.3 a 0.02) | Al inicio explorar mucho, al final **afinar** |

### Ejercicio EV3 · Un problema con muchas trampas

```bash
python proyecto/aprende/evolutivos/ev03_rastrigin.py
```

La función de **Rastrigin** tiene un mínimo global en $(0, 0)$ rodeado de cientos de mínimos
locales: como una función de aptitud real, llena de soluciones "más o menos buenas".

<p align="center"><img src="img/aprende/ev03a_rastrigin_poblacion.png" alt="Población en Rastrigin" width="100%"></p>

La parte B compara parámetros, corriendo **20 semillas** de cada variante:

<p align="center"><img src="img/aprende/ev03b_rastrigin_parametros.png" alt="Comparación de parámetros" width="100%"></p>

| Variante | Llegó al óptimo global | Lección |
|---|---|---|
| Base (población 40, σ = 0.5) | 60 % de las semillas | Funciona... pero no siempre |
| σ muy chico (0.05) | 15 % | Explora poco: se queda en el primer mínimo local que encuentra (**convergencia prematura**) |
| Población chica (10) | 5 % | Muy poca diversidad |

> 💡 **La lección más importante para tu artículo:** con la **misma** configuración, una
> semilla llega al óptimo y otra no. Por eso un resultado con una sola semilla no demuestra
> nada, y en el artículo se entrena con **3 a 5 semillas** y se reporta media ± desviación.

### Ejercicio EV4 · La red neuronal: del genoma a la decisión

```bash
python proyecto/aprende/evolutivos/ev04_red_neuronal.py
```

**1) Una pasada hacia adelante a mano.** Red mini de 2 → 2 → 1 con entrada
`x = [0.8, 0.2]` (izquierda libre, derecha cerca):

```text
capa oculta: z = x·W1 + b1 = [ 0.6 -0.6]  ->  tanh(z) = [ 0.54 -0.54]
salida:      z = h·W2 + b2 = [-1.07]      ->  tanh(z) = [-0.79]   (volante < 0 = izquierda ✔)
```

Cada capa hace lo mismo: **multiplicar por los pesos, sumar el sesgo y aplicar `tanh`**.
La `tanh` deja todo entre -1 y 1, justo el rango del acelerador y del volante.

**2) Del genoma a los pesos.** La red del proyecto `(6, 8, 2)`:

```
 6 entradas (5 sectores + ángulo a la meta)
   └─ W1: 6×8 = 48 pesos + 8 sesgos
 8 neuronas ocultas
   └─ W2: 8×2 = 16 pesos + 2 sesgos
 2 salidas (acel/freno, volante)                        total: 74 genes
```

El genoma es un vector de 74 números; `RedNeuronal.set_genoma()` lo corta en pedazos y les
da forma de matrices. **El AG no sabe que es una red**: solo busca 74 números.

**3) Cada genoma es un comportamiento.**

<p align="center"><img src="img/aprende/ev04_red_neuronal.png" alt="Comportamiento de distintas redes" width="100%"></p>

Cada panel muestra el volante que da una red según qué tan cerca hay algo adelante a la
izquierda (eje x) y adelante a la derecha (eje y). Las tres redes al azar hacen cosas sin
sentido (siempre a la derecha, siempre a la izquierda...). La cuarta tiene pesos puestos a
mano para que "si hay algo a la derecha, gire a la izquierda" (un **vehículo de
Braitenberg**). La neuroevolución busca, entre todos los genomas posibles, uno que maneje bien.

### Ejercicio EV5 · Neuroevolución completa: tu artículo en miniatura

```bash
python proyecto/aprende/evolutivos/ev05_neuroevolucion_2d.py
```

Junta todo en el mundo 2D (el mismo del capítulo 15) y con el **mismo código del proyecto**:

| Pieza | Valor |
|---|---|
| Red | 6 → 8 → 2 (74 genes) |
| AG | población 30, 60 generaciones, torneo 3, élite 2 |
| Entrenamiento | `abierto`, `disperso`, `pasillo`, con 2 variaciones de obstáculos nuevas cada generación |
| Selección final | el mejor de la última población en 5 variaciones nunca usadas (**validación**) |
| Prueba | los 4 escenarios exactos, **incluida la `trampa_u` que nunca vio** |

<p align="center"><img src="img/aprende/ev05a_curva.png" alt="Curva de aprendizaje" width="60%"></p>

La aptitud del mejor sube rápido y se estabiliza cerca de 214 (llegar a la meta en los tres
escenarios). La caída en la generación 16 no es un error: los obstáculos cambian en cada
generación, así que la misma red puede sacar menos en un caso más difícil. La media de la
población sigue subiendo: cada vez más redes manejan bien.

<p align="center"><img src="img/aprende/ev05b_red_vs_cp.png" alt="Red evolucionada contra campos potenciales" width="100%"></p>

La red (azul) aprendió una estrategia que no es "cuesta abajo": **irse hacia un lado de la
calle desde el inicio** y avanzar por ahí. Con eso pasa el `pasillo` y también la
`trampa_u`, que nunca vio. Los campos potenciales (rojo) chocan en ambos.

Pero ojo, en nuestras pruebas con 3 semillas:

| Semilla | abierto | disperso | pasillo | trampa_u (no vista) |
|---|---|---|---|---|
| 0 | ✅ | ✅ | ✅ | ❌ choque |
| 1 | ✅ | ✅ | ✅ | ✅ |
| 2 | ✅ | ✅ | ✅ | ❌ choque |

En los escenarios de entrenamiento siempre aprende; generalizar a la trampa depende de la
semilla. Eso es exactamente lo que el artículo tiene que medir **en CARLA** y reportar con
honestidad (por ejemplo: "la red resolvió la trampa en X de 5 entrenamientos").

```bash
python proyecto/aprende/evolutivos/ev05_neuroevolucion_2d.py --semilla 0
python proyecto/aprende/evolutivos/ev05_neuroevolucion_2d.py --semilla 2
```

### Ejercicio EV6 · La aptitud "tramposa"

```bash
python proyecto/aprende/evolutivos/ev06_aptitud_tramposa.py
```

<p align="center"><img src="img/aprende/ev06_aptitud_tramposa.png" alt="Aptitud mal diseñada" width="70%"></p>

Misma red, mismo AG, misma semilla; solo cambia la aptitud:

- **A) "tiempo sin chocar":** suena razonable, pero la forma más fácil de no chocar es
  **casi no moverse**. El AG encuentra redes que avanzan 10 m y se detienen.
- **B) la aptitud del proyecto** (avance hacia la meta + premio por llegar − castigos por
  choque, atasco y lentitud): llega a la meta.

> 💡 **El AG optimiza exactamente lo que le pides, no lo que quisiste decir.** Esto es lo
> que en tu tesis resolviste agregando castigos por no moverse y por ir lento. En el artículo
> justifica cada término de la aptitud (capítulo 20).

---

## 🧪 Retos

- ⭐ En EV1, cambia `--sigma` a 0.01 y a 1.0. ¿Qué pasa con la curva del mejor?
- ⭐ En EV4, calcula a mano la salida de la red mini con `x = [0.2, 0.8]`. ¿Hacia dónde gira?
- ⭐⭐ En EV3, agrega una variante **sin elitismo** (`elite=0`). ¿La curva del mejor sigue siendo siempre decreciente?
- ⭐⭐ En EV5, entrena **sin** el ángulo a la meta (red de 5 entradas, como en tu tesis):
  cambia `RedNeuronal((6, 8, 2))` por `RedNeuronal((5, 8, 2), usar_meta=False)`. ¿Sigue llegando?
- ⭐⭐⭐ En EV5, agrega la `trampa_u` al entrenamiento. ¿Ahora la resuelve con las 3 semillas?
  ¿Por qué en el artículo conviene dejarla fuera?
- ⭐⭐⭐ En EV6, diseña tu propia aptitud "tramposa" distinta (por ejemplo, solo velocidad
  promedio) y describe qué comportamiento degenerado encuentra el AG.

<details>
<summary>💡 Pistas</summary>

- EV1: con σ muy chico el AG casi no explora y depende de dónde empezó; con σ muy grande
  salta tanto que le cuesta afinar.
- EV4: es el caso simétrico: el volante cambia de signo.
- EV3 sin elitismo: el mejor de cada generación puede perderse y la curva puede subir.
- EV5 con trampa en el entrenamiento: probablemente sí, pero entonces ya no demuestra
  **generalización**, que es una de tus hipótesis (H3, capítulo 14).
</details>

---

## ✅ Listo para continuar cuando

- Puedes explicar cada paso del AG y qué hace cada operador.
- Sabes por qué hacen falta varias semillas.
- Entiendes que el genoma son los pesos de la red y cómo la red decide.
- EV5 entrenó una red que llega a la meta en los escenarios de entrenamiento.

Ahora sí: a llevar todo esto a CARLA. 🚗

[⬅️ Anterior](15_aprende_campos_potenciales.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 17. Entorno base](17_proyecto_entorno.md)
