# 3. Línea base: campos potenciales (`src/potential_fields.py`)

Se programa antes que la red neuronal por dos razones:
1. Es rápido de hacer y sirve para **depurar el entorno**. Si el clásico se comporta raro,
   el problema está en el entorno, no en la red.
2. Te da desde el inicio la línea base que tu método tiene que superar.

## 3.1 Idea

El vehículo se mueve siguiendo la suma de dos fuerzas:

- **Atracción** hacia la meta, de magnitud constante `k_att`, en la dirección `goal_angle`.
- **Repulsión** de cada sector con un obstáculo más cerca que `influence`:

$$
F_{rep,i} = k_{rep}\left(\frac{1}{d_i} - \frac{1}{d_0}\right)\frac{1}{d_i^2}
$$

  aplicada en dirección contraria al centro del sector `i`. Aquí `d_i` es la distancia
  normalizada del sector y `d_0 = influence`.

La dirección de la fuerza total da el ángulo deseado, y de ahí el volante:

```
volante = clip(steer_gain * ángulo / 90°, -1, 1)
```

La velocidad objetivo baja cuando el frente (los 3 sectores centrales) se acerca a un
obstáculo, y un control proporcional decide entre acelerar y frenar.

## 3.2 Parámetros

| Parámetro | Valor inicial | Qué cambia |
|---|---|---|
| `k_att` | 1.0 | Qué tanto "jala" la meta |
| `k_rep` | 0.05 | Qué tanto empujan los obstáculos |
| `influence` | 0.35 (10.5 m) | Desde qué distancia empiezan a repeler |
| `steer_gain` | 1.5 | Qué tan brusco gira |
| `v_max`, `v_min` | 8, 2 m/s | Rango de velocidad |
| `slow_dist` | 0.3 (9 m) | Distancia al frente donde empieza a frenar |

Ajústalos **una sola vez**, en los escenarios `abierto` y `disperso`, y luego déjalos
fijos para todos los experimentos. En el artículo reporta los valores finales y cómo
los elegiste.

## 3.3 Correrlo

```bash
python src/run_baseline.py --scenario disperso --episodes 5 --spawn 12
```

Imprime un resumen por episodio y guarda un CSV en `results/`.

## 3.4 Debilidades conocidas (y por qué te convienen)

Estas son las fallas clásicas de los campos potenciales. Diseñamos escenarios para
provocarlas, porque es donde la red puede mostrar ventaja:

- **Mínimos locales.** Cuando la atracción y la repulsión se cancelan, el vehículo se
  detiene o se queda dando vueltas. Pasa en la `trampa_u`.
- **Oscilaciones en pasillos estrechos.** La repulsión de las dos paredes hace que el
  auto zigzaguee. Pasa en el `pasillo`.
- **Obstáculo justo al frente.** Con sectores simétricos, la fuerza apunta hacia atrás
  y la dirección de giro la decide una diferencia mínima entre sectores.

Siguiente: [4. Escenarios](04-escenarios.md)
