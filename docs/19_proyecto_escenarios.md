# 19. Proyecto · Escenarios de prueba (`scenarios.py`)

[⬅️ Anterior](18_proyecto_campos_potenciales.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 20. Neuroevolución](20_proyecto_neuroevolucion.md)

---

## 🎯 Objetivo

- [ ] Conocer los cuatro escenarios y qué pone a prueba cada uno.
- [ ] Entender el **ruido de obstáculos** para generalizar y para tener estadística.
- [ ] Saber agregar escenarios propios.

---

## 🧠 Los escenarios

Cada obstáculo se define como `(adelante_m, lateral_m)` respecto al punto de salida
(lateral positivo = derecha). Así el mismo escenario se reproduce en cualquier mapa.

| Escenario | Descripción | Qué pone a prueba | Uso |
|---|---|---|---|
| `abierto` | Sin obstáculos | Que avance hacia la meta | Entrenamiento y prueba |
| `disperso` | 4 obstáculos alternando de lado | Evasión básica | Entrenamiento y prueba |
| `pasillo` | Dos paredes separadas 4.8 m, de 25 a 55 m | Oscilaciones | Entrenamiento y prueba |
| `trampa_u` | "U" abierta hacia el auto a 26–35 m | **Mínimos locales** | **Solo prueba** |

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

### Obstáculos

Se intenta usar, en orden, `static.prop.streetbarrier`, `static.prop.constructioncone` y
`static.prop.trafficcone01`. Si tu versión no tiene ninguno, se usan vehículos estacionados
(sin física). Para ver qué props hay:

```python
print([bp.id for bp in world.get_blueprint_library().filter("static.prop.*")])
```

Si un obstáculo choca con algo del mapa (banqueta, poste) no se coloca y aparece un aviso:
prueba otro punto de salida.

### Ruido de obstáculos

`reset(escenario, seed=n)` mueve un poco los obstáculos de forma **reproducible**:

- Todo el escenario se desplaza junto (σ = 1 m adelante, 0.4 m lateral), para que las paredes no se abran.
- Cada pieza se mueve además un poco (σ = 0.1 m y 0.05 m).

Se usa para dos cosas:

| Dónde | Para qué |
|---|---|
| Entrenamiento (`entrenar.py --ruido`) | La semilla cambia cada generación: la red no puede memorizar posiciones exactas |
| Evaluación (`evaluar.py`) | Episodio 0 exacto + episodios 1–9 con semilla = número de episodio: **los dos métodos ven exactamente los mismos casos** |

---

## 🛠️ Paso a paso

### Paso 1 · Mira cada escenario

```bash
for e in abierto disperso pasillo trampa_u; do
  python proyecto/src/ver_individuo.py --metodo cp --escenario $e --spawn 12
done
```

### Paso 2 · Mira el ruido

```bash
python proyecto/src/ver_individuo.py --metodo cp --escenario disperso --spawn 12 --semilla 1
python proyecto/src/ver_individuo.py --metodo cp --escenario disperso --spawn 12 --semilla 2
```

Los obstáculos quedan en posiciones ligeramente distintas, y siempre las mismas para cada semilla.

### Paso 3 · Agrega tus escenarios

En `proyecto/src/scenarios.py`:

```python
SCENARIOS["zigzag"] = [(20, -1.5), (30, 1.5), (40, -1.5), (50, 1.5)]
SCENARIOS["muro_parcial"] = _cross_wall(30.0, -4.5, 1.5)   # deja libre solo la derecha
```

`_wall(desde, hasta, lateral)` hace una pared a lo largo y `_cross_wall(adelante, desde, hasta)`
una pared atravesada.

---

## ✅ Listo para continuar cuando

- Viste los cuatro escenarios en tu punto de salida de entrenamiento **y** en el de prueba,
  y todos los obstáculos se colocaron sin avisos.

[⬅️ Anterior](18_proyecto_campos_potenciales.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 20. Neuroevolución](20_proyecto_neuroevolucion.md)
