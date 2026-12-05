"""
Revisa que el entorno de Python tenga todo lo necesario y que el servidor responda.

    python python/00_verificar_entorno.py
"""

import sys

print("Python", sys.version.split()[0], "-", sys.executable)
if sys.prefix == sys.base_prefix:
    print("[AVISO] No estás en un entorno virtual (source ~/carla_venv/bin/activate)")

for modulo in ["numpy", "cv2", "carla"]:
    try:
        m = __import__(modulo)
        print(f"[OK]    {modulo} {getattr(m, '__version__', '')}")
    except ImportError:
        print(f"[FALTA] {modulo}")

try:
    import carla

    client = carla.Client("localhost", 2000)
    client.set_timeout(10.0)
    cliente_v = client.get_client_version()
    servidor_v = client.get_server_version()
    print(f"[OK]    Servidor CARLA {servidor_v} | cliente {cliente_v}")
    if cliente_v.split("-")[0] != servidor_v.split("-")[0]:
        print("[AVISO] Las versiones de cliente y servidor no coinciden. Reinstala el cliente (capítulo 3).")
    print(f"        Mapa cargado: {client.get_world().get_map().name}")
except ImportError:
    pass
except RuntimeError:
    print("[FALTA] No hay servidor en localhost:2000. Lánzalo con: bash scripts/03_lanzar_carla.sh")
