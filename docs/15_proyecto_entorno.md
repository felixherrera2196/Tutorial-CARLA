# 15. Proyecto · Entorno base (`carla_env.py`)

[⬅️ Anterior](14_proyecto_planteamiento.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 16. Campos potenciales](16_proyecto_campos_potenciales.md)

---

## 🎯 Objetivo

- [ ] Entender la clase `CarlaEnv`: qué observa el agente, qué acciones tiene y cuándo termina un episodio.
- [ ] Elegir el punto de salida (una calle recta).
- [ ] Medir la velocidad de simulación del entorno.

Todo lo que aprendiste en los capítulos 5 a 7 (actores, sensores, modo síncrono, control)
queda empaquetado en una sola clase. La usan los dos métodos, así **reciben exactamente la
misma información**.

---

## 🧠 La clase `CarlaEnv`

| Método | Función |
|---|---|
| `CarlaEnv(EnvConfig(...))` | Se conecta, activa el modo síncrono y (opcional) el modo sin render |
| `reset(escenario, seed=None, spawn_index=None)` | Crea vehículo, LiDAR, sensor de colisión y obstáculos |
| `step((acel, volante))` | Aplica la acción, avanza un paso y devuelve `obs, done, info` |
| `close()` | Destruye los actores y regresa la configuración original del mundo |

```python
env = CarlaEnv(EnvConfig(spawn_index=12, no_rendering=True))
obs = env.reset("disperso")
done = False
while not done:
    obs, done, info = env.step((0.5, 0.0))     # (acelerador/freno, volante)
env.close()
```

### Observación

```python
obs = {
    "sectors": [s0, s1, s2, s3, s4],  # distancia mínima por sector, normalizada [0, 1], izq -> der
    "goal_angle": ...,                # ángulo hacia la meta, normalizado [-1, 1], + = derecha
    "goal_distance": ...,             # metros a la meta
    "speed": ...,                     # m/s
}
```

- **Sectores:** el frente (180°) se divide en 5 sectores de 36°. Antes se quitan el suelo,
  el propio vehículo y lo que está detrás (capítulo 6).
- **Meta:** un punto 80 m adelante del punto de salida. Se le da a los dos métodos, así la
  tarea es "llegar evitando obstáculos". Si quieres replicar tu tesis (red solo con los
  sectores) usa `--sin-meta` al entrenar; el método clásico necesita la meta para su fuerza
  de atracción.

### Acción

`(acel, volante)`, ambos en `[-1, 1]`: `acel > 0` acelera, `acel < 0` frena; `volante > 0` gira a la derecha.

### Fin del episodio (`info`)

| Bandera | Condición |
|---|---|
| `success` | Avanzó 80 m hacia la meta |
| `collision` | El sensor de colisión detectó un choque |
| `stuck` | En 4 s no se movió ni 1 m |
| `timeout` | Pasaron 40 s simulados |

Además: `progress` (avance hacia la meta), `lateral_offset`, `path_length`, `speed`, `time`.

> 💡 El entorno **no calcula recompensa** a propósito: la aptitud se define en
> `neuroevolucion.py` (capítulo 18) a partir de `info`. Así puedes cambiarla sin tocar el entorno.

### Parámetros principales (`EnvConfig`)

| Parámetro | Valor | Nota |
|---|---|---|
| `fixed_delta` | 0.05 s | 20 Hz |
| `goal_distance` | 80 m | |
| `max_seconds` | 40 s | |
| `lidar_range` | 30 m | |
| `lidar_height` | 0.8 m | Bajo, para ver obstáculos de poca altura |
| `lidar_channels` | 16 | Con `upper_fov` 2° y `lower_fov` -8° |
| `n_sectors`, `sector_fov` | 5, 180° | |

---

## 🛠️ Paso a paso

**🖥️ Terminal 1:** `bash scripts/03_lanzar_carla.sh --low`
**🖥️ Terminal 2:** `source ~/carla_venv/bin/activate && cd Tutorial-CARLA`

### Paso 1 · Elige el mapa y el punto de salida

Los obstáculos se colocan "hacia adelante" del punto de salida, así que necesitas una calle
recta y larga.

```bash
python python/01_hola_carla.py --mapa Town03_Opt      # o el mapa que prefieras
python proyecto/src/buscar_spawn_recto.py --distance 80
```

```text
spawn  12: x=   -88.6  y=    24.1  yaw=  90.0
spawn  40: x=    15.3  y=  -135.7  yaw= 180.0
...
```

Elige **dos**: uno para entrenar y otro para probar. Anótalos.

### Paso 2 · Prueba el entorno y mide la velocidad

```bash
python proyecto/src/check_speed.py --spawn 12
python proyecto/src/check_speed.py --spawn 12 --no-render
```

```text
Sectores iniciales (izq -> der): [1.0, 1.0, 1.0, 0.87, 0.42]
400 pasos en 31.0 s -> 12.9 pasos/s
Factor de tiempo real: 0.65x
```

> 🤔 **¿Por qué los sectores no son todos 1.0 en el escenario abierto?** Porque el LiDAR ve
> las cosas del mapa: postes, banquetas altas, edificios, autos estacionados. Es correcto y
> es igual para los dos métodos. Si un sector está siempre muy cerca, prueba otro punto de salida.

Anota el factor de tiempo real: con él calculas cuánto tardará el entrenamiento (capítulo 10).

---

## 🧪 Retos

- ⭐ Cambia `lidar_height` a 1.8 y repite `check_speed.py`. ¿Cambian los sectores iniciales? ¿Por qué?
- ⭐⭐ Escribe un script que corra un episodio con la acción fija `(0.5, 0.0)` en el
  escenario `disperso` e imprima `info` al final. ¿Choca? ¿A qué distancia?

---

## ✅ Listo para continuar cuando

- Tienes dos puntos de salida con calle recta (entrenamiento y prueba).
- `check_speed.py` corre y conoces tu factor de tiempo real.

[⬅️ Anterior](14_proyecto_planteamiento.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 16. Campos potenciales](16_proyecto_campos_potenciales.md)
