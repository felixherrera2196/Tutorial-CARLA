#!/usr/bin/env bash
# Descomprime el paquete de CARLA 1.0 (y opcionalmente los mapas extra) en ~/carla.
# Uso:
#   bash scripts/01_instalar_carla.sh ~/Descargas/CARLA_1.0.tar.gz
#   bash scripts/01_instalar_carla.sh ~/Descargas/CARLA_1.0.tar.gz ~/Descargas/AdditionalMaps_1.0.tar.gz
# Otra carpeta destino:  CARLA_ROOT=/ruta bash scripts/01_instalar_carla.sh ...

set -euo pipefail

PAQUETE="${1:-}"
MAPAS="${2:-}"
CARLA_ROOT="${CARLA_ROOT:-$HOME/carla}"

if [ -z "$PAQUETE" ] || [ ! -f "$PAQUETE" ]; then
  echo "Uso: bash $0 <CARLA_1.0.tar.gz> [AdditionalMaps_1.0.tar.gz]"
  echo "Descárgalo de https://github.com/carla-simulator/carla/releases"
  exit 1
fi

echo "== Dependencias del sistema =="
sudo apt update
sudo apt -y install libomp5 libvulkan1 vulkan-tools xdg-user-dirs

echo "== Descomprimiendo en $CARLA_ROOT (tarda unos minutos) =="
mkdir -p "$CARLA_ROOT"
tar -xzf "$PAQUETE" -C "$CARLA_ROOT"

# Algunos paquetes traen una carpeta raíz extra; si es así, la aplanamos.
if [ ! -x "$CARLA_ROOT/CarlaUnreal.sh" ]; then
  INTERNO=$(find "$CARLA_ROOT" -maxdepth 2 -name CarlaUnreal.sh -printf '%h\n' | head -n1)
  if [ -n "$INTERNO" ] && [ "$INTERNO" != "$CARLA_ROOT" ]; then
    shopt -s dotglob
    mv "$INTERNO"/* "$CARLA_ROOT"/ && rmdir "$INTERNO"
  fi
fi

if [ -n "$MAPAS" ]; then
  echo "== Instalando mapas adicionales =="
  (cd "$CARLA_ROOT" && python3 Tools/carla_pack.py install "$MAPAS" --server "$CARLA_ROOT")
fi

if [ -x "$CARLA_ROOT/CarlaUnreal.sh" ]; then
  echo
  echo "[OK] CARLA instalado en $CARLA_ROOT"
  echo "     Pruébalo con: bash scripts/03_lanzar_carla.sh"
else
  echo "[AVISO] No encontré CarlaUnreal.sh en $CARLA_ROOT. Revisa el contenido con: ls $CARLA_ROOT"
fi
