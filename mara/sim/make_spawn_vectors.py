#!/usr/bin/env python3
"""Writes shared test vectors so the C++ port (MaraSpawn.h) is checked against spawn_sim.py.
Run after changing either side:  python mara/sim/make_spawn_vectors.py"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import spawn_sim as sp  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "unreal", "Tests", "mara_spawn_vectors.csv")
STATES = {"on_kill": 1, "active": 2, "resting": 3}


def main():
    rng = random.Random(31)
    lines = []
    for _ in range(400):
        seed, gid, day = rng.randrange(1 << 32), rng.randrange(1 << 32), rng.randint(1, 1500)
        size, spacing, state = rng.randint(1, 40), rng.choice([3.0, 4.0, 6.0, 12.0, 15.0]), rng.choice(list(STATES))
        offs = ";".join(f"{dx!r}:{dy!r}:{h!r}" for dx, dy, h in sp.member_offsets(seed, gid, day, size, spacing, state))
        lines.append(f"L,{seed},{gid},{day},{size},{spacing!r},{STATES[state]},{offs}")
    for _ in range(400):
        d, prev = rng.choice([rng.uniform(0, 2600), rng.choice([299.0, 300.0, 329.9, 330.0, 1999.0, 2200.0])]), rng.randint(0, 2)
        lines.append(f"D,{d!r},{prev},{sp.lod_for(d, prev)}")
    for _ in range(100):
        budget = rng.randint(0, 30)
        members = [(f"g{rng.randint(0, 9)}#{i}", rng.choice([rng.uniform(0, 2500), 100.0]), rng.randint(0, 2))
                   for i in range(rng.randint(0, 60))]
        lods = sp.assign_lods(members, budget)
        enc = ";".join(f"{k}:{d!r}:{p}:{lods[k]}" for k, d, p in members)
        lines.append(f"B,{budget},{enc}")
    with open(OUT, "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {len(lines)} spawn vectors")


if __name__ == "__main__":
    main()
