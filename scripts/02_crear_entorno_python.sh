#!/usr/bin/env bash
# Crea el entorno virtual ~/carla_venv con numpy, OpenCV y el cliente de CARLA de la misma
# versión que el servidor (primero busca el wheel del paquete; si no hay, usa PyPI).
# Uso: bash scripts/02_crear_entorno_python.sh

set -euo pipefail

CARLA_ROOT="${CARLA_ROOT:-$HOME/carla}"
VENV="${VENV:-$HOME/carla_venv}"
REPO="$(cd "$(dirname "$0")/.." && pwd)"

sudo apt -y install python3-venv python3-pip

echo "== Creando $VENV =="
python3 -m venv "$VENV"
# shellcheck disable=SC1091
source "$VENV/bin/activate"
python -m pip install --upgrade pip

echo "== Dependencias de los ejemplos =="
pip install -r "$REPO/python/requirements.txt"
pip install -r "$REPO/proyecto/requirements.txt"

echo "== Cliente de CARLA =="
PYTAG="cp$(python -c 'import sys; print(f"{sys.version_info.major}{sys.version_info.minor}")')"
WHEEL=$(ls "$CARLA_ROOT"/PythonAPI/carla/dist/carla-*"$PYTAG"*linux*.whl 2>/dev/null | head -n1 || true)
if [ -n "$WHEEL" ]; then
  echo "Usando el wheel del paquete: $WHEEL"
  pip install "$WHEEL"
else
  echo "No hay wheel para $PYTAG en $CARLA_ROOT/PythonAPI/carla/dist; probando PyPI (carla==1.0)"
  pip install "carla==1.0"
fi

echo "== Requisitos de los ejemplos oficiales de CARLA =="
if [ -f "$CARLA_ROOT/PythonAPI/examples/requirements.txt" ]; then
  pip install -r "$CARLA_ROOT/PythonAPI/examples/requirements.txt" || \
    echo "[AVISO] Algunos requisitos de los ejemplos oficiales no se instalaron; manual_control.py necesita pygame (o pygame-ce)."
fi

python -c "import carla, numpy, cv2; print('[OK] carla', carla.Client('localhost', 2000).get_client_version(), '| numpy', numpy.__version__, '| OpenCV', cv2.__version__)"
echo
echo "Activa el entorno en cada terminal nueva con:  source $VENV/bin/activate"
