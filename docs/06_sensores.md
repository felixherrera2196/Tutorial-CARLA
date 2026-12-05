# 6. Sensores: cámara, LiDAR y colisiones

[⬅️ Anterior](05_conceptos_primer_script.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 7. Modo síncrono y control](07_sincrono_control.md)

---

## 🎯 Objetivo

- [ ] Montar una cámara RGB en un vehículo y ver la imagen.
- [ ] Montar un LiDAR, leer la nube de puntos y dibujarla desde arriba.
- [ ] Saber qué otros sensores hay y cómo se configuran.

---

## 🧠 Cómo funcionan los sensores en CARLA

Un sensor es **un actor más**, pero se crea **pegado** (`attach_to`) a otro actor:

```python
bp = lib.find("sensor.camera.rgb")
bp.set_attribute("image_size_x", "800")            # los atributos siempre van como texto
montaje = carla.Transform(carla.Location(x=1.5, z=2.4))   # relativo al vehículo
camara = world.spawn_actor(bp, montaje, attach_to=vehiculo)
camara.listen(funcion)                             # se llama con cada dato nuevo
```

- `listen(funcion)` se ejecuta **en otro hilo**, cada vez que el sensor produce un dato.
- Lo más seguro es meter cada dato en una `queue.Queue` y procesarlo en el programa principal.

### Sensores disponibles

| Blueprint | Dato | Uso típico |
|---|---|---|
| `sensor.camera.rgb` | Imagen a color | Percepción, *end-to-end* |
| `sensor.camera.depth` | Profundidad por pixel | Distancias |
| `sensor.camera.semantic_segmentation` | Clase de cada pixel | Etiquetas perfectas |
| `sensor.lidar.ray_cast` | Nube de puntos (x, y, z, intensidad) | **Nuestro proyecto** |
| `sensor.lidar.ray_cast_semantic` | Nube de puntos con clase | Etiquetas de LiDAR |
| `sensor.other.radar` | Puntos con velocidad | ACC, detección |
| `sensor.other.gnss` | Latitud, longitud, altura | Localización |
| `sensor.other.imu` | Aceleración, giroscopio, brújula | Odometría |
| `sensor.other.collision` | Evento de choque | **Fin de episodio** |
| `sensor.other.lane_invasion` | Cruce de línea | Penalizaciones |
| `sensor.other.obstacle` | Obstáculo adelante | Frenado |

### El LiDAR por dentro

El LiDAR `ray_cast` lanza rayos que giran como un faro:

| Atributo | Qué controla | Valor del tutorial |
|---|---|---|
| `channels` | Número de rayos verticales | 16 a 32 |
| `range` | Alcance (m) | 30 |
| `upper_fov`, `lower_fov` | Ángulo del rayo más alto y más bajo (°) | 10, -30 |
| `points_per_second` | Total de puntos | 300 000 a 500 000 |
| `rotation_frequency` | Vueltas por segundo (Hz) | **= 1 / delta** |

> 💡 **`rotation_frequency` = 1 / delta del simulador.** Si el simulador avanza 0.05 s por
> paso (20 Hz), pon 20: así cada medición trae una **vuelta completa de 360°**. Si pones
> menos, cada medición solo trae un pedazo de la vuelta.

Cada punto trae `x, y, z, intensidad` en el **marco del sensor**: `x` adelante, `y` a la
derecha, `z` arriba. El suelo aparece como puntos con `z ≈ -altura_del_sensor`.

---

## 🛠️ Paso a paso

### Paso 1 · Cámara RGB

```bash
python python/03_camara_rgb.py
```

Se abre una ventana de OpenCV con la vista frontal del auto. `q` para salir.
Con `--guardar` guarda una imagen por segundo en `salida_camara/`.

Convertir la imagen a un arreglo de NumPy:

```python
arreglo = np.frombuffer(imagen.raw_data, dtype=np.uint8)
arreglo = arreglo.reshape((imagen.height, imagen.width, 4))[:, :, :3]  # BGRA -> BGR
cv2.imshow("Camara", arreglo)
```

### Paso 2 · LiDAR

```bash
python python/04_lidar.py
```

Verás la nube de puntos **desde arriba**: el auto en rojo al centro, el suelo en gris y los
obstáculos en amarillo. Arriba aparece la distancia mínima en **5 sectores frontales**.

Leer la nube de puntos:

```python
puntos = np.frombuffer(medicion.raw_data, dtype=np.float32).reshape(-1, 4)
x, y, z = puntos[:, 0], puntos[:, 1], puntos[:, 2]

obstaculos = puntos[z > -ALTURA + 0.3]   # quitar el suelo
```

Los 5 sectores (la entrada de la red neuronal en el proyecto):

```python
ang = np.degrees(np.arctan2(y, x))     # 0° = enfrente, + = derecha
dist = np.hypot(x, y)
for a0 in range(-90, 90, 36):          # sectores de 36° de -90° a +90°
    m = (ang >= a0) & (ang < a0 + 36)
    print(dist[m].min() if m.any() else RANGO)
```

```
        s1   s2   s3
    s0    \   |   /    s4
       ----\  |  /----
            [AUTO]
```

### Paso 3 · Sensor de colisión

No produce datos continuos: solo avisa cuando hay un choque. Lo usamos para terminar
episodios:

```python
bp = lib.find("sensor.other.collision")
sensor = world.spawn_actor(bp, carla.Transform(), attach_to=vehiculo)
choques = []
sensor.listen(lambda evento: choques.append(evento.other_actor.type_id))
```

Lo verás funcionando en el siguiente capítulo.

---

## 🧪 Retos

- ⭐ En `03_camara_rgb.py`, cambia el sensor por `sensor.camera.semantic_segmentation`.
  Pista: para ver colores usa `imagen.convert(carla.ColorConverter.CityScapesPalette)` antes de leer `raw_data`.
- ⭐⭐ En `04_lidar.py`, cambia el número de canales a 8 y luego a 64. ¿Cómo cambia la
  vista superior? ¿Y el número de puntos?
- ⭐⭐ Pon `rotation_frequency` a 10 en vez de 20. ¿Qué le pasa a la vista superior? ¿Por qué?
- ⭐⭐⭐ Muestra la cámara y el LiDAR **al mismo tiempo**, en dos ventanas, sincronizados
  con el mismo `frame`.

---

## ✅ Listo para continuar cuando

- Viste la imagen de la cámara y la nube del LiDAR.
- Entiendes por qué `rotation_frequency` debe ser `1 / delta`.
- Sabes qué significa cada sector de los 5.

[⬅️ Anterior](05_conceptos_primer_script.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 7. Modo síncrono y control](07_sincrono_control.md)
