"""Utilidades compartidas por el entrenamiento y la evaluación."""

from carla_env import CarlaEnv


def correr_episodio(env: CarlaEnv, controlador, escenario: str, semilla=None, spawn=None) -> dict:
    """Corre un episodio completo y devuelve el `info` final.

    controlador: cualquier objeto con un método act(obs) -> (acel, volante).
    """
    obs = env.reset(escenario, seed=semilla, spawn_index=spawn)
    done = False
    info = {}
    while not done:
        obs, done, info = env.step(controlador.act(obs))
    return info


def resultado(info: dict) -> str:
    if info["success"]:
        return "exito"
    if info["collision"]:
        return "choque"
    if info["stuck"]:
        return "atorado"
    return "tiempo"
