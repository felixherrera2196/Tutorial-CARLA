#!/usr/bin/env bash
# Lanza el servidor de CARLA con las opciones más usadas en el tutorial.
# Uso:
#   bash scripts/03_lanzar_carla.sh                 # con ventana, calidad Epic
#   bash scripts/03_lanzar_carla.sh --offscreen     # sin ventana (entrenamiento)
#   bash scripts/03_lanzar_carla.sh --low           # calidad baja (GPUs de 8 GB)
#   bash scripts/03_lanzar_carla.sh --ros2          # con la interfaz nativa de ROS 2
#   bash scripts/03_lanzar_carla.sh --port 3000     # otro puerto (varias instancias)
# Se pueden combinar: bash scripts/03_lanzar_carla.sh --offscreen --low --ros2

set -euo pipefail

CARLA_ROOT="${CARLA_ROOT:-$HOME/carla}"
ARGS=()
PUERTO=2000

while [ $# -gt 0 ]; do
  case "$1" in
    --offscreen) ARGS+=("-RenderOffScreen");;
    --low)       ARGS+=("-quality-level=Low");;
    --ros2)      ARGS+=("--ros2");;
    --port)      PUERTO="$2"; shift;;
    *)           ARGS+=("$1");;            # cualquier otra opción pasa tal cual
  esac
  shift
done
ARGS+=("-carla-rpc-port=$PUERTO")

if [ ! -x "$CARLA_ROOT/CarlaUnreal.sh" ]; then
  echo "[ERROR] No encontré $CARLA_ROOT/CarlaUnreal.sh (capítulo 2)."
  exit 1
fi

if command -v prime-select >/dev/null 2>&1 && [ "$(prime-select query)" != "nvidia" ]; then
  echo "[AVISO] prime-select no está en 'nvidia'. Si CARLA no abre o va muy lento: sudo prime-select nvidia && sudo reboot"
fi

echo "Lanzando: $CARLA_ROOT/CarlaUnreal.sh ${ARGS[*]}"
echo "(Ctrl + C en esta terminal para cerrar el servidor)"
cd "$CARLA_ROOT"
exec ./CarlaUnreal.sh "${ARGS[@]}"
