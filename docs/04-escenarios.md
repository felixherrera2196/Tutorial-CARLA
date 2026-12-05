# 4. Escenarios (`src/scenarios.py`)

Cada obstáculo se define como `(adelante_m, lateral_m)` respecto al punto de salida.
Así el mismo escenario se puede reproducir en cualquier mapa y punto de salida.

| Escenario | Descripción | Qué pone a prueba |
|---|---|---|
| `abierto` | Sin obstáculos | Que el auto avance; medir velocidad |
| `disperso` | 4 obstáculos alternando de lado | Evasión básica |
| `pasillo` | Dos paredes separadas 4.8 m, de 25 a 55 m | Oscilaciones |
| `trampa_u` | "U" abierta hacia el auto a 26–35 m | Mínimos locales |

```
  disperso                pasillo               trampa_u
                                                 ███████
     ▪          65 m       █     █               █     █
        ▪       50 m       █     █               █     █
  ▪             35 m       █     █               █     █
     ▪          20 m       █     █
     ^                        ^                     ^
   salida                  salida                salida
```

## 4.1 Obstáculos

Se intenta usar, en orden, `static.prop.streetbarrier`, `static.prop.constructioncone` y
`static.prop.trafficcone01`. Si tu versión de CARLA no tiene ninguno, se usan vehículos
estacionados (sin física, para que no se muevan).

Para ver qué props tiene tu versión:

```python
import carla
w = carla.Client("localhost", 2000).get_world()
print([bp.id for bp in w.get_blueprint_library().filter("static.prop.*")])
```

Si un obstáculo choca con algo del mapa (banqueta, poste) no se coloca y aparece un
aviso. En ese caso prueba otro punto de salida.

## 4.2 Agregar tus propios escenarios

Agrega una entrada al diccionario `SCENARIOS`:

```python
SCENARIOS["zigzag"] = [(20, -1.5), (30, 1.5), (40, -1.5), (50, 1.5)]
```

Las funciones `_wall` y `_cross_wall` sirven para hacer paredes.

## 4.3 Protocolo sugerido para el artículo

- **Entrenamiento:** un mapa y punto de salida, escenarios `disperso` y `pasillo`.
- **Prueba:** otro punto de salida (o mapa) que nunca se usó para entrenar, y los cuatro
  escenarios, incluida la `trampa_u`.
- Repite cada combinación varias veces (por ejemplo 10) y reporta media y desviación
  estándar de: tasa de éxito, colisiones, avance, distancia recorrida y tiempo.

## 4.4 Siguiente paso

Con el entorno y la línea base funcionando, sigue la parte de neuroevolución:
una red pequeña (por ejemplo 5 o 6 entradas → 8 ocultas → 2 salidas `tanh`) cuyos pesos
busca un algoritmo genético o CMA-ES, con una aptitud basada en `info` (avance, choques,
atasco, velocidad).
