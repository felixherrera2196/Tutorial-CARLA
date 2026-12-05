# 7. Modo síncrono y control del vehículo

[⬅️ Anterior](06_sensores.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 8. Mapas y waypoints](08_mapas_waypoints.md)

---

## 🎯 Objetivo

- [ ] Entender la diferencia entre modo **asíncrono** y **síncrono**.
- [ ] Controlar el vehículo con acelerador, freno y volante desde código.
- [ ] Detectar choques y obtener resultados **reproducibles**.

> 💡 Este es **el capítulo más importante** para entrenar con aprendizaje por refuerzo o
> algoritmos evolutivos.

---

## 🧠 Asíncrono contra síncrono

| | Asíncrono (por defecto) | Síncrono |
|---|---|---|
| ¿Quién marca el ritmo? | El servidor, lo más rápido que puede | **Tu script**, con `world.tick()` |
| Tiempo por paso | Variable | Fijo (`fixed_delta_seconds`) |
| ¿Se pierden datos de sensores? | Puede pasar | No: esperas a cada dato |
| ¿Reproducible? | No | **Sí** |
| ¿Más rápido que tiempo real? | No | **Sí**, si tu GPU puede |

```
Asíncrono:  servidor ──tick──tick──tick──tick──►   (tu script lee "cuando puede")

Síncrono:   tu script:  tick() ─► esperar sensores ─► decidir ─► apply_control() ─► tick() ...
            servidor:   avanza 0.05 s ────────────────────────────────────────────► avanza 0.05 s
```

Activarlo:

```python
original = world.get_settings()
s = world.get_settings()
s.synchronous_mode = True
s.fixed_delta_seconds = 0.05      # 20 Hz
world.apply_settings(s)
```

> ⚠️ **Al terminar, regresa al modo asíncrono** con `world.apply_settings(original)`.
> Si tu script termina en modo síncrono, **el servidor se queda congelado** esperando un
> `tick()` que nunca llega. Si te pasa, reinicia el servidor.

> ⚠️ **`fixed_delta_seconds` ≤ 0.1.** Con pasos más grandes la física de los vehículos
> se vuelve inestable.

Si usas el Traffic Manager en modo síncrono, también hay que avisarle:
`tm.set_synchronous_mode(True)`.

### El control del vehículo

```python
carla.VehicleControl(
    throttle=0.5,   # acelerador  [0, 1]
    steer=0.0,      # volante     [-1, 1], positivo = derecha
    brake=0.0,      # freno       [0, 1]
    hand_brake=False,
    reverse=False,
)
```

Para una red neuronal con salidas `tanh` en `[-1, 1]` conviene combinar acelerador y freno
en una sola salida:

```python
acel, volante = red(entrada)          # ambos en [-1, 1]
control = carla.VehicleControl(
    throttle=max(acel, 0.0),          # positivo -> acelerar
    brake=max(-acel, 0.0),            # negativo -> frenar
    steer=volante)
```

---

## 🛠️ Paso a paso

### Paso 1 · Un guion de acciones

```bash
python python/05_control_sincrono.py
```

El auto arranca, gira a la derecha, a la izquierda y frena. Al final dice si chocó:

```text
t= 3.0s  acel=0.6 volante=+0.0 freno=0.0  ->  28.4 km/h  en (-52.31,  24.10)
t= 5.0s  acel=0.4 volante=+0.3 freno=0.0  ->  31.2 km/h  en (-37.92,  30.55)
...
Choques: ninguno
```

### Paso 2 · Comprueba que es reproducible

Córrelo **dos veces** y compara las posiciones: deben salir iguales (o casi). Esa es la
ventaja del modo síncrono.

### Paso 3 · Sin render

```bash
python python/05_control_sincrono.py --sin-render
```

Con `no_rendering_mode = True` el servidor no dibuja el mundo: la ventana se queda quieta,
pero la física, el LiDAR y la colisión siguen funcionando. Las **cámaras** no producen
imágenes en este modo.

### Paso 4 · Leer sensores en modo síncrono

El patrón correcto (lo usan todos los ejemplos con sensores):

```python
cola = queue.Queue()
lidar.listen(cola.put)

while True:
    frame = world.tick()                    # 1) avanzar un paso
    dato = cola.get(timeout=5.0)            # 2) esperar el dato de ESE paso
    accion = decidir(dato)                  # 3) decidir
    vehiculo.apply_control(accion)          # 4) actuar (se aplica en el siguiente tick)
```

---

## 🧪 Retos

- ⭐ Cambia el guion para que el auto dé una vuelta en U.
- ⭐⭐ Agrega al guion un paso con `reverse=True`.
- ⭐⭐⭐ Haz un controlador que mantenga 30 km/h usando un control proporcional
  (`acel = k * (objetivo - velocidad)`) y grafica la velocidad con matplotlib.

---

## ✅ Listo para continuar cuando

- Sabes por qué el modo síncrono es necesario para entrenar.
- Sabes restaurar el modo asíncrono al terminar.
- Controlaste el vehículo con `VehicleControl` y detectaste choques.

[⬅️ Anterior](06_sensores.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 8. Mapas y waypoints](08_mapas_waypoints.md)
