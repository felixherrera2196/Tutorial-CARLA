# 11. ROS 2: la interfaz nativa de CARLA y RViz2

[⬅️ Anterior](10_rendimiento.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 12. Tus nodos de ROS 2](12_ros2_nodos.md)

---

## 🎯 Objetivo

- [ ] Arrancar CARLA con ROS 2 activado.
- [ ] Ver los topics de los sensores con `ros2 topic list` y `ros2 topic echo`.
- [ ] Ver la cámara y el LiDAR en **RViz2**.

> 📚 **¿No conoces ROS 2?** Primero sigue el [Tutorial ROS 2](https://github.com/felixherrera2196/Tutorial-ROS2)
> (al menos hasta el nivel 3: nodos y topics). Aquí se asume que tienes **ROS 2 Jazzy**
> instalado en Ubuntu 24.04.

---

## 🧠 ¿Cómo se conecta CARLA con ROS 2?

En CARLA 0.9.x hacía falta un programa aparte, el **ros-bridge**, que leía los datos con la
API de Python y los volvía a publicar en ROS. Era lento y había que compilarlo.

En CARLA 1.0 el **servidor publica directo en ROS 2** (interfaz *nativa*), usando DDS igual
que ROS 2:

```
 Antes (0.9.x):   CARLA ──API Python──► ros-bridge ──DDS──► tus nodos
 Ahora (1.0):     CARLA ─────────────────────────DDS──► tus nodos / RViz2 / Autoware
```

Cómo se decide qué se publica:

| Elemento | Cómo |
|---|---|
| Activar ROS 2 | Lanzar el servidor con `--ros2` |
| Vehículo principal | Atributo `role_name = "hero"` (o `"ego"`) |
| Nombre en los topics | Atributo `ros_name` del vehículo y de cada sensor |
| Publicar un sensor | `sensor.enable_for_ros()` |
| Middleware | `--rmw=fastdds` (por defecto), `cyclonedds` o `zenoh` |
| Dominio | `--ros-domain-id=<N>` (igual a tu `ROS_DOMAIN_ID`) |

Nombres de topics:

| Topic | Contenido |
|---|---|
| `/carla/<vehiculo>/<sensor>/...` | Datos del sensor (ej. `/carla/ego/camara_frontal/image`) |
| `/carla/<vehiculo>/odometry` | Odometría del vehículo |
| `/carla/<vehiculo>/vehicle_control_cmd` | Comandos de control (entrada) |
| `/clock` | Reloj de la simulación |
| `/tf` | Transformaciones entre marcos |

> 💡 El nombre exacto del final del topic depende del tipo de sensor. **Siempre confírmalo**
> con `ros2 topic list`.

---

## 🛠️ Paso a paso

### Paso 1 · Lanza CARLA con ROS 2

**🖥️ Terminal 1:**

```bash
bash scripts/03_lanzar_carla.sh --ros2
# o a mano:
# cd ~/carla && ./CarlaUnreal.sh --ros2
```

> ⚠️ Si usas un `ROS_DOMAIN_ID` distinto de 0, pásalo también al servidor:
> `bash scripts/03_lanzar_carla.sh --ros2 --ros-domain-id=$ROS_DOMAIN_ID`

### Paso 2 · El ejemplo oficial

**🖥️ Terminal 2** (venv de CARLA):

```bash
source ~/carla_venv/bin/activate
cd ~/carla/PythonAPI/examples/ros2
python ros2_native.py --file stack.json
```

Crea un vehículo *hero* con cámara, LiDAR, GNSS e IMU, todos publicando en ROS 2.

### Paso 3 · Mira los topics

**🖥️ Terminal 3** (ROS 2, **sin** el venv):

```bash
source /opt/ros/jazzy/setup.bash
ros2 topic list | grep -E "carla|clock|tf"
```

Para cada topic, revisa tipo y frecuencia:

```bash
ros2 topic info -v <topic>        # tipo de mensaje, publicador, QoS
ros2 topic hz <topic>             # mensajes por segundo
ros2 topic echo /clock --once     # tiempo de la simulación
```

### Paso 4 · Nuestro propio ego

Cierra `ros2_native.py` (`Ctrl + C`) y en la **🖥️ Terminal 2**:

```bash
cd Tutorial-CARLA
python python/10_ros2_ego.py
```

Crea un vehículo `ego` con una cámara `camara_frontal` y un LiDAR `lidar`, con piloto
automático. En la **🖥️ Terminal 3**:

```bash
ros2 topic list | grep /carla/ego
```

Anota el nombre exacto del topic del LiDAR (lo usamos en el capítulo 12).

### Paso 5 · RViz2

**🖥️ Terminal 4:**

```bash
source /opt/ros/jazzy/setup.bash
ros2 run rviz2 rviz2 --ros-args -p use_sim_time:=true
```

En RViz2:

1. **Fixed Frame** (panel *Global Options*): escribe el marco del mundo. Para saber cuál es:
   `ros2 topic echo /tf --once` y mira `header.frame_id` (normalmente `map`).
2. **Add → By topic** → el topic del LiDAR → **PointCloud2**. En *Size (m)* pon `0.05`.
3. **Add → By topic** → `/carla/ego/camara_frontal/image` → **Image**.
4. **Add → TF** para ver los marcos del vehículo y los sensores.
5. **File → Save Config As** → `~/carla_ego.rviz`, para no repetir esto.

La próxima vez: `ros2 run rviz2 rviz2 -d ~/carla_ego.rviz --ros-args -p use_sim_time:=true`


> ⚠️ **No veo ningún topic de CARLA.** Revisa en este orden:
> 1. ¿Lanzaste el servidor con `--ros2`?
> 2. ¿Hay un script del cliente corriendo con sensores habilitados (`enable_for_ros()`)?
> 3. ¿Mismo `ROS_DOMAIN_ID` en el servidor y en tu terminal?
> 4. Prueba otro middleware: servidor con `--rmw=cyclonedds` y en tu terminal
>    `sudo apt install ros-jazzy-rmw-cyclonedds-cpp` y `export RMW_IMPLEMENTATION=rmw_cyclonedds_cpp`.
>
> Más casos en el [capítulo 13](13_solucion_problemas.md).

### Paso 6 · Grabar con ros2 bag

```bash
ros2 bag record /clock /tf /carla/ego/odometry <topic_lidar>
```

Útil para procesar datos sin tener CARLA abierto (por ejemplo, en otra computadora).

---

## 🧪 Retos

- ⭐ Con `rqt_graph`, dibuja el sistema: ¿qué nodos aparecen? ¿Aparece CARLA como nodo?
- ⭐⭐ Agrega un sensor `sensor.other.gnss` con `ros_name = "gnss"` a `10_ros2_ego.py` y
  léelo con `ros2 topic echo`.
- ⭐⭐⭐ Cambia `--rmw=cyclonedds` y compara `ros2 topic hz` del LiDAR contra FastDDS.

---

## ✅ Listo para continuar cuando

- Viste los topics de CARLA en `ros2 topic list`.
- Viste el LiDAR y la cámara en RViz2.
- Anotaste el nombre exacto del topic del LiDAR.

[⬅️ Anterior](10_rendimiento.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 12. Tus nodos de ROS 2](12_ros2_nodos.md)
