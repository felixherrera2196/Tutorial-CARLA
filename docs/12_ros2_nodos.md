# 12. Tus propios nodos de ROS 2 con CARLA

[⬅️ Anterior](11_ros2_nativo.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 13. Solución de problemas](13_solucion_problemas.md)

---

## 🎯 Objetivo

- [ ] Compilar el paquete `carla_tutorial_ros`.
- [ ] Correr un nodo que convierte el LiDAR de CARLA en **5 sectores** (la entrada del proyecto).
- [ ] Leer la odometría del vehículo desde ROS 2.
- [ ] Arrancar todo con un *launch file*.

---

## 🧠 Lo que vamos a construir

```mermaid
flowchart LR
    CARLA["🚗 CARLA<br/>(servidor --ros2)"] -- "/carla/ego/lidar<br/>PointCloud2" --> S["sectores_lidar"]
    S -- "/carla/ego/sectores<br/>Float32MultiArray" --> R["radar_sectores<br/>(barras en terminal)"]
    CARLA -- "/carla/ego/odometry<br/>Odometry" --> V["velocimetro"]
```

> ⚠️ **Ejes en ROS.** Los mensajes de ROS usan REP-103: `x` adelante, **`y` a la izquierda**,
> `z` arriba. La API de Python de CARLA usa `y` a la **derecha**. El nodo `sectores_lidar`
> invierte el ángulo para que los sectores salgan de izquierda a derecha, igual que en el
> proyecto.

¿Por qué hacer esto en ROS 2 si el proyecto usa la API de Python? Porque un robot real
(o Autoware) recibe el LiDAR como `PointCloud2`. Si tu controlador entiende ese formato,
puedes pasarlo de la simulación a un vehículo con cambios mínimos.

---

## 🛠️ Paso a paso

### Paso 1 · Compila el paquete

```bash
source /opt/ros/jazzy/setup.bash
sudo apt -y install python3-colcon-common-extensions ros-jazzy-sensor-msgs-py
cd Tutorial-CARLA/ros2/ros2_ws
colcon build --symlink-install
source install/setup.bash
```

> 💡 Usa una terminal **sin** el venv de CARLA activado para compilar y correr nodos de ROS 2.
> Así `colcon` usa el Python del sistema, el mismo de ROS.

### Paso 2 · Arranca CARLA y el ego

**🖥️ Terminal 1:** `bash scripts/03_lanzar_carla.sh --ros2`
**🖥️ Terminal 2:** `source ~/carla_venv/bin/activate && python python/10_ros2_ego.py`

### Paso 3 · Corre el nodo de sectores

**🖥️ Terminal 3:**

```bash
source /opt/ros/jazzy/setup.bash
source Tutorial-CARLA/ros2/ros2_ws/install/setup.bash

# Usa el nombre exacto del topic del LiDAR que anotaste en el capítulo 11
ros2 run carla_tutorial_ros sectores_lidar --ros-args \
    -p topic_lidar:=/carla/ego/lidar -p rango:=50.0
```

**🖥️ Terminal 4:**

```bash
ros2 topic echo /carla/ego/sectores
ros2 run carla_tutorial_ros radar_sectores --ros-args -p rango:=50.0
```

Verás algo así, actualizándose mientras el auto avanza:

```text
izq    ░░░░░░░░░░░░░░░  50.0 m
i-f    ████░░░░░░░░░░░  37.2 m
frente ██░░░░░░░░░░░░░  43.8 m
d-f    ██████████░░░░░  16.1 m
der    █████████████░░   6.4 m
```

### Paso 4 · Todo con un launch file

```bash
ros2 launch carla_tutorial_ros sectores.launch.py topic_lidar:=/carla/ego/lidar
```

Arranca `sectores_lidar`, `radar_sectores` y `velocimetro` con los parámetros de
`config/sectores.yaml` y `use_sim_time: true`.

### Paso 5 · Revisa el código

`carla_tutorial_ros/sectores_lidar.py`, la parte importante:

```python
pts = point_cloud2.read_points_numpy(msg, field_names=('x', 'y', 'z'), skip_nans=True)
x, y, z = pts[:, 0], pts[:, 1], pts[:, 2]
dist = np.hypot(x, y)
ok = (z > -altura + margen) & (dist > radio_propio)   # sin suelo y sin el propio auto
ang = -np.degrees(np.arctan2(y[ok], x[ok]))            # REP-103 -> positivo = derecha
...
np.minimum.at(sectores, idx, dist)                      # mínimo por sector
```

---

## 🧪 Retos

- ⭐ Cambia `n_sectores` a 9 desde la línea de comandos. ¿Cambia el radar?
- ⭐⭐ Haz un nodo `alerta_frenado` que publique `True` en `/carla/ego/frenar`
  (`std_msgs/Bool`) cuando el sector del frente sea menor a 0.2.
- ⭐⭐⭐ **Controla el auto desde ROS 2.** Quita el piloto automático
  (`python python/10_ros2_ego.py --sin-piloto`), revisa el tipo del topic de control con
  `ros2 topic info -v /carla/ego/vehicle_control_cmd` y escribe un nodo que publique
  acelerador y volante según los sectores (un campo potencial sencillo). Si el tipo de
  mensaje es de un paquete `carla_msgs`, clónalo en `ros2_ws/src` y compílalo.

---

## ✅ Listo para continuar cuando

- `colcon build` compiló `carla_tutorial_ros`.
- Viste los 5 sectores en `/carla/ego/sectores` y la velocidad del ego.

[⬅️ Anterior](11_ros2_nativo.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 13. Solución de problemas](13_solucion_problemas.md)
