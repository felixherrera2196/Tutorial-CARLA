# 2. Entorno base (`src/carla_env.py`)

Toda la interacción con CARLA pasa por una sola clase, `CarlaEnv`. La usan los dos
métodos que vamos a comparar, así reciben exactamente la misma información.

## 2.1 Qué hace

| Método | Función |
|---|---|
| `CarlaEnv(EnvConfig(...))` | Se conecta, activa el modo síncrono y (opcional) el modo sin render |
| `reset(escenario)` | Crea el vehículo, el LiDAR, el sensor de colisión y los obstáculos |
| `step((acel, volante))` | Aplica la acción, avanza un paso y devuelve `obs, done, info` |
| `close()` | Destruye los actores y regresa la configuración original del mundo |

### Modo síncrono

Con `synchronous_mode = True` el simulador **solo avanza cuando el código llama `tick()`**.
Cada paso equivale a `fixed_delta = 0.05 s` (20 Hz) de tiempo simulado, sin importar lo
rápido o lento que vaya tu computadora. Eso hace que los experimentos sean reproducibles
y que el entrenamiento corra tan rápido como permita la GPU.

## 2.2 Observación

```python
obs = {
    "sectors": [s0, s1, s2, s3, s4],  # distancia mínima por sector, normalizada [0, 1]
    "goal_angle": ...,                # ángulo hacia la meta, normalizado [-1, 1]
    "goal_distance": ...,             # metros a la meta
    "speed": ...,                     # m/s
}
```

**Sectores del LiDAR.** El frente del auto (180°) se divide en 5 sectores de 36°,
ordenados de izquierda a derecha. Para cada sector se toma el punto más cercano.
Es más robusto que leer 5 rayos sueltos, porque un obstáculo delgado que cae entre
dos rayos sigue apareciendo en su sector.

```
        s1   s2   s3
    s0    \   |   /    s4
       ----\  |  /----
            [AUTO]
```

Antes de calcular los sectores se eliminan:
- los puntos del suelo (los que quedan a menos de 30 cm del piso),
- los puntos que caen sobre el propio vehículo,
- los puntos de atrás del auto.

**Convención de signos.** CARLA usa los ejes de Unreal: `x` adelante, `y` a la derecha.
Por eso en todo el proyecto **positivo = derecha**, tanto en ángulos como en el volante.

**Meta.** Es un punto `goal_distance` metros (80 por defecto) adelante de la salida.
Se le da a ambos métodos para que la tarea sea "llegar evitando obstáculos". Si quieres
replicar tu tesis (red solo con los 5 sectores), simplemente no uses `goal_angle` en la
red, pero entonces dale lo mismo al método clásico.

## 2.3 Acción

`(acel, volante)`, ambos en `[-1, 1]`:
- `acel > 0` → acelerador, `acel < 0` → freno (nunca los dos a la vez).
- `volante > 0` → derecha.

Esto encaja directo con una red con salida `tanh`.

## 2.4 Fin del episodio e `info`

El episodio termina cuando pasa cualquiera de estas cosas:

| Bandera | Condición |
|---|---|
| `success` | Avanzó `goal_distance` metros hacia la meta |
| `collision` | El sensor de colisión detectó un choque |
| `stuck` | En 4 s no se movió ni 1 m |
| `timeout` | Pasaron 40 s simulados |

`info` también trae `progress` (avance hacia la meta), `lateral_offset`,
`path_length` (distancia recorrida real), `speed` y `time`.
Con esto puedes armar la función de aptitud y las métricas del artículo.
El entorno **no** calcula recompensa a propósito: la aptitud la defines tú en el
experimento.

## 2.5 Elegir dónde salir

Los obstáculos se colocan "hacia adelante" del punto de salida, así que necesitas una
calle recta y larga. Con el servidor corriendo:

```bash
python src/buscar_spawn_recto.py --distance 80
```

Anota el número de algún `spawn` de la lista y úsalo con `--spawn`.

## 2.6 Medir la velocidad de la simulación

```bash
python src/check_speed.py --spawn 12
python src/check_speed.py --spawn 12 --no-render
```

El **factor de tiempo real** te dice cuántas veces más rápido que la realidad corre la
simulación. Ejemplo para planear: un episodio de 40 s simulados con factor 4x tarda
10 s reales; una población de 30 individuos son 5 minutos por generación.

> El LiDAR de tipo `ray_cast` no depende del render, así que el modo `--no-render`
> no debería afectarlo. Confírmalo comparando los sectores que imprime `check_speed.py`
> con y sin render.

Siguiente: [3. Campos potenciales](03-campos-potenciales.md)
