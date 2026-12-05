# 9. Tráfico, clima y grabaciones

[⬅️ Anterior](08_mapas_waypoints.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 10. Rendimiento](10_rendimiento.md)

---

## 🎯 Objetivo

- [ ] Crear tráfico reproducible con el **Traffic Manager**.
- [ ] Cambiar el **clima** desde código.
- [ ] **Grabar** una simulación y reproducirla.

---

## 🧠 Conceptos

### Traffic Manager

Es el "chofer" de todos los autos con piloto automático. Corre dentro del cliente y se
conecta en el puerto **8000**.

| Método | Qué hace |
|---|---|
| `client.get_trafficmanager(8000)` | Obtiene el Traffic Manager |
| `vehiculo.set_autopilot(True, tm.get_port())` | Le da el auto al Traffic Manager |
| `tm.set_synchronous_mode(True)` | Necesario si el mundo está en modo síncrono |
| `tm.set_random_device_seed(n)` | Tráfico reproducible |
| `tm.global_percentage_speed_difference(p)` | `p` % más lento que el límite (negativo = más rápido) |
| `tm.set_global_distance_to_leading_vehicle(m)` | Distancia al auto de adelante |
| `tm.ignore_lights_percentage(auto, p)` | Probabilidad de pasarse el rojo |
| `tm.auto_lane_change(auto, False)` | Prohibir cambios de carril |

### Comandos por lotes

Crear 50 autos uno por uno es lento. `client.apply_batch_sync` manda **todos los comandos
en un solo mensaje**:

```python
lote = [carla.command.SpawnActor(bp, tf)
        .then(carla.command.SetAutopilot(carla.command.FutureActor, True, tm.get_port()))
        for tf in puntos]
resultados = client.apply_batch_sync(lote, True)
```

### Clima

`carla.WeatherParameters` tiene presets (`ClearNoon`, `CloudyNoon`, `HardRainNoon`,
`WetSunset`, ...) o se arma a mano:

| Parámetro | Rango | Efecto |
|---|---|---|
| `cloudiness` | 0–100 | Nubes |
| `precipitation` | 0–100 | Lluvia |
| `precipitation_deposits` | 0–100 | Charcos |
| `wind_intensity` | 0–100 | Viento |
| `sun_altitude_angle` | -90–90 | Hora del día (negativo = noche) |
| `fog_density`, `fog_distance` | 0–100, m | Niebla |
| `wetness` | 0–100 | Humedad en las cámaras |

> 🤔 **¿Afecta al LiDAR?** El `ray_cast` normal no simula lluvia ni niebla: para ver ese
> efecto hay que ajustar atributos como `dropoff_general_rate` o el ruido
> (`noise_stddev`). Para el proyecto basta con saberlo y reportarlo.

### Grabador (*recorder*)

Guarda **posiciones y estados de todos los actores** (no video) en un archivo `.log` en la
carpeta del servidor. Luego se reproduce dentro del simulador y lo puedes ver desde
cualquier ángulo, incluso montar sensores nuevos sobre la reproducción.

---

## 🛠️ Paso a paso

### Paso 1 · Tráfico y clima

```bash
python python/07_trafico_y_clima.py --vehiculos 40
```

Aparecen 40 autos y el clima cambia cada 8 segundos. `Ctrl + C` destruye todo y regresa el
clima original.

### Paso 2 · Grabar

```bash
python python/08_grabar_reproducir.py grabar --segundos 20
```

Anota el **id del vehículo** que imprime.

### Paso 3 · Ver qué hay en la grabación

```bash
python python/08_grabar_reproducir.py info
```

### Paso 4 · Reproducir siguiendo al vehículo

```bash
python python/08_grabar_reproducir.py reproducir --seguir <ID>
```

> 💡 **Para el artículo:** graba los episodios más interesantes de tu red y del método
> clásico (por ejemplo, la trampa en U). Así puedes hacer videos y figuras después sin
> volver a entrenar.

---

## 🧪 Retos

- ⭐ Pon la ciudad de noche con lluvia y maneja con `manual_control.py`.
- ⭐⭐ Haz que el 30 % de los autos se pasen los semáforos en rojo.
- ⭐⭐⭐ Graba 1 minuto con tráfico denso y usa `show_recorder_collisions` para encontrar
  todos los choques.

---

## ✅ Listo para continuar cuando

- Creaste tráfico reproducible con semilla.
- Cambiaste el clima desde código.
- Grabaste y reprodujiste una simulación.

[⬅️ Anterior](08_mapas_waypoints.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 10. Rendimiento](10_rendimiento.md)
