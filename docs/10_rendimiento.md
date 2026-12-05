# 10. Rendimiento: que la simulación vaya rápido

[⬅️ Anterior](09_trafico_clima_grabacion.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 11. ROS 2 nativo](11_ros2_nativo.md)

---

## 🎯 Objetivo

- [ ] Medir cuántos pasos por segundo da tu equipo.
- [ ] Conocer las palancas para acelerar la simulación.
- [ ] Calcular cuánto tardará un entrenamiento antes de lanzarlo.

---

## 🧠 Las palancas

| Palanca | Cómo | Ganancia | Costo |
|---|---|---|---|
| Sin ventana | `-RenderOffScreen` al lanzar | Media | No ves nada |
| Calidad baja | `-quality-level=Low` | Media-alta | Se ve peor (no importa para LiDAR) |
| Sin render | `no_rendering_mode = True` | **Alta** | Las cámaras no funcionan |
| Paso más grande | `fixed_delta_seconds` 0.05 → 0.1 | Alta | Física y control menos finos |
| Menos puntos de LiDAR | `points_per_second`, `channels` | Media | Menos resolución |
| Mapa más chico | `Town01_Opt`, `Town02_Opt` y quitar capas | Media | — |
| Varias instancias | Un servidor por puerto | Lineal si alcanza la VRAM | Mucha VRAM |

### Quitar capas del mapa

En los mapas `_Opt` puedes quitar edificios, árboles, etc.:

```python
world.unload_map_layer(carla.MapLayer.Buildings)
world.unload_map_layer(carla.MapLayer.Foliage)
world.unload_map_layer(carla.MapLayer.ParkedVehicles)
```

> ⚠️ Si quitas edificios, el LiDAR **ya no los ve**: cambia la tarea. Hazlo solo si es
> parte del diseño del experimento.

---

## 🛠️ Paso a paso

### Paso 1 · Mide

Servidor con ventana:

```bash
python python/09_rendimiento.py
python python/09_rendimiento.py --sin-render
```

Servidor sin ventana y calidad baja (reinícialo):

```bash
bash scripts/03_lanzar_carla.sh --offscreen --low
python python/09_rendimiento.py --sin-render
```

Ejemplo de resultado (tus números dependen de tu equipo):

```text
Render: NO | LiDAR: sí
400 pasos en 25.3 s  ->  15.8 pasos/s
Factor de tiempo real: 0.79x  (> 1 = más rápido que la realidad)
```

Anota los resultados en una tabla: los vas a necesitar para la sección de método del artículo.

| Configuración | pasos/s | Factor tiempo real |
|---|---|---|
| Ventana, Epic, con render | | |
| Ventana, con `--sin-render` | | |
| `-RenderOffScreen -quality-level=Low`, `--sin-render` | | |

### Paso 2 · Calcula el costo de un entrenamiento

```
tiempo por generación = individuos × episodios por individuo × duración del episodio / factor
```

Ejemplo: 30 individuos × 2 escenarios × 30 s simulados / factor 2 = **15 minutos por
generación**. 50 generaciones = 12.5 horas.

> 💡 Si sale demasiado, reduce primero la **duración del episodio** (el auto llega o choca
> mucho antes de 30 s) y el número de escenarios por individuo en las primeras generaciones.

### Paso 3 · Varias instancias (si tu GPU lo permite)

**🖥️ Terminal 1:** `bash scripts/03_lanzar_carla.sh --offscreen --low --port 2000`
**🖥️ Terminal 2:** `bash scripts/03_lanzar_carla.sh --offscreen --low --port 3000`

Y cada proceso de evaluación se conecta con `--port 2000` o `--port 3000`. Revisa la VRAM
con `nvidia-smi`. Con 8 GB, lo normal es que solo quepa una.

> ⚠️ Cada instancia usa también un puerto de Traffic Manager. Si usas tráfico, dale a cada
> una un puerto distinto (8000, 8001, ...).

---

## ✅ Listo para continuar cuando

- Tienes tu tabla con pasos por segundo en al menos tres configuraciones.
- Sabes estimar cuánto tardará un entrenamiento.

[⬅️ Anterior](09_trafico_clima_grabacion.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 11. ROS 2 nativo](11_ros2_nativo.md)
