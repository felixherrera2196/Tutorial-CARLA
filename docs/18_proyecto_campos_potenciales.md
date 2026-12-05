# 18. Proyecto · Línea base: campos potenciales

[⬅️ Anterior](17_proyecto_entorno.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 19. Escenarios](19_proyecto_escenarios.md)

---

## 🎯 Objetivo

- [ ] Entender el método de campos potenciales artificiales.
- [ ] Calibrar sus parámetros **una sola vez** y dejarlos fijos.
- [ ] Verlo funcionar y fallar en los escenarios.

Se programa antes que la red por dos razones: es rápido y sirve para **depurar el entorno**
(si el clásico hace algo raro, el problema está en el entorno, no en la red), y te da desde
el inicio la línea base que tu método tiene que superar.

---

## 🧠 El método

> 📘 La teoría completa, con figuras y ejercicios, está en el [capítulo 15](15_aprende_campos_potenciales.md).
> Aquí va el resumen y cómo usarlo en CARLA.

El vehículo sigue la suma de dos fuerzas:

- **Atracción** hacia la meta, de magnitud constante `k_att`, en la dirección `goal_angle`.
- **Repulsión** de cada sector con un obstáculo más cerca que `influence`:

$$
F_{rep,i} = k_{rep}\left(\frac{1}{d_i} - \frac{1}{d_0}\right)\frac{1}{d_i^2}
$$

aplicada en dirección contraria al centro del sector `i` (`d_i`: distancia normalizada del
sector; `d_0 = influence`).

```
            meta ●
                 ↑  atracción
     obstáculo ■ ←── repulsión
                 ↖
           fuerza total → dirección deseada → volante
```

- **Volante:** `clip(steer_gain · ángulo_de_la_fuerza / 90°, -1, 1)`.
- **Velocidad:** el objetivo baja cuando el frente (los 3 sectores centrales) se acerca a un
  obstáculo; un control proporcional decide entre acelerar y frenar.

### Parámetros (`PFConfig` en `potential_fields.py`)

| Parámetro | Inicial | Qué cambia |
|---|---|---|
| `k_att` | 1.0 | Qué tanto "jala" la meta |
| `k_rep` | 0.05 | Qué tanto empujan los obstáculos |
| `influence` | 0.35 (10.5 m) | Desde qué distancia empiezan a repeler |
| `steer_gain` | 1.5 | Qué tan brusco gira |
| `v_max`, `v_min` | 8, 2 m/s | Rango de velocidad |
| `slow_dist` | 0.3 (9 m) | Distancia al frente donde empieza a frenar |

### Debilidades conocidas (y por qué te convienen)

- **Mínimos locales:** atracción y repulsión se cancelan y el auto se detiene o da vueltas → `trampa_u`.
- **Oscilaciones en pasillos estrechos:** las dos paredes lo empujan alternadamente → `pasillo`.
- **Obstáculo justo al frente:** con sectores simétricos, la fuerza apunta hacia atrás y el
  lado de giro lo decide una diferencia mínima.

---

## 🛠️ Paso a paso

### Paso 1 · Míralo manejar

```bash
python proyecto/src/ver_individuo.py --metodo cp --escenario disperso --spawn 12
```

La cámara lo sigue desde arriba y la terminal muestra los sectores y la acción en cada paso.

### Paso 2 · Calibra (una sola vez)

Ajusta `PFConfig` en `potential_fields.py` mirando **solo** `abierto` y `disperso` (los
escenarios "fáciles"), hasta que en ambos llegue a la meta sin chocar:

| Si... | Prueba... |
|---|---|
| Choca de frente | Subir `k_rep` o `influence`; bajar `v_max` |
| Se aleja demasiado de los obstáculos o zigzaguea | Bajar `k_rep` o `steer_gain` |
| Va muy lento | Bajar `slow_dist` |

> ⚠️ **Regla de oro:** no calibres mirando `pasillo` ni `trampa_u`. Si ajustas el clásico
> para que pase la trampa, ya no estás midiendo el método, estás midiendo tu ajuste. En el
> artículo reporta los valores finales y que se calibraron en `abierto` y `disperso`.

### Paso 3 · Evaluación rápida

```bash
python proyecto/src/evaluar.py --metodo cp --escenarios abierto disperso pasillo trampa_u \
    --spawns 12 --episodios 3
```

```text
campos_potenciales spawn  12 abierto   ep  0: exito    avance   80.1 m  tiempo  11.3 s
campos_potenciales spawn  12 trampa_u  ep  0: atorado  avance   27.9 m  tiempo  12.4 s
...
Guardado en resultados/evaluacion/campos_potenciales.csv
```

Si se atora o choca en la `trampa_u`, ya tienes la motivación del artículo.

### Paso 4 · Graba la falla

```bash
python proyecto/src/ver_individuo.py --metodo cp --escenario trampa_u --spawn 12 --grabar
```

Guarda el episodio con el recorder (capítulo 9) para hacer la figura o el video después.

---

## ✅ Listo para continuar cuando

- El clásico llega a la meta en `abierto` y `disperso`.
- Anotaste los valores finales de `PFConfig`.
- Viste cómo se comporta en `pasillo` y `trampa_u`.

[⬅️ Anterior](17_proyecto_entorno.md) · [🏠 Inicio](../README.md) · [➡️ Siguiente: 19. Escenarios](19_proyecto_escenarios.md)
