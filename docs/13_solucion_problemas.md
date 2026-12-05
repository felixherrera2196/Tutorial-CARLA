# 13. Solución de problemas

[⬅️ Anterior](12_ros2_nodos.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: Proyecto 14. Planteamiento](14_proyecto_planteamiento.md)

---

Primero corre siempre `bash scripts/00_verificar_sistema.sh`: muchas veces el problema
aparece ahí.

## El servidor

| Síntoma | Causa probable | Solución |
|---|---|---|
| `CarlaUnreal.sh` se cierra al instante | Driver o Vulkan | `nvidia-smi` y `vulkaninfo --summary` (capítulo 1) |
| Pantalla negra o parpadeo (laptop) | Dibuja con la gráfica integrada | `sudo prime-select nvidia && sudo reboot` |
| `Permission denied` al lanzar | Disco externo o sin permiso de ejecución | Mueve CARLA al disco interno; `chmod +x ~/carla/CarlaUnreal.sh` |
| Muy lento, ventilador al máximo | Calidad Epic en GPU de 8 GB | `-quality-level=Low` y `-RenderOffScreen` |
| `Out of video memory` | VRAM insuficiente | Calidad baja, un solo servidor, cierra otras apps de GPU |
| La primera vez tarda muchísimo | Compila *shaders* | Espera; las siguientes veces es más rápido |
| Se congela después de correr un script | El script dejó el **modo síncrono** activo | Reinicia el servidor; en tus scripts usa `try/finally` con `world.apply_settings(original)` |
| Puerto ocupado | Quedó otro servidor abierto | `pkill -f CarlaUnreal` y vuelve a lanzar |

## El cliente de Python

| Síntoma | Causa probable | Solución |
|---|---|---|
| `ModuleNotFoundError: No module named 'carla'` | Venv no activado o cliente no instalado | `source ~/carla_venv/bin/activate`; capítulo 3 |
| `time-out of 30000ms while waiting for the simulator` | Servidor apagado, cargando, o en otro puerto | Espera a que cargue; revisa `--port` |
| Aviso de versión distinta | Cliente y servidor de versiones diferentes | Instala el *wheel* de `~/carla/PythonAPI/carla/dist` |
| `RuntimeError: Spawn failed because of collision` | El punto de salida está ocupado | Usa `try_spawn_actor` y otro punto |
| `blueprint not found` | El nombre cambió en esta versión | Lista los disponibles: `lib.filter("vehicle.*")` |
| `queue.Empty` esperando un sensor | El sensor no se creó o el mundo no avanza | En modo síncrono llama `world.tick()` antes de `cola.get()` |
| Las cámaras no dan imagen | Modo `no_rendering_mode` activo | Las cámaras necesitan render; el LiDAR no |
| `manual_control.py` falla con pygame | Falta pygame (o pygame-ce en Python ≥ 3.14) | `pip install -r ~/carla/PythonAPI/examples/requirements.txt` |
| Autos con piloto automático congelados en modo síncrono | El Traffic Manager no sabe que es síncrono | `tm.set_synchronous_mode(True)` |
| Quedan actores "fantasma" de un script anterior | El script se cerró sin destruirlos | Reinicia el servidor o destruye con `world.get_actors().filter("vehicle.*")` |

## ROS 2

| Síntoma | Causa probable | Solución |
|---|---|---|
| No aparece ningún topic `/carla/...` | Servidor sin `--ros2`, o ningún sensor con `enable_for_ros()` | Lanza con `--ros2` y corre `python/10_ros2_ego.py` |
| Topics aparecen pero `echo` no muestra nada | QoS o middleware incompatible | Prueba `--rmw=cyclonedds` + `RMW_IMPLEMENTATION=rmw_cyclonedds_cpp` |
| Solo `/clock` y nada más | Distinto `ROS_DOMAIN_ID` | Lanza el servidor con `--ros-domain-id=$ROS_DOMAIN_ID` |
| RViz2 no muestra la nube de puntos | *Fixed Frame* equivocado o sin `use_sim_time` | Mira el `frame_id` con `ros2 topic echo /tf --once` |
| Los sectores izquierda/derecha salen al revés | Mezcla de convenciones de ejes | En ROS `y` es izquierda; en la API de Python, derecha |
| `colcon build` usa el Python del venv | Compilaste con el venv activo | Abre una terminal nueva sin el venv |

## Para pedir ayuda

Si nada funciona, junta esta información antes de preguntar (en el
[foro de CARLA](https://github.com/carla-simulator/carla/discussions) o en un *issue*):

```bash
bash scripts/00_verificar_sistema.sh > diagnostico.txt 2>&1
nvidia-smi >> diagnostico.txt
python -c "import carla; print(carla.Client('localhost',2000).get_client_version())" >> diagnostico.txt
```

Y el mensaje de error **completo** (no solo la última línea).

[⬅️ Anterior](12_ros2_nodos.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: Proyecto 14. Planteamiento](14_proyecto_planteamiento.md)
