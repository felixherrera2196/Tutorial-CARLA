# 4. Primer recorrido con los ejemplos oficiales (sin programar)

[⬅️ Anterior](03_entorno_python.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 5. Conceptos y primer script](05_conceptos_primer_script.md)

---

## 🎯 Objetivo

- [ ] Manejar un auto con el teclado (`manual_control.py`).
- [ ] Llenar la ciudad de tráfico y peatones (`generate_traffic.py`).
- [ ] Cambiar el clima y el mapa.

Todo con scripts que **ya vienen con CARLA**, para ver de qué es capaz antes de programar.

---

## 🛠️ Paso a paso

Siempre con dos terminales como mínimo:

- **🖥️ Terminal 1:** servidor (`bash scripts/03_lanzar_carla.sh`).
- **🖥️ Terminal 2, 3, ...:** `source ~/carla_venv/bin/activate` y luego el script.

### Paso 1 · Maneja un auto

**🖥️ Terminal 2:**

```bash
cd ~/carla/PythonAPI/examples
python manual_control.py
```

Se abre una ventana de *pygame* con la vista desde el auto.

| Tecla | Acción |
|---|---|
| `W` / `S` | Acelerar / frenar |
| `A` / `D` | Girar |
| `Q` | Reversa |
| `Espacio` | Freno de mano |
| `P` | Piloto automático on/off |
| `Tab` | Cambiar posición de la cámara |
| `` ` `` o `N` | Cambiar de sensor (RGB, profundidad, segmentación, **LiDAR**, ...) |
| `C` | Cambiar el clima |
| `Backspace` | Cambiar de vehículo |
| `H` | Ayuda con todas las teclas |
| `Esc` | Salir |

> 💡 Presiona `N` varias veces hasta ver el **LiDAR**: es la nube de puntos vista desde arriba.
> Es el sensor que usaremos en el proyecto.

### Paso 2 · Tráfico y peatones

Deja `manual_control.py` abierto y en la **🖥️ Terminal 3**:

```bash
cd ~/carla/PythonAPI/examples
python generate_traffic.py -n 40 -w 30
```

Crea 40 vehículos y 30 peatones con piloto automático. Regresa a la ventana del auto y
maneja entre el tráfico. `Ctrl + C` en la Terminal 3 los destruye.

### Paso 3 · Clima dinámico

**🖥️ Terminal 4:**

```bash
cd ~/carla/PythonAPI/examples
python dynamic_weather.py
```

El sol, las nubes y la lluvia cambian con el tiempo.

### Paso 4 · Cambiar de mapa

El script `config.py` cambia la configuración del servidor sin reiniciarlo:

```bash
cd ~/carla/PythonAPI/util
python config.py --list            # mapas disponibles
python config.py --map Town03_Opt  # cambiar de mapa
python config.py --weather HardRainNoon
```

> 💡 Si `config.py` no está en `PythonAPI/util`, búscalo con `find ~/carla/PythonAPI -name config.py`.

> 🤔 **¿Qué es `_Opt`?** Los mapas "optimizados" se dividen en **capas** (edificios,
> árboles, postes, ...) que se pueden quitar para ahorrar recursos. Town01 a Town07 se
> cargan con ese nombre (`Town03_Opt`).

### Paso 5 · ¿Qué mapa usar?

| Mapa | Descripción |
|---|---|
| Town10HD | Ciudad céntrica detallada (la de inicio) |
| Town01, Town02 | Pueblos pequeños con intersecciones en T |
| Town03 | Ciudad con glorieta, túnel y pasos a desnivel |
| Town04 | Autopista en forma de 8 alrededor de un pueblo |
| Town05 | Cuadrícula con varios carriles |
| Town06, Town07 | Autopistas largas / zona rural |
| Town11, 12, 13, 15 | Mapas grandes (*Large Maps*) |
| Mine_01 | Mina a cielo abierto (fuera de carretera) |

---

## 🧪 Retos

- ⭐ Maneja de un extremo a otro de Town10HD sin chocar con el tráfico de `generate_traffic.py`.
- ⭐ Con `manual_control.py`, cambia al sensor de **segmentación semántica**. ¿Qué color tienen los autos? ¿Y la calle?
- ⭐⭐ Cambia a `Town04_Opt` y encuentra la autopista. Activa el piloto automático (`P`) y mira cómo cambia de carril.

---

## ✅ Listo para continuar cuando

- Manejaste un auto, viste el LiDAR, generaste tráfico y cambiaste de mapa.

[⬅️ Anterior](03_entorno_python.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 5. Conceptos y primer script](05_conceptos_primer_script.md)
