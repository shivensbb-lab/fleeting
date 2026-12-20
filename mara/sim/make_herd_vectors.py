#!/usr/bin/env python3
"""Writes shared test vectors so the C++ port (MaraHerd.h) is checked against herd_sim.py.
Run after changing either side:  python mara/sim/make_herd_vectors.py"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import herd_sim as h  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "unreal", "Tests", "mara_herd_vectors.csv")


def main():
    rng = random.Random(47)
    lines = []
    # R: reaction, dist, alert, closing -> state
    for _ in range(600):
        r, alert = rng.randrange(6), rng.choice([5.0, 20.0, 30.0, 60.0, 80.0, 150.0])
        dist, closing = rng.uniform(0, alert * 1.6), rng.choice([0.0, rng.uniform(-5, 15)])
        lines.append(f"R,{r},{dist!r},{alert!r},{closing!r},{h.reaction_state(r, dist, alert, closing)}")
    # S: a short run of steps for one animal among neighbours, compared after every step
    for _ in range(300):
        speeds = sorted(rng.uniform(0.3, 25) for _ in range(4))
        spacing, dt, state = rng.choice([3.0, 4.0, 6.0, 12.0]), rng.choice([1 / 60, 1 / 30, 0.1]), rng.randrange(6)
        px, py, vx, vy, yaw = rng.uniform(-20, 20), rng.uniform(-20, 20), rng.uniform(-3, 3), rng.uniform(-3, 3), 0.0
        gx, gy, tx, ty = (rng.uniform(-30, 30) for _ in range(4))
        nb = [(px + rng.uniform(-8, 8), py + rng.uniform(-8, 8)) for _ in range(rng.randint(0, 6))]
        head = f"S,{state},{speeds[0]!r}:{speeds[1]!r}:{speeds[2]!r}:{speeds[3]!r},{spacing!r},{dt!r}," \
               f"{px!r},{py!r},{vx!r},{vy!r},{gx!r},{gy!r},{tx!r},{ty!r}," + ";".join(f"{a!r}:{b!r}" for a, b in nb)
        out = []
        for _ in range(20):
            px, py, vx, vy, yaw = h.step(px, py, vx, vy, yaw, gx, gy, nb, tx, ty, state, tuple(speeds), spacing, dt)
            out.append(f"{px!r}:{py!r}:{vx!r}:{vy!r}:{yaw!r}")
        lines.append(head + "," + ";".join(out))
    # G: gait
    for _ in range(200):
        walk, trot, run = sorted(rng.uniform(0.3, 15) for _ in range(3))
        s = rng.uniform(0, run * 1.5)
        lines.append(f"G,{s!r},{walk!r},{trot!r},{run!r},{h.gait(s, walk, trot, run)}")
    with open(OUT, "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {len(lines)} herd vectors")


if __name__ == "__main__":
    main()
