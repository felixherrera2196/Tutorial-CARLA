<p align="center">
  <img src="docs/img/logo_uat.png" alt="Universidad Autónoma de Tamaulipas" height="80">
  &nbsp;
  <img src="docs/img/logo_fic.jpg" alt="Facultad de Ingeniería y Ciencias" height="80">
  &nbsp;
  <img src="docs/img/logo_ieee.jpg" alt="IEEE" height="80">
</p>

# 🚗 CARLA 1.0 desde cero — Tutorial paso a paso (en español)

**Autor:** M. C. Felix Alejandro Herrera Atilano<br>
Maestro en Ciencias e Ingeniería de Datos<br>
Estudiante del Doctorado en Ciencias, Sistemas Agropecuarios y Medio Ambiente<br>
Facultad de Ingeniería y Ciencias · Universidad Autónoma de Tamaulipas<br>
IEEE Graduate Student Member · Sección Monterrey (R9) · IEEE Robotics and Automation Society · IEEE Computational Intelligence Society

Guía práctica para aprender el simulador de vehículos autónomos **CARLA 1.0** (Unreal Engine 5)
en **Ubuntu 24.04**: desde instalarlo hasta controlar un auto con Python, leer sus sensores,
conectarlo con **ROS 2 Jazzy** y, al final, desarrollar paso a paso un **proyecto de
investigación completo**: evasión de obstáculos con LiDAR comparando **neuroevolución**
contra **campos potenciales**.

---

## ¿Qué vas a lograr?

```
 PC con GPU NVIDIA + Ubuntu 24.04
   │
   ├─ Parte I · Lo básico
   │    ├─ Driver + CARLA 1.0 ──────────► la ciudad abre y te mueves con W A S D
   │    ├─ Python ──────────────────────► "Servidor CARLA 1.0 | cliente 1.0"
   │    └─ Primeros scripts ────────────► creas un auto, lo sigues y lo destruyes
   │
   ├─ Parte II · Más a fondo
   │    ├─ Sensores ────────────────────► cámara y LiDAR en vivo
   │    ├─ Modo síncrono ───────────────► simulación reproducible y más rápida que tiempo real
   │    ├─ Waypoints ───────────────────► el auto sigue una ruta con Pure Pursuit
   │    └─ Tráfico, clima, grabaciones ─► escenas completas que puedes repetir
   │
   ├─ Parte III · ROS 2
   │    └─ Interfaz nativa + RViz2 + tus nodos ► "/carla/ego/sectores" publicado en ROS 2
   │
   └─ Parte IV · Proyecto de investigación
        ├─ Aprende la teoría con ejercicios ► campos potenciales y algoritmos evolutivos (sin CARLA)
        └─ En CARLA ─────────────────────────► entorno → línea base → neuroevolución → resultados → artículo
```

> ✅ **¿Paquete o Docker?** Para aprender y desarrollar, usa el **paquete precompilado**:
> se instala descomprimiendo un archivo, la ventana del simulador abre sin configurar nada,
> trae los ejemplos y el cliente de Python, y habla directo con tu ROS 2. Docker queda en un
> [anexo](docs/anexo_docker.md) para servidores sin pantalla. Detalles en el [capítulo 0](docs/00_requisitos.md).

---

## Índice del tutorial

Síguelo **en orden**; cada capítulo termina con un ✅ *Listo para continuar cuando* para que
sepas que puedes pasar al siguiente.

### Parte I · Lo básico

| # | Capítulo | Qué haces |
|---|----------|-----------|
| 0 | [Requisitos y cómo instalar](docs/00_requisitos.md) | Qué es CARLA, revisar el equipo, paquete vs. Docker |
| 1 | [Driver NVIDIA](docs/01_driver_nvidia.md) | Driver ≥ 550, Vulkan, laptops con dos GPUs |
| 2 | [Instalar CARLA 1.0](docs/02_instalar_carla.md) | Descargar, instalar, primer arranque, opciones |
| 3 | [Entorno de Python](docs/03_entorno_python.md) | `~/carla_venv` y el cliente `carla` correcto |
| 4 | [Primer recorrido (sin programar)](docs/04_primer_recorrido.md) | Manejar, tráfico, clima y mapas con los ejemplos oficiales |
| 5 | [Conceptos y primer script](docs/05_conceptos_primer_script.md) | Client, World, Blueprint, Actor; crear y seguir un auto |

### Parte II · Más a fondo

| # | Capítulo | Qué haces |
|---|----------|-----------|
| 6 | [Sensores](docs/06_sensores.md) | Cámara RGB, LiDAR (vista superior y sectores), colisión |
| 7 | [Modo síncrono y control](docs/07_sincrono_control.md) | `world.tick()`, `VehicleControl`, reproducibilidad |
| 8 | [Mapas y waypoints](docs/08_mapas_waypoints.md) | Rutas sobre el carril y Pure Pursuit |
| 9 | [Tráfico, clima y grabaciones](docs/09_trafico_clima_grabacion.md) | Traffic Manager, clima, *recorder* |
| 10 | [Rendimiento](docs/10_rendimiento.md) | Medir y acelerar la simulación |

### Parte III · ROS 2

| # | Capítulo | Qué haces |
|---|----------|-----------|
| 11 | [ROS 2 nativo y RViz2](docs/11_ros2_nativo.md) | `--ros2`, topics de los sensores, RViz2, `ros2 bag` |
| 12 | [Tus nodos de ROS 2](docs/12_ros2_nodos.md) | Paquete `carla_tutorial_ros`: sectores del LiDAR, velocímetro, launch |
| 13 | [Solución de problemas](docs/13_solucion_problemas.md) | Errores comunes del servidor, del cliente y de ROS 2 |

### Parte IV · Proyecto: evasión de obstáculos con neuroevolución

| # | Capítulo | Qué haces |
|---|----------|-----------|
| 14 | [Planteamiento y diseño experimental](docs/14_proyecto_planteamiento.md) | Pregunta, hipótesis, contribución, protocolo |
| 15 | [📘 Aprende: campos potenciales](docs/15_aprende_campos_potenciales.md) | Atracción, repulsión, mínimos locales, del robot punto al auto con LiDAR (6 ejercicios sin CARLA) |
| 16 | [📘 Aprende: algoritmos evolutivos](docs/16_aprende_evolutivos.md) | AG desde cero, operadores, semillas, red neuronal, neuroevolución en 2D, aptitud (6 ejercicios sin CARLA) |
| 17 | [Entorno base](docs/17_proyecto_entorno.md) | `CarlaEnv`: observación, acción, fin de episodio |
| 18 | [Línea base: campos potenciales](docs/18_proyecto_campos_potenciales.md) | El método clásico en CARLA, calibración, sus fallas |
| 19 | [Escenarios](docs/19_proyecto_escenarios.md) | `abierto`, `disperso`, `pasillo`, `trampa_u`, ruido |
| 20 | [Neuroevolución](docs/20_proyecto_neuroevolucion.md) | Entrenar la red con el algoritmo genético en CARLA |
| 21 | [Experimentos y resultados](docs/21_proyecto_experimentos.md) | Evaluación, tabla, prueba de Fisher, figuras, videos |
| 22 | [Escribir el artículo](docs/22_proyecto_articulo.md) | Estructura, figuras, dónde publicar |
| A | [Anexo: Docker](docs/anexo_docker.md) | CARLA en contenedor, varias instancias |

---

## Cómo leer los capítulos

Cada capítulo tiene la misma estructura:

| Ícono | Sección | Para qué sirve |
|:---:|---|---|
| 🎯 | **Objetivo** | Qué vas a lograr |
| 🧠 | **Conceptos** | Solo la teoría necesaria, con tablas y diagramas |
| 🛠️ | **Paso a paso** | Comandos para copiar y pegar, explicados |
| 🧪 | **Retos** | Ejercicios de ⭐ fácil a ⭐⭐⭐ difícil |
| ✅ | **Listo para continuar cuando** | Cómo saber que puedes pasar al siguiente |

> 💡 **Tip** · ⚠️ **Cuidado** · 🤔 **¿Por qué?**

CARLA siempre necesita **al menos dos terminales**: **🖥️ Terminal 1** con el servidor y
**🖥️ Terminal 2** con tus scripts. En la terminal de Ubuntu se pega con **`Ctrl + Shift + V`**.

Las salidas que aparecen en los capítulos son **ejemplos**: tus números (velocidades,
posiciones, tiempos) van a ser distintos según tu equipo y el mapa.

---

## Configuración oficial del tutorial

| Componente | Versión |
|-----------|---------|
| Sistema operativo | **Ubuntu 24.04 LTS** (x86_64) |
| Driver NVIDIA | **550 o superior** |
| CARLA | **1.0** (Unreal Engine 5.8), paquete precompilado |
| Python | **3.12** (el de Ubuntu 24.04) en `~/carla_venv` |
| ROS 2 (Parte III) | **Jazzy Jalisco** |
| GPU | NVIDIA RTX; 8 GB de VRAM con calidad baja, 16 GB recomendado |

---

## Estructura del repositorio

```
Tutorial-CARLA/
├── README.md                  ← estás aquí
├── docs/                      ← el tutorial, capítulo por capítulo
├── scripts/                   ← ayudas de instalación (bash)
│   ├── 00_verificar_sistema.sh
│   ├── 01_instalar_carla.sh
│   ├── 02_crear_entorno_python.sh
│   └── 03_lanzar_carla.sh
├── python/                    ← ejemplos de las partes I y II
│   ├── carla_comun.py         ← funciones compartidas (conectar, crear vehículo, ...)
│   ├── 00_verificar_entorno.py
│   ├── 01_hola_carla.py ... 09_rendimiento.py
│   └── 10_ros2_ego.py         ← vehículo con sensores publicados en ROS 2
├── ros2/ros2_ws/src/
│   └── carla_tutorial_ros/    ← paquete de ROS 2 (parte III)
└── proyecto/                  ← código del artículo (parte IV)
    ├── aprende/               ← ejercicios de campos potenciales y algoritmos evolutivos (sin CARLA)
    ├── src/
    └── tests/                 ← pruebas que corren sin CARLA
```

## Inicio rápido (si ya sabes lo que haces)

```bash
git clone https://github.com/felixherrera2196/Tutorial-CARLA.git && cd Tutorial-CARLA

bash scripts/00_verificar_sistema.sh                               # ¿qué tengo?
bash scripts/01_instalar_carla.sh ~/Descargas/CARLA_1.0.tar.gz      # descomprime en ~/carla
bash scripts/02_crear_entorno_python.sh                            # ~/carla_venv + cliente carla

# Terminal 1
bash scripts/03_lanzar_carla.sh --low

# Terminal 2
source ~/carla_venv/bin/activate
python python/00_verificar_entorno.py
python python/02_primer_vehiculo.py
```

## Roadmap

- [x] Instalación (paquete y Docker), entorno de Python
- [x] API de Python: actores, sensores, modo síncrono, waypoints, tráfico, clima, grabaciones
- [x] ROS 2 nativo, RViz2 y paquete propio
- [x] Proyecto: entorno, campos potenciales, escenarios, neuroevolución, evaluación, figuras
- [ ] Capturas de pantalla de cada capítulo
- [ ] Proyecto 2: seguimiento de waypoints con neuroevolución vs. Pure Pursuit
- [ ] Comparación con aprendizaje por refuerzo (PPO/SAC con Stable-Baselines3)
- [ ] Integración con Autoware

## Autor

**M. C. Felix Alejandro Herrera Atilano**<br>
Maestro en Ciencias e Ingeniería de Datos<br>
Estudiante del Doctorado en Ciencias, Sistemas Agropecuarios y Medio Ambiente<br>
Facultad de Ingeniería y Ciencias (FIC) — Universidad Autónoma de Tamaulipas (UAT)<br>
IEEE Graduate Student Member · Sección Monterrey (R9) · IEEE Robotics and Automation Society · IEEE Computational Intelligence Society

Tutoriales relacionados: [Tutorial ROS 2](https://github.com/felixherrera2196/Tutorial-ROS2) ·
[Tutorial ZED 2i](https://github.com/felixherrera2196/Tutorial-ZED2i)

## Licencia

MIT — ver [LICENSE](LICENSE). La licencia aplica al código y a la documentación de este repositorio.

Los logotipos de la Universidad Autónoma de Tamaulipas, de la Facultad de Ingeniería y Ciencias y de IEEE (`docs/img/`) son propiedad de sus respectivas instituciones y **no** están cubiertos por la licencia MIT. El logotipo de IEEE indica la membresía del autor; este tutorial no es una publicación oficial de IEEE. CARLA es un proyecto de código abierto del Computer Vision Center y la Embodied AI Foundation; este repositorio no es oficial de CARLA.
