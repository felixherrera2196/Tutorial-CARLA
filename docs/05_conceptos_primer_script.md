# 5. Conceptos clave y tu primer script

[⬅️ Anterior](04_primer_recorrido.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 6. Sensores](06_sensores.md)

---

## 🎯 Objetivo

- [ ] Entender **Client, World, Map, Blueprint, Actor y Transform**.
- [ ] Conectarte desde Python y explorar el mundo.
- [ ] Crear un vehículo, activarle el piloto automático, seguirlo con la cámara y destruirlo.

---

## 🧠 Los conceptos de CARLA

Piensa en CARLA como un **set de filmación** 🎬:

| En el set | En CARLA | Qué es |
|---|---|---|
| El productor que da órdenes | `carla.Client` | Tu conexión con el servidor |
| El set completo | `carla.World` | Todo lo que existe: actores, clima, configuración |
| El plano del set | `carla.Map` | Las calles, carriles y puntos de salida |
| El catálogo de utilería | `BlueprintLibrary` | Los "moldes" de todo lo que se puede crear |
| Un molde del catálogo | `ActorBlueprint` | Ej. `vehicle.lincoln.mkz`, `sensor.lidar.ray_cast` |
| Un actor o un objeto en escena | `carla.Actor` | Algo creado a partir de un molde: un auto, un sensor, un peatón |
| La marca en el piso donde se para | `carla.Transform` | Posición (`Location`) + orientación (`Rotation`) |
| La cámara del director | Espectador (*spectator*) | La vista de la ventana del servidor |

```mermaid
flowchart LR
    C[Client] -->|get_world| W[World]
    W -->|get_map| M[Map]
    W -->|get_blueprint_library| B[BlueprintLibrary]
    B -->|find / filter| BP[Blueprint]
    BP -->|world.spawn_actor + Transform| A[Actor]
    W -->|get_spectator| S[Espectador]
```

### Coordenadas

CARLA usa el sistema de Unreal Engine, en **metros** y **grados**:

- `x` adelante, `y` **a la derecha**, `z` arriba (sistema de mano izquierda).
- `yaw` es el giro horizontal; positivo gira **a la derecha** visto desde arriba.
- En el control del vehículo, `steer > 0` también gira **a la derecha**.

> ⚠️ **ROS usa otra convención** (`y` a la izquierda). La interfaz de ROS 2 de CARLA hace la
> conversión, pero cuando mezcles datos de la API de Python con ROS, revisa los signos.

### El ciclo de vida de un actor

1. Pedir el *blueprint* al catálogo y ajustar sus atributos.
2. Crearlo con `world.spawn_actor(bp, transform)` (o `try_spawn_actor`, que devuelve `None` si hay choque).
3. Usarlo.
4. **Destruirlo** con `actor.destroy()`.

> ⚠️ **Lo que creas, lo destruyes.** Si tu script termina sin destruir sus actores, siguen
> en el mundo. Por eso todos los ejemplos usan `try ... finally`.

---

## 🛠️ Paso a paso

Servidor corriendo en la **🖥️ Terminal 1**. En la **🖥️ Terminal 2**:

```bash
cd Tutorial-CARLA
source ~/carla_venv/bin/activate
```

### Paso 1 · Explora el mundo

```bash
python python/01_hola_carla.py
```

Imprime la versión, el mapa, los mapas disponibles, cuántos puntos de salida hay y qué
sensores existen. Lo esencial del código:

```python
import carla

client = carla.Client("localhost", 2000)
client.set_timeout(30.0)              # segundos de espera antes de dar error
world = client.get_world()

print(world.get_map().name)
print(len(world.get_map().get_spawn_points()), "puntos de salida")

lib = world.get_blueprint_library()
print([bp.id for bp in lib.filter("sensor.*")])
```

Para cargar otro mapa: `python python/01_hola_carla.py --mapa Town03_Opt`.

### Paso 2 · Tu primer vehículo

```bash
python python/02_primer_vehiculo.py
```

Mira la ventana del servidor: aparece un auto, la cámara se pone detrás y lo sigue mientras
maneja solo. Al terminar (30 s o `Ctrl + C`) el auto desaparece.

El corazón del script:

```python
lib = world.get_blueprint_library()
bp = lib.filter("vehicle.lincoln.*")[0]       # un molde de auto
bp.set_attribute("role_name", "hero")          # "hero" = el vehículo principal

punto = world.get_map().get_spawn_points()[0]  # dónde aparece
vehiculo = world.spawn_actor(bp, punto)

tm = client.get_trafficmanager(8000)           # el "chofer" automático de CARLA
vehiculo.set_autopilot(True, tm.get_port())

try:
    while True:
        world.wait_for_tick()                  # espera al siguiente paso del simulador
        # ... colocar el espectador detrás del auto ...
finally:
    vehiculo.destroy()
```

> 🤔 **¿Qué es el Traffic Manager?** Es un módulo de CARLA que maneja los autos con
> piloto automático: sigue carriles, respeta semáforos y evita choques. Lo vemos a fondo
> en el capítulo 9.

### Paso 3 · Seguir al auto con la cámara

El espectador es un actor más. Para ponerlo detrás del vehículo
(función `seguir_con_camara` de `python/carla_comun.py`):

```python
tf = vehiculo.get_transform()
atras = tf.get_forward_vector() * -8.0                 # 8 m hacia atrás
pos = tf.location + atras + carla.Location(z=3.0)      # y 3 m arriba
world.get_spectator().set_transform(
    carla.Transform(pos, carla.Rotation(pitch=-15, yaw=tf.rotation.yaw)))
```

### Paso 4 · Las funciones comunes

Para no repetir código, los ejemplos usan `python/carla_comun.py`:

| Función | Qué hace |
|---|---|
| `argumentos()` | Opciones `--host`, `--port`, `--mapa` |
| `conectar(args)` | Devuelve `client, world` con un mensaje claro si no hay servidor |
| `crear_vehiculo(world)` | Crea un auto en un punto de salida libre |
| `seguir_con_camara(world, actor)` | Pone el espectador detrás del actor |
| `modo_sincrono(world)` | Activa el modo síncrono (capítulo 7) |
| `destruir(client, actores)` | Destruye una lista de actores |

---

## 🧪 Retos

- ⭐ Cambia `02_primer_vehiculo.py` para crear un auto **rojo**. Pista: muchos blueprints
  de vehículo tienen el atributo `color` (`bp.set_attribute("color", "255,0,0")`).
- ⭐⭐ Crea **5 autos** en puntos de salida distintos, todos con piloto automático, y haz
  que la cámara siga al primero.
- ⭐⭐⭐ Haz que la cámara cambie de auto cada 10 segundos.

---

## ✅ Listo para continuar cuando

- Puedes explicar la diferencia entre un **blueprint** y un **actor**.
- Creaste, seguiste y destruiste un vehículo desde Python.

[⬅️ Anterior](04_primer_recorrido.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 6. Sensores](06_sensores.md)
