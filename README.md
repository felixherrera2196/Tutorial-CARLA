# Tutorial CARLA: evasión de obstáculos con LiDAR

Guía paso a paso para montar, en **CARLA 1.0** sobre **Ubuntu 24.04**, un entorno de
evasión de obstáculos con LiDAR y comparar un controlador clásico (campos potenciales)
contra una red neuronal entrenada con algoritmos evolutivos.

## Contenido

1. [Instalación de CARLA 1.0 en Ubuntu 24.04](docs/01-instalacion.md)
2. [Entorno base: LiDAR por sectores, colisiones y fin de episodio](docs/02-entorno.md)
3. [Línea base: campos potenciales](docs/03-campos-potenciales.md)
4. [Escenarios de prueba](docs/04-escenarios.md)

## Estructura

```
src/
  carla_env.py           Entorno: vehículo, LiDAR, colisión, obstáculos, observación
  lidar_utils.py         Nube de puntos -> distancias por sector (sin CARLA)
  potential_fields.py    Controlador de campos potenciales (sin CARLA)
  scenarios.py           Definición y colocación de obstáculos
  run_baseline.py        Corre campos potenciales y guarda resultados en CSV
  check_speed.py         Mide pasos por segundo de la simulación
  buscar_spawn_recto.py  Busca puntos de salida con calle recta
tests/
  test_sin_simulador.py  Pruebas de sectores y campos potenciales sin CARLA
```

## Inicio rápido

```bash
# 1. Servidor (en otra terminal)
cd ~/carla && ./CarlaUnreal.sh -RenderOffScreen

# 2. Entorno de Python
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
pip install carla==1.0          # o el wheel de ~/carla/PythonAPI/carla/dist/

# 3. Pruebas sin simulador
python tests/test_sin_simulador.py

# 4. Elegir punto de salida y medir velocidad
python src/buscar_spawn_recto.py
python src/check_speed.py --spawn <N> --no-render

# 5. Línea base
python src/run_baseline.py --scenario disperso --episodes 5 --spawn <N>
```

## Observación y acción

| | Contenido |
|---|---|
| Observación | 5 sectores del LiDAR `[0,1]`, ángulo a la meta `[-1,1]`, distancia a la meta, velocidad |
| Acción | `(acel, volante)` en `[-1,1]`; acel < 0 es freno; volante > 0 es derecha |
