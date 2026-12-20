#!/usr/bin/env python3
"""Writes shared test vectors so the C++ port (MaraParkRules.h) is checked against park_rules.py.
Run after changing either side:  python mara/sim/make_park_rules_vectors.py"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import park_rules as p  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "unreal", "Tests", "mara_park_rules_vectors.csv")


def main():
    rng = random.Random(61)
    lines = []
    for minute in list(range(-60, 2 * 1440, 7)) + [359, 360, 1110, 1111, 1139, 1140]:
        for inside in (0, 1):
            lines.append(f"T,{minute},{inside},{int(p.may_enter_reserve(minute))},{int(p.after_curfew(minute, inside))}")
    for _ in range(400):
        inside, zone, cat = rng.randint(0, 1), rng.randint(0, 2), rng.randint(0, 1)
        d = rng.choice([0.0, 1499.0, 1500.0, rng.uniform(0, 8000)])
        lines.append(f"O,{inside},{zone},{d!r},{cat},{int(p.off_road_allowed(inside, zone, d, cat))}")
    for _ in range(1200):
        at, wait = rng.randint(0, 8), rng.randint(0, 4)
        mins = rng.choice([0.0, 10.0, 10.5, 15.0, 15.5, rng.uniform(0, 60)])
        dist = rng.choice([24.9, 25.0, 99.9, 100.0, rng.uniform(5, 200)])
        cat, tri = rng.randint(0, 1), rng.randint(0, 1)
        lines.append(f"S,{at},{wait},{mins!r},{dist!r},{cat},{tri},{p.sighting_breach(at, wait, mins, dist, cat, tri)}")
    with open(OUT, "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {len(lines)} park rules vectors")


if __name__ == "__main__":
    main()
