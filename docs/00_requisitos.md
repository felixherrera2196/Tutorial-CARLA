# 0. Requisitos y cómo conviene instalar CARLA

[🏠 Inicio](../README.md) · [➡️ Siguiente: 1. Driver NVIDIA](01_driver_nvidia.md)

---

## 🎯 Objetivo

- [ ] Saber qué es CARLA y cómo está organizado.
- [ ] Revisar que tu computadora cumple los requisitos.
- [ ] Decidir cómo instalarlo: **paquete precompilado** (recomendado) o Docker.

---

## 🧠 ¿Qué es CARLA?

**CARLA** (*Car Learning to Act*) es un simulador de código abierto para investigación en
vehículos autónomos. Lo desarrollan el Computer Vision Center (Barcelona) y la Embodied AI
Foundation. Simula ciudades, tráfico, peatones, clima y sensores (cámaras, LiDAR, radar,
GNSS, IMU) con un motor de videojuegos: **Unreal Engine 5** desde la versión 0.10.

### Arquitectura cliente-servidor

CARLA son **dos programas** que se comunican por la red (puerto 2000):

```
 ┌───────────────────────────┐          ┌──────────────────────────────┐
 │  SERVIDOR (CarlaUnreal.sh) │  TCP     │  CLIENTE (tu script Python)   │
 │  - Unreal Engine 5         │ ◄──────► │  import carla                 │
 │  - física, render, sensores│  :2000   │  - crea autos y sensores      │
 │  - ventana del simulador   │          │  - lee datos, manda controles │
 └───────────────────────────┘          └──────────────────────────────┘
```

- El **servidor** es pesado: usa la GPU para dibujar el mundo y simular los sensores.
- El **cliente** es ligero: es tu código. Puede haber varios clientes a la vez.

> 🤔 **¿Por qué importa?** Porque siempre vas a tener **dos terminales**: una con el
> servidor corriendo y otra donde ejecutas tus scripts. Si cierras el servidor, los scripts
> no tienen a quién conectarse.

### Versiones: 0.9.x contra 1.0

| | CARLA 0.9.x (antes) | CARLA 1.0 (este tutorial) |
|---|---|---|
| Motor | Unreal Engine 4.26 | Unreal Engine 5.8 |
| Lanzador | `CarlaUE4.sh` | `CarlaUnreal.sh` |
| Física de vehículos | PhysX | Chaos |
| ROS 2 | Con *ros-bridge* aparte | **Nativo**, sin puente |
| Ubuntu | 18.04 – 22.04 | **22.04 y 24.04** |
| Estado | Obsoleta, pronto sin soporte | Actual |

Si usaste CARLA hace años, la API de Python es casi la misma: `Client`, `World`,
`spawn_actor`, `get_waypoint`, sensores con `listen()`. Lo que cambia es la instalación,
los gráficos y la integración con ROS 2.

---

## 🛠️ Paso a paso

### Paso 1 · Revisa tu equipo

| Recurso | Mínimo práctico | Recomendado por CARLA |
|---|---|---|
| Sistema | Ubuntu 24.04 LTS (x86_64) | Ubuntu 22.04 o 24.04 |
| GPU | NVIDIA RTX con 8 GB de VRAM | RTX 3070 o superior con **16 GB** o más |
| Driver NVIDIA | 550 o superior | El más reciente recomendado por Ubuntu |
| RAM | 16 GB | 32 GB |
| Disco | 130 GB libres en SSD | — |
| Python | 3.10 a 3.15 (Ubuntu 24.04 trae 3.12) | — |

Con el repositorio clonado, el script revisa todo por ti:

```bash
git clone https://github.com/felixherrera2196/Tutorial-CARLA.git
cd Tutorial-CARLA
bash scripts/00_verificar_sistema.sh
```

> ⚠️ **Laptop con 8 GB de VRAM** (por ejemplo una RTX 4060 Laptop): CARLA 1.0 corre,
> pero lánzalo con **`-quality-level=Low`** y, para entrenar, con **`-RenderOffScreen`**.
> En el capítulo 10 se explica cómo medir el rendimiento.

### Paso 2 · Elige cómo instalarlo

| | 📦 Paquete precompilado | 🐳 Docker | 🔨 Compilar desde código |
|---|---|---|---|
| Dificultad | **Fácil** | Media | Difícil (horas, ~200 GB) |
| Ventana del simulador | Directa | Requiere configurar X11 | Directa |
| Ejemplos de Python oficiales | En la carpeta del paquete | Hay que sacarlos del contenedor | En el repositorio |
| ROS 2 nativo con tu Jazzy | Directo (misma red) | Funciona con `--net=host` | Directo |
| Cuándo conviene | **Aprender y desarrollar** | Servidores sin pantalla, clusters | Modificar el motor o crear mapas |

### ✅ Recomendación: paquete precompilado

Para aprender y para tu proyecto, **usa el paquete**:

1. Se instala descomprimiendo un archivo. No necesitas Docker ni el toolkit de contenedores de NVIDIA.
2. La ventana del simulador abre sin configurar nada extra, así ves lo que pasa
   (muy útil mientras aprendes y depuras).
3. Los ejemplos oficiales (`manual_control.py`, `generate_traffic.py`, ...) y el *wheel*
   del cliente de Python vienen en la misma carpeta.
4. La interfaz de ROS 2 nativa habla directo con tu ROS 2 Jazzy del sistema.

Docker queda como alternativa en el [anexo](anexo_docker.md), para cuando quieras correr
entrenamientos largos en un servidor sin pantalla.

---

## ✅ Listo para continuar cuando

- `scripts/00_verificar_sistema.sh` no muestra `[FALTA]` en sistema operativo ni GPU.
- Tienes claro que vas a instalar el **paquete**.

[🏠 Inicio](../README.md) · [➡️ Siguiente: 1. Driver NVIDIA](01_driver_nvidia.md)
