"""Red neuronal pequeña + algoritmo genético para buscar sus pesos.

No depende de CARLA, así que se puede probar sin el simulador.

La red recibe los sectores del LiDAR (y opcionalmente el ángulo a la meta) y
devuelve (acelerador/freno, volante), ambos en [-1, 1] gracias a tanh.
"""

from dataclasses import dataclass

import numpy as np


# ---------------------------------------------------------------------- #
# Entrada de la red
# ---------------------------------------------------------------------- #
def vector_entrada(obs: dict, usar_meta: bool = True) -> np.ndarray:
    """Convierte la observación del entorno en el vector de entrada de la red."""
    x = list(obs["sectors"])
    if usar_meta:
        x.append(obs["goal_angle"])
    return np.asarray(x, dtype=np.float32)


# ---------------------------------------------------------------------- #
# Red neuronal
# ---------------------------------------------------------------------- #
class RedNeuronal:
    """Perceptrón multicapa con tanh en todas las capas.

    capas = (entradas, ocultas..., salidas), por ejemplo (6, 8, 2).
    Todos los pesos y sesgos viven en un solo vector: el "genoma".
    """

    def __init__(self, capas=(6, 8, 2), usar_meta: bool = True, genoma=None):
        self.capas = tuple(capas)
        self.usar_meta = usar_meta
        self.formas = list(zip(self.capas[:-1], self.capas[1:]))
        self.n_genes = sum(a * b + b for a, b in self.formas)
        self.params = []
        if genoma is not None:
            self.set_genoma(genoma)

    def set_genoma(self, genoma):
        genoma = np.asarray(genoma, dtype=np.float32)
        if genoma.size != self.n_genes:
            raise ValueError(f"El genoma tiene {genoma.size} genes y la red necesita {self.n_genes}")
        self.params, i = [], 0
        for a, b in self.formas:
            W = genoma[i:i + a * b].reshape(a, b)
            i += a * b
            bias = genoma[i:i + b]
            i += b
            self.params.append((W, bias))
        return self

    def __call__(self, x):
        for W, b in self.params:
            x = np.tanh(x @ W + b)
        return x

    def act(self, obs: dict) -> tuple[float, float]:
        salida = self(vector_entrada(obs, self.usar_meta))
        return float(salida[0]), float(salida[1])


# ---------------------------------------------------------------------- #
# Algoritmo genético
# ---------------------------------------------------------------------- #
@dataclass
class ConfigAG:
    poblacion: int = 30
    elite: int = 2               # los mejores pasan intactos
    torneo: int = 3              # tamaño del torneo de selección
    prob_cruce: float = 0.8
    prob_mutacion: float = 0.15  # probabilidad de mutar cada gen
    sigma: float = 0.3           # desviación de la mutación gaussiana
    sigma_min: float = 0.02
    decaimiento: float = 0.98    # sigma se multiplica por esto cada generación
    rango_inicial: float = 1.0   # genes iniciales uniformes en [-r, r]
    semilla: int = 0


class AlgoritmoGenetico:
    """AG generacional con elitismo, torneo, cruce uniforme y mutación gaussiana."""

    def __init__(self, n_genes: int, cfg: ConfigAG | None = None):
        self.cfg = cfg or ConfigAG()
        c = self.cfg
        self.n_genes = n_genes
        self.rng = np.random.default_rng(c.semilla)
        self.poblacion = self.rng.uniform(-c.rango_inicial, c.rango_inicial,
                                          (c.poblacion, n_genes)).astype(np.float32)
        self.sigma = c.sigma
        self.generacion = 0

    def _torneo(self, aptitudes):
        idx = self.rng.choice(len(aptitudes), size=self.cfg.torneo, replace=False)
        return self.poblacion[idx[np.argmax(aptitudes[idx])]]

    def _cruce(self, p1, p2):
        if self.rng.random() < self.cfg.prob_cruce:
            mascara = self.rng.random(self.n_genes) < 0.5
            return np.where(mascara, p1, p2)
        return p1.copy()

    def _mutar(self, hijo):
        mascara = self.rng.random(self.n_genes) < self.cfg.prob_mutacion
        hijo = hijo + mascara * self.rng.normal(0.0, self.sigma, self.n_genes)
        return hijo.astype(np.float32)

    def siguiente_generacion(self, aptitudes):
        """Recibe la aptitud de cada individuo de la población actual y la reemplaza."""
        aptitudes = np.asarray(aptitudes, dtype=np.float64)
        c = self.cfg
        orden = np.argsort(-aptitudes)
        nueva = [self.poblacion[i].copy() for i in orden[:c.elite]]
        while len(nueva) < c.poblacion:
            hijo = self._cruce(self._torneo(aptitudes), self._torneo(aptitudes))
            nueva.append(self._mutar(hijo))
        self.poblacion = np.stack(nueva)
        self.sigma = max(c.sigma_min, self.sigma * c.decaimiento)
        self.generacion += 1

    # Guardar y continuar un entrenamiento interrumpido
    def estado(self) -> dict:
        return {"poblacion": self.poblacion, "sigma": self.sigma, "generacion": self.generacion,
                "rng": self.rng.bit_generator.state}

    def cargar_estado(self, est: dict):
        self.poblacion = np.asarray(est["poblacion"], dtype=np.float32)
        self.sigma = float(est["sigma"])
        self.generacion = int(est["generacion"])
        self.rng.bit_generator.state = est["rng"]


# ---------------------------------------------------------------------- #
# Función de aptitud
# ---------------------------------------------------------------------- #
@dataclass
class ConfigAptitud:
    peso_avance: float = 1.0       # puntos por metro avanzado hacia la meta
    premio_exito: float = 100.0    # llegar a la meta
    peso_rapidez: float = 1.0      # puntos por segundo que sobran al llegar
    castigo_choque: float = 50.0
    castigo_atasco: float = 30.0
    castigo_lento: float = 20.0    # velocidad media menor a v_minima
    v_minima: float = 2.0          # m/s


def aptitud_episodio(info: dict, max_seconds: float, cfg: ConfigAptitud | None = None) -> float:
    """Aptitud de un episodio a partir del `info` final que devuelve el entorno."""
    c = cfg or ConfigAptitud()
    a = c.peso_avance * max(info["progress"], 0.0)
    if info["success"]:
        a += c.premio_exito + c.peso_rapidez * max(max_seconds - info["time"], 0.0)
    if info["collision"]:
        a -= c.castigo_choque
    if info["stuck"]:
        a -= c.castigo_atasco
    if info["time"] > 0 and info["progress"] / info["time"] < c.v_minima:
        a -= c.castigo_lento
    return float(a)
