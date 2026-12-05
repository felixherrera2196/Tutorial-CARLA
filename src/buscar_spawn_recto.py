"""Lista puntos de salida con un tramo recto por delante.

Los escenarios ponen obstáculos "hacia adelante" del punto de salida, así que
conviene una calle recta y larga.

    python src/buscar_spawn_recto.py --distance 80
"""

import argparse

import carla


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--distance", type=float, default=80.0)
    p.add_argument("--max-yaw", type=float, default=5.0, help="cambio máximo de orientación (grados)")
    p.add_argument("--host", default="localhost")
    p.add_argument("--port", type=int, default=2000)
    args = p.parse_args()

    client = carla.Client(args.host, args.port)
    client.set_timeout(20.0)
    world = client.get_world()
    cmap = world.get_map()
    print("Mapa:", cmap.name)

    found = 0
    for i, sp in enumerate(cmap.get_spawn_points()):
        wp = cmap.get_waypoint(sp.location)
        # Revisar varios puntos a lo largo del tramo.
        ok, d = True, 10.0
        while d <= args.distance:
            nxt = wp.next(d)
            if not nxt:
                ok = False
                break
            dyaw = abs((nxt[0].transform.rotation.yaw - sp.rotation.yaw + 180) % 360 - 180)
            if dyaw > args.max_yaw:
                ok = False
                break
            d += 10.0
        if ok:
            found += 1
            loc = sp.location
            print(f"spawn {i:3d}: x={loc.x:8.1f}  y={loc.y:8.1f}  yaw={sp.rotation.yaw:6.1f}")
    print(f"{found} puntos con al menos {args.distance:.0f} m rectos.")


if __name__ == "__main__":
    main()
