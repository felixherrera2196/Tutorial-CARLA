#!/usr/bin/env bash
# Revisa si el equipo está listo para CARLA 1.0: SO, GPU, driver, VRAM, RAM, disco, Python, CARLA, ROS 2.
# Uso: bash scripts/00_verificar_sistema.sh

set -u

VERDE="\033[32m"; ROJO="\033[31m"; AMARILLO="\033[33m"; NC="\033[0m"
ok()   { echo -e "  ${VERDE}[OK]${NC}    $*"; }
mal()  { echo -e "  ${ROJO}[FALTA]${NC} $*"; }
aviso(){ echo -e "  ${AMARILLO}[AVISO]${NC} $*"; }
titulo(){ echo; echo "== $* =="; }

CARLA_ROOT="${CARLA_ROOT:-$HOME/carla}"

titulo "Sistema operativo"
if [ -f /etc/lsb-release ]; then
  . /etc/lsb-release
  case "${DISTRIB_RELEASE:-}" in
    24.04) ok "Ubuntu ${DISTRIB_RELEASE} (versión oficial del tutorial)";;
    22.04) aviso "Ubuntu 22.04: CARLA 1.0 funciona, pero el tutorial está hecho para 24.04";;
    *) mal "Ubuntu ${DISTRIB_RELEASE:-desconocido}: CARLA 1.0 necesita Ubuntu 22.04 o 24.04";;
  esac
else
  aviso "No parece Ubuntu"
fi

titulo "GPU y driver NVIDIA"
if command -v nvidia-smi >/dev/null 2>&1 && nvidia-smi >/dev/null 2>&1; then
  NOMBRE=$(nvidia-smi --query-gpu=name --format=csv,noheader | head -n1)
  DRIVER=$(nvidia-smi --query-gpu=driver_version --format=csv,noheader | head -n1)
  VRAM=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -n1)
  ok "GPU: ${NOMBRE}"
  if [ "${DRIVER%%.*}" -ge 550 ]; then ok "Driver ${DRIVER} (>= 550)"; else mal "Driver ${DRIVER}: CARLA 1.0 necesita 550 o más nuevo (capítulo 1)"; fi
  if [ "${VRAM}" -ge 16000 ]; then ok "VRAM ${VRAM} MiB";
  elif [ "${VRAM}" -ge 8000 ]; then aviso "VRAM ${VRAM} MiB: funciona, usa -quality-level=Low (capítulo 10)";
  else mal "VRAM ${VRAM} MiB: muy poca para CARLA con Unreal Engine 5"; fi
else
  mal "nvidia-smi no responde: instala el driver (capítulo 1)"
fi
if command -v prime-select >/dev/null 2>&1; then
  MODO=$(prime-select query 2>/dev/null)
  if [ "$MODO" = "nvidia" ]; then ok "prime-select: nvidia";
  else aviso "prime-select: ${MODO}. En laptops con dos GPUs usa 'sudo prime-select nvidia' y reinicia (capítulo 1)"; fi
fi

titulo "Memoria y disco"
RAM=$(awk '/MemTotal/ {printf "%d", $2/1024/1024}' /proc/meminfo)
if [ "$RAM" -ge 30 ]; then ok "RAM ${RAM} GB"; else aviso "RAM ${RAM} GB: se recomiendan 32 GB"; fi
LIBRE=$(df -BG --output=avail "$HOME" | tail -n1 | tr -dc '0-9')
if [ "$LIBRE" -ge 130 ]; then ok "Disco libre en \$HOME: ${LIBRE} GB";
else aviso "Disco libre en \$HOME: ${LIBRE} GB (CARLA + mapas extra ocupan ~130 GB)"; fi

titulo "Python"
if command -v python3 >/dev/null 2>&1; then
  ok "$(python3 --version)"
  python3 -c "import venv" 2>/dev/null && ok "módulo venv" || mal "venv: sudo apt install python3-venv"
else
  mal "python3 no encontrado"
fi

titulo "CARLA"
if [ -x "$CARLA_ROOT/CarlaUnreal.sh" ]; then
  ok "Paquete en $CARLA_ROOT"
  ls "$CARLA_ROOT"/PythonAPI/carla/dist/*.whl 2>/dev/null | sed 's/^/          wheel: /'
else
  aviso "No se encontró $CARLA_ROOT/CarlaUnreal.sh (capítulo 2). Si está en otra carpeta: CARLA_ROOT=/ruta bash $0"
fi
if [ -d "$HOME/carla_venv" ]; then
  "$HOME/carla_venv/bin/python" -c "import carla; print('          cliente carla', carla.Client('localhost',2000).get_client_version())" 2>/dev/null \
    && ok "venv ~/carla_venv con el cliente de CARLA" || aviso "~/carla_venv existe pero no tiene el cliente carla"
else
  aviso "No existe ~/carla_venv (capítulo 3)"
fi

titulo "ROS 2 (opcional, capítulos 11 y 12)"
if [ -f /opt/ros/jazzy/setup.bash ]; then ok "ROS 2 Jazzy instalado"; else aviso "ROS 2 Jazzy no encontrado (solo hace falta para los capítulos 11-12)"; fi

titulo "Docker (opcional, anexo)"
if command -v docker >/dev/null 2>&1; then ok "$(docker --version)"; else aviso "Docker no instalado (no hace falta si usas el paquete)"; fi
echo
