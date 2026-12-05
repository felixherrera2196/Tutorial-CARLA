# 1. Instalación de CARLA 1.0 en Ubuntu 24.04

CARLA 1.0 corre sobre Unreal Engine 5 y tiene paquetes para Ubuntu 22.04 y 24.04.
Para este proyecto **no hace falta ROS 2**: todo se controla desde la API de Python.

## 1.1 Requisitos

| Recurso | Mínimo recomendado |
|---|---|
| GPU | NVIDIA RTX con 16 GB de VRAM o más (RTX 3070 o superior) |
| Driver NVIDIA | 550 o más reciente |
| RAM | 32 GB |
| Disco | ~130 GB libres (SSD) |
| Python | 3.10 a 3.15 (Ubuntu 24.04 trae 3.12) |

## 1.2 Driver de la GPU

```bash
nvidia-smi                      # revisa la versión del driver
sudo ubuntu-drivers list        # drivers disponibles
sudo ubuntu-drivers install     # instala el recomendado
sudo reboot
```

Después del reinicio, `nvidia-smi` debe mostrar la GPU y un driver 550 o superior.

## 1.3 Opción A: paquete precompilado (recomendada)

1. Descarga `CARLA_1.0` para Ubuntu desde la página de releases:
   https://github.com/carla-simulator/carla/releases
2. Descomprime en una carpeta **dentro del disco interno**:

```bash
mkdir -p ~/carla && cd ~/carla
tar -xvzf ~/Descargas/CARLA_1.0*.tar.gz
```

3. Lanza el servidor:

```bash
cd ~/carla
./CarlaUnreal.sh                    # con ventana
./CarlaUnreal.sh -RenderOffScreen   # sin ventana (más ligero, ideal para entrenar)
```

> Si el script tiene otro nombre en tu paquete, busca el `.sh` en la carpeta raíz
> (`ls *.sh`). En las versiones 0.9.x se llamaba `CarlaUE4.sh`.

## 1.4 Opción B: Docker

Útil si no quieres instalar nada más en tu sistema. Necesitas
[NVIDIA Container Toolkit](https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html).

```bash
docker pull carlasim/carla:1.0
docker run --rm --gpus all --net=host carlasim/carla:1.0 \
    bash CarlaUnreal.sh -RenderOffScreen
```

El servidor queda escuchando en el puerto 2000 y tu código de Python corre fuera del contenedor.

## 1.5 Cliente de Python

Crea un entorno virtual para el proyecto:

```bash
cd ~/Tutorial-CARLA
python3 -m venv .venv
source .venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

Instala el cliente `carla` **de la misma versión que el servidor**. Tienes dos caminos:

```bash
# a) Desde PyPI, si ya está publicado para tu versión:
pip install carla==1.0

# b) Desde el wheel que viene en el paquete:
pip install ~/carla/PythonAPI/carla/dist/carla-1.0-cp312-*.whl
```

Comprueba:

```bash
python -c "import carla; print(carla.Client('localhost', 2000).get_server_version())"
```

## 1.6 Primera prueba

Con el servidor corriendo:

```bash
cd ~/carla/PythonAPI/examples
pip install -r requirements.txt
python manual_control.py
```

Si puedes manejar el auto con el teclado, la instalación está lista.

## 1.7 Problemas comunes

- **`time-out of 20000ms while waiting for the simulator`**: el servidor no ha
  terminado de cargar o está en otro puerto. Espera a que aparezca el mapa y reintenta.
- **Aviso de versión distinta entre cliente y servidor**: reinstala el cliente desde el
  wheel del paquete.
- **Muy lento o se congela**: usa `-RenderOffScreen` y cierra otras aplicaciones que usen la GPU.
- **El paquete no corre desde un disco externo**: muévelo al disco interno.

Siguiente: [2. Entorno base](02-entorno.md)
