#!/usr/bin/env python3
"""Writes shared test vectors so the C++ port (MaraVehicle.h) is checked against vehicle_sim.py.
Run after changing either side:  python mara/sim/make_vehicle_vectors.py"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import vehicle_sim as v  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "unreal", "Tests", "mara_vehicle_vectors.csv")


def main():
    rng = random.Random(59)
    lines = []
    for s in range(len(v.SURFACES)):
        for mode in range(3):
            for lock in (0, 1):
                for speed in (0.0, 4.9, 5.0, 15.0, 25.0, 30.0, 60.0, rng.uniform(0, 80)):
                    lines.append(f"V,{s},{mode},{lock},{speed!r},{v.grip(s, mode, lock)!r},"
                                 f"{v.top_speed_kmh(s, mode, 120.0)!r},{v.stuck_mult(s, mode, lock, speed)!r},{v.SURFACES[s][2]!r}")
    for _ in range(200):
        d, w, sp = rng.uniform(0, 1000), rng.choice([450.0, 700.0]), rng.uniform(0, 15)
        lines.append(f"F,{d!r},{w!r},{sp!r},{v.ford_check(d, w, sp)}")
    for _ in range(200):
        t, out = 0.0, []
        limit, dt = rng.choice(list(v.SPEED_LIMIT_KMH.values())), rng.choice([0.25, 0.5, 1 / 60])
        speeds = [rng.choice([limit, limit + 4, limit + 6, limit + 20]) for _ in range(rng.randint(5, 80))]
        for s in speeds:
            t, b = v.speeding_step(t, s, limit, dt)
            out.append(f"{s!r}:{t!r}:{int(b)}")
        lines.append(f"S,{limit!r},{dt!r}," + ";".join(out))
    with open(OUT, "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {len(lines)} vehicle vectors")


if __name__ == "__main__":
    main()
