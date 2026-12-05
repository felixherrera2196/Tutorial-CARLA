# 8. Mapas, waypoints y seguir una ruta

[⬅️ Anterior](07_sincrono_control.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 9. Tráfico, clima y grabaciones](09_trafico_clima_grabacion.md)

---

## 🎯 Objetivo

- [ ] Entender qué es un **waypoint** y cómo describe el mapa.
- [ ] Generar una ruta sobre un carril y dibujarla en el simulador.
- [ ] Seguir la ruta con un controlador clásico (**Pure Pursuit**).

---

## 🧠 El mapa de CARLA

Los mapas se describen con el estándar **OpenDRIVE**: calles (`road_id`), carriles
(`lane_id`) y conexiones. Sobre eso, CARLA te da **waypoints**: puntos en el centro de
un carril con su orientación.

```
  carril -1  ──●──────●──────●──────●──────►   (sentido de circulación)
                 wp     wp.next(2.0)
  carril  1  ◄─────●──────●──────●──────●──
```

| Método | Qué devuelve |
|---|---|
| `mapa.get_waypoint(location)` | El waypoint del carril más cercano a un punto |
| `wp.next(d)` | Lista de waypoints `d` metros adelante (varios en una intersección) |
| `wp.previous(d)` | Lo mismo, hacia atrás |
| `wp.get_left_waypoint()` / `get_right_waypoint()` | El carril de al lado |
| `wp.transform` | Posición y orientación |
| `wp.lane_width`, `wp.is_junction` | Ancho del carril, si está en intersección |
| `mapa.get_spawn_points()` | Lugares seguros para crear vehículos |
| `mapa.generate_waypoints(d)` | Waypoints de todo el mapa cada `d` metros |

> 💡 En CARLA 1.0 `get_left_lane`/`get_right_lane` se renombraron a
> `get_left_waypoint`/`get_right_waypoint` (los nombres viejos siguen funcionando con un aviso).

### Dibujar en el mundo

`world.debug` dibuja puntos, líneas, flechas y texto **visibles en la ventana del servidor**
(no los ven los sensores):

```python
world.debug.draw_point(loc, size=0.1, color=carla.Color(0, 255, 0), life_time=60.0)
world.debug.draw_string(loc, "hola", color=carla.Color(255, 255, 0), life_time=60.0)
```

### Pure Pursuit en una imagen

```
           ● meta (waypoint a L metros)
          /
         / α
   [AUTO]────────► dirección actual

   ángulo del volante δ = atan( 2·D·sen(α) / L )
   D = distancia entre ejes, L = lookahead
```

Elige un waypoint a `L` metros adelante y gira lo necesario para llegar a él en un arco.
Es sencillo, robusto y **muy difícil de superar** para seguir rutas: por eso es la línea
base típica en artículos.

---

## 🛠️ Paso a paso

### Paso 1 · Ruta y seguimiento

```bash
python python/06_waypoints.py
```

En la ventana del servidor aparece la ruta en verde con números cada 10 waypoints, y el
auto la sigue. En la terminal:

```text
waypoint  57/99   25.1 km/h  volante -0.04  error lateral 0.12 m
```

### Paso 2 · Cambia los parámetros

```bash
python python/06_waypoints.py --distancia 400 --velocidad 40
python python/06_waypoints.py --salida 15
```

### Paso 3 · Entiende el código

Generar la ruta:

```python
wp = mapa.get_waypoint(vehiculo.get_location())
ruta = [wp]
while len(ruta) * 2.0 < 200.0:
    wp = wp.next(2.0)[0]      # en intersecciones hay varias opciones: tomamos la primera
    ruta.append(wp)
```

El controlador está en el ciclo principal: busca el waypoint a `LOOKAHEAD` metros,
calcula `alpha` y de ahí el volante, y un PI mantiene la velocidad.

---

## 🧪 Retos

- ⭐ Cambia `LOOKAHEAD` a 3 y a 12. ¿Qué pasa en las curvas?
- ⭐⭐ En las intersecciones toma una opción **al azar** (`random.choice(wp.next(2.0))`).
- ⭐⭐ Usa `get_left_waypoint()` para que la ruta cambie de carril a la mitad.
- ⭐⭐⭐ Implementa el controlador **Stanley** y compáralo con Pure Pursuit midiendo el error
  lateral promedio.

---

## ✅ Listo para continuar cuando

- Generaste y dibujaste una ruta con waypoints.
- El auto la siguió con Pure Pursuit.

[⬅️ Anterior](07_sincrono_control.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 9. Tráfico, clima y grabaciones](09_trafico_clima_grabacion.md)
