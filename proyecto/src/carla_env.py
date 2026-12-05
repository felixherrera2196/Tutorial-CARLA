"""Entorno base para evasión de obstáculos en CARLA 1.0.

Lo usan los dos métodos (campos potenciales y neuroevolución), así ambos
reciben exactamente la misma información y la comparación es justa.

Uso típico:
    env = CarlaEnv(EnvConfig(no_rendering=True))
    obs = env.reset("disperso")
    done = False
    while not done:
        obs, done, info = env.step((0.5, 0.0))   # (acelerador/freno, volante)
    env.close()
"""

import math
import queue
from collections import deque
from dataclasses import dataclass

import numpy as np
import carla

from lidar_utils import points_to_sectors
from scenarios import SCENARIOS, jitter_layout, spawn_obstacles


@dataclass
class EnvConfig:
    # Conexión
    host: str = "localhost"
    port: int = 2000
    timeout: float = 20.0
    map_name: str | None = None      # None = usar el mapa que ya está cargado
    # Simulación
    fixed_delta: float = 0.05        # 20 Hz
    no_rendering: bool = False       # True = más rápido; el LiDAR no necesita render
    # Vehículo y episodio
    vehicle_filters: tuple = ("vehicle.lincoln.*", "vehicle.dodge.*", "vehicle.mini.*")
    spawn_index: int = 0             # usa buscar_spawn_recto.py para elegirlo
    goal_distance: float = 80.0      # metros hacia adelante desde la salida
    max_seconds: float = 40.0
    stuck_seconds: float = 4.0       # si en este tiempo...
    stuck_min_distance: float = 1.0  # ...no avanzó esta distancia, está atorado
    # LiDAR
    lidar_range: float = 30.0
    lidar_height: float = 0.8
    lidar_channels: int = 16
    lidar_upper_fov: float = 2.0
    lidar_lower_fov: float = -8.0
    lidar_points_per_second: int = 300000
    ground_margin: float = 0.3
    n_sectors: int = 5
    sector_fov: float = 180.0


class CarlaEnv:
    def __init__(self, cfg: EnvConfig | None = None):
        self.cfg = cfg or EnvConfig()
        c = self.cfg

        self.client = carla.Client(c.host, c.port)
        self.client.set_timeout(c.timeout)
        self.world = self.client.load_world(c.map_name) if c.map_name else self.client.get_world()

        # Modo síncrono: el simulador solo avanza cuando nosotros llamamos tick().
        self._original_settings = self.world.get_settings()
        settings = self.world.get_settings()
        settings.synchronous_mode = True
        settings.fixed_delta_seconds = c.fixed_delta
        settings.no_rendering_mode = c.no_rendering
        self.world.apply_settings(settings)

        self.map = self.world.get_map()
        self.bp_lib = self.world.get_blueprint_library()
        self.spawn_points = self.map.get_spawn_points()

        self.vehicle = None
        self.lidar = None
        self.collision_sensor = None
        self.obstacles = []
        self._lidar_queue: queue.Queue = queue.Queue()
        self._collided = False
        self._collision_with = None

    # ------------------------------------------------------------------ #
    # Creación de actores
    # ------------------------------------------------------------------ #
    def _vehicle_blueprint(self):
        for pattern in self.cfg.vehicle_filters:
            found = self.bp_lib.filter(pattern)
            if found:
                bp = found[0]
                break
        else:
            bp = [b for b in self.bp_lib.filter("vehicle.*")
                  if b.has_attribute("number_of_wheels")
                  and b.get_attribute("number_of_wheels").as_int() == 4][0]
        if bp.has_attribute("role_name"):
            bp.set_attribute("role_name", "hero")
        return bp

    def _lidar_blueprint(self):
        c = self.cfg
        bp = self.bp_lib.find("sensor.lidar.ray_cast")
        bp.set_attribute("range", str(c.lidar_range))
        bp.set_attribute("channels", str(c.lidar_channels))
        bp.set_attribute("upper_fov", str(c.lidar_upper_fov))
        bp.set_attribute("lower_fov", str(c.lidar_lower_fov))
        bp.set_attribute("points_per_second", str(c.lidar_points_per_second))
        # Una vuelta completa por tick, para tener 360° en cada observación.
        bp.set_attribute("rotation_frequency", str(1.0 / c.fixed_delta))
        return bp

    def _on_collision(self, event):
        self._collided = True
        self._collision_with = event.other_actor.type_id

    def _destroy_actors(self):
        for sensor in (self.lidar, self.collision_sensor):
            if sensor is not None and sensor.is_alive:
                sensor.stop()
        actors = [a for a in (self.lidar, self.collision_sensor, self.vehicle, *self.obstacles)
                  if a is not None]
        if actors:
            self.client.apply_batch_sync([carla.command.DestroyActor(a) for a in actors], True)
        self.vehicle = self.lidar = self.collision_sensor = None
        self.obstacles = []

    # ------------------------------------------------------------------ #
    # Ciclo de simulación
    # ------------------------------------------------------------------ #
    def _tick(self):
        """Avanza un paso y devuelve la medición del LiDAR de ese mismo paso."""
        frame = self.world.tick()
        while True:
            data = self._lidar_queue.get(timeout=5.0)
            if data.frame >= frame:
                return data

    def _observation(self, lidar_data) -> dict:
        c = self.cfg
        pts = np.frombuffer(lidar_data.raw_data, dtype=np.float32).reshape(-1, 4)

        bb = self.vehicle.bounding_box
        self_box = (bb.location.x, bb.location.y, bb.extent.x + 0.3, bb.extent.y + 0.3)
        sectors = points_to_sectors(pts, c.lidar_range, c.n_sectors, c.sector_fov,
                                    c.lidar_height, c.ground_margin, self_box)

        tf = self.vehicle.get_transform()
        dx = self.goal.x - tf.location.x
        dy = self.goal.y - tf.location.y
        yaw = math.radians(tf.rotation.yaw)
        local_x = dx * math.cos(yaw) + dy * math.sin(yaw)
        local_y = -dx * math.sin(yaw) + dy * math.cos(yaw)

        v = self.vehicle.get_velocity()
        return {
            "sectors": sectors,                                     # [0, 1], izquierda -> derecha
            "goal_angle": math.atan2(local_y, local_x) / math.pi,   # [-1, 1], > 0 = derecha
            "goal_distance": math.hypot(dx, dy),                    # metros
            "speed": math.sqrt(v.x**2 + v.y**2 + v.z**2),           # m/s
        }

    def reset(self, scenario: str = "abierto", seed: int | None = None, spawn_index: int | None = None) -> dict:
        """Empieza un episodio.

        seed: si se da, los obstáculos se mueven un poco (reproducible con esa semilla).
              Sin semilla el escenario queda exactamente como está definido.
        spawn_index: punto de salida para este episodio (por defecto el de la configuración).
        """
        c = self.cfg
        if spawn_index is None:
            spawn_index = c.spawn_index
        self._destroy_actors()
        self._lidar_queue = queue.Queue()
        self._collided = False
        self._collision_with = None

        start = self.spawn_points[spawn_index]
        self.vehicle = self.world.try_spawn_actor(self._vehicle_blueprint(), start)
        if self.vehicle is None:
            raise RuntimeError("No se pudo crear el vehículo. Cambia spawn_index.")

        self.lidar = self.world.spawn_actor(
            self._lidar_blueprint(),
            carla.Transform(carla.Location(x=0.0, z=c.lidar_height)),
            attach_to=self.vehicle,
        )
        self.lidar.listen(self._lidar_queue.put)

        self.collision_sensor = self.world.spawn_actor(
            self.bp_lib.find("sensor.other.collision"), carla.Transform(), attach_to=self.vehicle
        )
        self.collision_sensor.listen(self._on_collision)

        layout = SCENARIOS[scenario]
        if seed is not None:
            layout = jitter_layout(layout, seed)
        self.obstacles = spawn_obstacles(self.world, self.bp_lib, start, layout)

        fwd = start.get_forward_vector()
        self.start = start.location
        self.forward = np.array([fwd.x, fwd.y])
        self.goal = carla.Location(x=start.location.x + fwd.x * c.goal_distance,
                                   y=start.location.y + fwd.y * c.goal_distance,
                                   z=start.location.z)

        # Unos ticks frenado para que el auto se asiente en el piso.
        self.vehicle.apply_control(carla.VehicleControl(brake=1.0))
        for _ in range(10):
            data = self._tick()
        self._collided = False  # ignorar contactos al aparecer

        self.steps = 0
        self.path_length = 0.0
        self._last_loc = self.vehicle.get_location()
        self._history = deque(maxlen=int(c.stuck_seconds / c.fixed_delta))
        return self._observation(data)

    def step(self, action):
        """action = (acelerador/freno, volante), ambos en [-1, 1]."""
        c = self.cfg
        accel, steer = float(np.clip(action[0], -1, 1)), float(np.clip(action[1], -1, 1))
        self.vehicle.apply_control(carla.VehicleControl(
            throttle=max(accel, 0.0), brake=max(-accel, 0.0), steer=steer))

        data = self._tick()
        obs = self._observation(data)
        self.steps += 1

        loc = self.vehicle.get_location()
        self.path_length += loc.distance(self._last_loc)
        self._last_loc = loc
        self._history.append(loc)

        rel = np.array([loc.x - self.start.x, loc.y - self.start.y])
        progress = float(rel @ self.forward)          # metros avanzados hacia la meta
        lateral = float(abs(rel @ np.array([-self.forward[1], self.forward[0]])))
        elapsed = self.steps * c.fixed_delta

        stuck = (len(self._history) == self._history.maxlen
                 and self._history[0].distance(loc) < c.stuck_min_distance)
        success = progress >= c.goal_distance
        timeout = elapsed >= c.max_seconds
        done = self._collided or stuck or success or timeout

        info = {
            "progress": progress,
            "lateral_offset": lateral,
            "path_length": self.path_length,
            "speed": obs["speed"],
            "time": elapsed,
            "collision": self._collided,
            "collision_with": self._collision_with,
            "stuck": stuck,
            "success": success,
            "timeout": timeout,
        }
        return obs, done, info

    def close(self):
        self._destroy_actors()
        self.world.apply_settings(self._original_settings)
