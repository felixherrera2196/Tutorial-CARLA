# 2. Instalar CARLA 1.0 (paquete precompilado)

[⬅️ Anterior](01_driver_nvidia.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 3. Entorno de Python](03_entorno_python.md)

---

## 🎯 Objetivo

- [ ] Descargar e instalar CARLA 1.0 en `~/carla`.
- [ ] (Opcional) Instalar los mapas adicionales.
- [ ] Abrir el simulador y moverte por la ciudad.
- [ ] Conocer las opciones de arranque (`-RenderOffScreen`, `-quality-level`, puerto).

---

## 🛠️ Paso a paso

### Paso 1 · Descarga

Entra a la página de versiones y descarga los archivos para **Linux**:

👉 <https://github.com/carla-simulator/carla/releases>

| Archivo | Qué es | ¿Lo necesito? |
|---|---|---|
| `CARLA_1.0.tar.gz` | El simulador con los mapas básicos | **Sí** |
| `AdditionalMaps_1.0.tar.gz` | Mapas extra (Town01–07, Town11, Town13, Mine_01, ...) | Opcional |

> 💡 Son varios GB. Si tu conexión se corta, usa `wget -c <enlace>` para continuar la descarga.

### Paso 2 · Instala

*Opción A — con el repositorio:*

```bash
cd Tutorial-CARLA
bash scripts/01_instalar_carla.sh ~/Descargas/CARLA_1.0.tar.gz
# con mapas extra:
# bash scripts/01_instalar_carla.sh ~/Descargas/CARLA_1.0.tar.gz ~/Descargas/AdditionalMaps_1.0.tar.gz
```

*Opción B — a mano:*

```bash
sudo apt update
sudo apt -y install libomp5 libvulkan1 vulkan-tools xdg-user-dirs

mkdir -p ~/carla
tar -xzf ~/Descargas/CARLA_1.0.tar.gz -C ~/carla
ls ~/carla          # debe aparecer CarlaUnreal.sh, PythonAPI/, Tools/, ...

# Mapas extra (opcional):
cd ~/carla
python3 Tools/carla_pack.py install ~/Descargas/AdditionalMaps_1.0.tar.gz --server ~/carla
```

> ⚠️ **Instálalo en el disco interno.** CARLA no corre desde un disco externo o una partición
> NTFS (problemas de permisos de ejecución).

### Paso 3 · Primer arranque

**🖥️ Terminal 1:**

```bash
cd ~/carla
./CarlaUnreal.sh
# o con el repositorio:
# bash scripts/03_lanzar_carla.sh
```

La primera vez tarda (compila *shaders*). Al final se abre una ventana con la ciudad
(**Town10HD**) vista desde una cámara libre: el **espectador**.

> ⚠️ **Si no abre o se cierra:** revisa el capítulo 1 (driver, Vulkan, `prime-select`) y el
> [capítulo 13](13_solucion_problemas.md).

### Paso 4 · Muévete por la ciudad

Haz clic en la ventana y usa:

| Tecla | Acción |
|---|---|
| `W` `A` `S` `D` | Adelante, izquierda, atrás, derecha |
| `Q` `E` | Bajar, subir |
| Ratón (con clic derecho presionado) | Girar la cámara |
| `Shift` | Ir más rápido |
| `Alt + F4` o `Ctrl + C` en la terminal | Cerrar el servidor |

> 🤔 **¿Por qué no hay ningún auto?** El servidor solo crea el **mundo**. Los vehículos,
> peatones y sensores los crea un **cliente** (tus scripts). Eso empieza en el capítulo 4.

### Paso 5 · Opciones de arranque

| Opción | Para qué |
|---|---|
| `-RenderOffScreen` | Sin ventana. Los sensores siguen funcionando. Ideal para entrenar |
| `-quality-level=Low` | Gráficos ligeros (también `Medium`, `High`, `Epic`; distingue mayúsculas) |
| `-carla-rpc-port=3000` | Otro puerto (por defecto 2000); permite varias instancias |
| `--ros2` | Activa la interfaz nativa de ROS 2 (capítulo 11) |

Ejemplos:

```bash
./CarlaUnreal.sh -quality-level=Low                    # laptop de 8 GB de VRAM
./CarlaUnreal.sh -RenderOffScreen -quality-level=Low   # entrenamiento sin ventana
```

O con el repositorio:

```bash
bash scripts/03_lanzar_carla.sh --low
bash scripts/03_lanzar_carla.sh --offscreen --low
```

### Paso 6 · (Opcional) Variable de entorno

Para no escribir la ruta cada vez, agrega a tu `~/.bashrc`:

```bash
echo 'export CARLA_ROOT=$HOME/carla' >> ~/.bashrc
source ~/.bashrc
```

---

## 🧪 Retos

- ⭐ Arranca CARLA con `-quality-level=Low` y luego con `Epic`. ¿Notas diferencia en el
  ventilador y en la fluidez? Revisa con `nvidia-smi` cuánta VRAM usa cada uno.
- ⭐⭐ Arranca dos servidores a la vez en puertos 2000 y 3000 con `-RenderOffScreen`.
  ¿Le alcanza la VRAM a tu GPU?

---

## ✅ Listo para continuar cuando

- `./CarlaUnreal.sh` abre la ciudad y puedes moverte con `W A S D`.
- Sabes cerrarlo y arrancarlo sin ventana.

[⬅️ Anterior](01_driver_nvidia.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 3. Entorno de Python](03_entorno_python.md)
