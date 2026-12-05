"""Conversión de la nube de puntos del LiDAR a distancias por sectores.

No depende de CARLA, así que se puede probar sin el simulador.

Convención de ejes (la de Unreal Engine / CARLA, marco del sensor):
    x hacia adelante, y hacia la derecha, z hacia arriba.
Por eso un ángulo positivo significa "a la derecha", igual que el volante
(steer > 0 gira a la derecha).
"""

import numpy as np


def sector_centers(n_sectors: int = 5, fov_deg: float = 180.0) -> np.ndarray:
    """Ángulo central (en radianes) de cada sector, de izquierda a derecha."""
    width = fov_deg / n_sectors
    centers_deg = -fov_deg / 2 + width * (np.arange(n_sectors) + 0.5)
    return np.radians(centers_deg)


def points_to_sectors(
    points: np.ndarray,
    max_range: float,
    n_sectors: int = 5,
    fov_deg: float = 180.0,
    sensor_height: float = 0.8,
    ground_margin: float = 0.3,
    self_box: tuple | None = None,
) -> np.ndarray:
    """Distancia mínima normalizada [0, 1] por sector.

    points: arreglo (N, 4) con x, y, z, intensidad en el marco del sensor.
    max_range: alcance del LiDAR en metros (se usa para normalizar).
    sensor_height: altura del sensor sobre el piso, para quitar el suelo.
    ground_margin: todo punto a menos de esta altura sobre el piso se ignora.
    self_box: (cx, cy, hx, hy) caja del propio vehículo en el marco del
        sensor, para no detectarse a sí mismo.

    Devuelve un arreglo de tamaño n_sectors, ordenado de izquierda a derecha.
    1.0 significa "libre hasta el alcance máximo".
    """
    result = np.ones(n_sectors, dtype=np.float32)
    if points is None or len(points) == 0:
        return result

    x, y, z = points[:, 0], points[:, 1], points[:, 2]

    # 1) Quitar el suelo (y cualquier cosa muy baja, como banquetas).
    mask = z > (-sensor_height + ground_margin)

    # 2) Quitar los puntos que caen sobre el propio vehículo.
    if self_box is not None:
        cx, cy, hx, hy = self_box
        inside = (np.abs(x - cx) < hx) & (np.abs(y - cy) < hy)
        mask &= ~inside

    x, y = x[mask], y[mask]
    if len(x) == 0:
        return result

    # 3) Quedarse solo con el campo de visión de interés.
    ang = np.degrees(np.arctan2(y, x))
    in_fov = np.abs(ang) <= fov_deg / 2
    x, y, ang = x[in_fov], y[in_fov], ang[in_fov]
    if len(x) == 0:
        return result

    # 4) Distancia horizontal y sector de cada punto.
    dist = np.hypot(x, y)
    width = fov_deg / n_sectors
    idx = np.floor((ang + fov_deg / 2) / width).astype(int)
    idx = np.clip(idx, 0, n_sectors - 1)

    mins = np.full(n_sectors, max_range, dtype=np.float32)
    np.minimum.at(mins, idx, dist.astype(np.float32))
    return np.clip(mins / max_range, 0.0, 1.0)
