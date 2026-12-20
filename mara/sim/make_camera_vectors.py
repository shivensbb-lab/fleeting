#!/usr/bin/env python3
"""Writes shared test vectors so the C++ port (MaraCamera.h) is checked against camera_sim.py.
Run after changing either side:  python mara/sim/make_camera_vectors.py"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import camera_sim as c  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "unreal", "Tests", "mara_camera_vectors.csv")


def main():
    rng = random.Random(53)
    lines = []
    for _ in range(300):  # B: walk a few seconds, check phase and bob every frame
        speed, fat, dt = rng.choice([0.0, rng.uniform(0, 8)]), rng.random(), rng.choice([1 / 240, 1 / 60, 1 / 30])
        phase, out = rng.uniform(0, 6.28), []
        start = phase
        for _ in range(30):
            phase = c.advance_phase(phase, speed, dt)
            lat, ver = c.bob_offset(phase, speed, fat)
            out.append(f"{phase!r}:{lat!r}:{ver!r}")
        lines.append(f"B,{speed!r},{fat!r},{dt!r},{start!r}," + ";".join(out))
    for _ in range(100):  # F: binocular fov
        base, mag = rng.uniform(50, 110), rng.choice([1.0, 7.0, 8.0, 10.0, 12.0, 0.5])
        lines.append(f"F,{base!r},{mag!r},{c.binocular_fov(base, mag)!r}")
    for _ in range(300):  # D: smooth damp runs
        x, target, v = rng.uniform(-100, 100), rng.uniform(-100, 100), rng.uniform(-20, 20)
        st, dt = rng.uniform(0.0, 1.0), rng.choice([1 / 240, 1 / 60, 1 / 30, 0.1])
        start, out = (x, v), []
        for _ in range(30):
            x, v = c.smooth_damp(x, target, v, st, dt)
            out.append(f"{x!r}:{v!r}")
        lines.append(f"D,{start[0]!r},{target!r},{start[1]!r},{st!r},{dt!r}," + ";".join(out))
    for _ in range(300):  # L: look limits
        yaw, pitch, seated = rng.uniform(-720, 720), rng.uniform(-120, 120), rng.random() < 0.5
        y, p = c.clamp_look(yaw, pitch, seated)
        lines.append(f"L,{yaw!r},{pitch!r},{int(seated)},{y!r},{p!r}")
    with open(OUT, "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {len(lines)} camera vectors")


if __name__ == "__main__":
    main()
