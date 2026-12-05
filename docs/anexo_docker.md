# Anexo · CARLA con Docker

[🏠 Inicio](../README.md)

La forma recomendada en este tutorial es el **paquete precompilado** (capítulo 2). Docker
conviene cuando quieres:

- Correr entrenamientos largos en un **servidor sin pantalla** o en un cluster.
- Tener varias versiones de CARLA sin que choquen entre sí.
- No instalar nada del simulador en tu sistema.

Tu código de Python y ROS 2 siguen corriendo **fuera** del contenedor; solo el servidor va dentro.

## 1. Instalar Docker y el toolkit de NVIDIA

```bash
# Docker
sudo apt -y install docker.io
sudo usermod -aG docker $USER      # cierra sesión y vuelve a entrar después de esto

# NVIDIA Container Toolkit (para que el contenedor use la GPU)
curl -fsSL https://nvidia.github.io/libnvidia-container/gpgkey | \
  sudo gpg --dearmor -o /usr/share/keyrings/nvidia-container-toolkit-keyring.gpg
curl -s -L https://nvidia.github.io/libnvidia-container/stable/deb/nvidia-container-toolkit.list | \
  sed 's#deb https://#deb [signed-by=/usr/share/keyrings/nvidia-container-toolkit-keyring.gpg] https://#g' | \
  sudo tee /etc/apt/sources.list.d/nvidia-container-toolkit.list
sudo apt update && sudo apt -y install nvidia-container-toolkit
sudo nvidia-ctk runtime configure --runtime=docker
sudo systemctl restart docker

# Verificar
docker run --rm --gpus all ubuntu nvidia-smi
```

> 💡 Si los comandos del toolkit cambiaron, sigue la guía oficial:
> <https://docs.nvidia.com/datacenter/cloud-native/container-toolkit/latest/install-guide.html>

## 2. Descargar la imagen

```bash
docker pull carlasim/carla:1.0
```

## 3. Lanzar sin ventana (lo más común)

```bash
docker run --rm --gpus all --net=host carlasim/carla:1.0 \
    bash CarlaUnreal.sh -RenderOffScreen -quality-level=Low
```

- `--net=host` comparte la red del sistema: tu cliente se conecta a `localhost:2000` y los
  topics de ROS 2 se ven sin configurar nada.
- Con `--ros2` al final se activa la interfaz de ROS 2.

## 4. Lanzar con ventana

```bash
xhost +local:docker
docker run --rm --gpus all --net=host \
    -e DISPLAY=$DISPLAY -v /tmp/.X11-unix:/tmp/.X11-unix:rw \
    carlasim/carla:1.0 bash CarlaUnreal.sh
```

## 5. El cliente de Python

La imagen no instala el cliente en tu sistema. Opciones:

```bash
# a) PyPI (si está publicado)
pip install carla==1.0

# b) Copiar el wheel desde el contenedor
docker create --name carla_tmp carlasim/carla:1.0
docker cp carla_tmp:/home/carla/PythonAPI ./PythonAPI_carla
docker rm carla_tmp
pip install ./PythonAPI_carla/carla/dist/carla-1.0-cp312-*.whl
```

> ⚠️ La ruta interna (`/home/carla/...`) puede variar. Si falla, entra al contenedor con
> `docker run --rm -it carlasim/carla:1.0 bash` y búscala con `find / -name "*.whl" 2>/dev/null`.

## 6. Varias instancias

```bash
docker run -d --rm --gpus all --net=host --name carla1 carlasim/carla:1.0 \
    bash CarlaUnreal.sh -RenderOffScreen -quality-level=Low -carla-rpc-port=2000
docker run -d --rm --gpus all --net=host --name carla2 carlasim/carla:1.0 \
    bash CarlaUnreal.sh -RenderOffScreen -quality-level=Low -carla-rpc-port=3000

docker stop carla1 carla2
```

Revisa la VRAM con `nvidia-smi` antes de lanzar la segunda.

[🏠 Inicio](../README.md)
