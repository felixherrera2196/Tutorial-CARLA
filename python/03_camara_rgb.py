"""
Capítulo 6 · Montar una cámara RGB en el vehículo y ver la imagen con OpenCV.

    python python/03_camara_rgb.py
    python python/03_camara_rgb.py --guardar      # guarda una imagen por segundo en salida_camara/

Tecla q (sobre la ventana) para terminar.
"""

import queue
from pathlib import Path

import carla
import cv2
import numpy as np

from carla_comun import argumentos, conectar, crear_vehiculo, destruir, modo_sincrono, seguir_con_camara

p = argumentos(__doc__)
p.add_argument("--ancho", type=int, default=800)
p.add_argument("--alto", type=int, default=450)
p.add_argument("--guardar", action="store_true")
args = p.parse_args()

client, world = conectar(args)
original = modo_sincrono(world, delta=0.05)
tm = client.get_trafficmanager(8000)
tm.set_synchronous_mode(True)

vehiculo = camara = None
try:
    vehiculo = crear_vehiculo(world)
    vehiculo.set_autopilot(True, tm.get_port())

    bp = world.get_blueprint_library().find("sensor.camera.rgb")
    bp.set_attribute("image_size_x", str(args.ancho))
    bp.set_attribute("image_size_y", str(args.alto))
    bp.set_attribute("fov", "90")
    # Montada sobre el cofre: 1.5 m adelante del centro y 2.4 m de alto.
    montaje = carla.Transform(carla.Location(x=1.5, z=2.4))
    camara = world.spawn_actor(bp, montaje, attach_to=vehiculo)

    cola = queue.Queue()
    camara.listen(cola.put)          # cada imagen nueva se mete a la cola

    if args.guardar:
        Path("salida_camara").mkdir(exist_ok=True)

    paso = 0
    while True:
        world.tick()                 # avanza un paso (0.05 s simulados)
        imagen = cola.get(timeout=5.0)
        seguir_con_camara(world, vehiculo)

        # raw_data viene como BGRA (4 canales de 8 bits)
        arreglo = np.frombuffer(imagen.raw_data, dtype=np.uint8)
        arreglo = arreglo.reshape((imagen.height, imagen.width, 4))[:, :, :3]
        cv2.imshow("Camara RGB (q para salir)", arreglo)

        if args.guardar and paso % 20 == 0:   # 20 pasos = 1 s simulado
            imagen.save_to_disk(f"salida_camara/{imagen.frame:06d}.png")
        paso += 1
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break
except KeyboardInterrupt:
    pass
finally:
    cv2.destroyAllWindows()
    destruir(client, [camara, vehiculo])
    tm.set_synchronous_mode(False)
    world.apply_settings(original)   # ¡importante! regresar al modo asíncrono
