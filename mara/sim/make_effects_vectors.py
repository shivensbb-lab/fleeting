#!/usr/bin/env python3
"""Writes shared test vectors so the C++ port (MaraEffects.h) is checked against effects_sim.py.
Run after changing either side or DT_EventEffects:  python mara/sim/make_effects_vectors.py
Uses unreal/Tests/mara_territory_defs.csv for the events and areas (run make_territory_vectors.py first)."""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import effects_sim as fx  # noqa: E402
import territory_sim as t  # noqa: E402
import world_sim as w  # noqa: E402

TESTS = os.path.join(os.path.dirname(__file__), "..", "..", "unreal", "Tests")


def main():
    E, S, A, FX = t.load_events(), t.load_season_rows(), t.load_area_cells(), fx.load_effects()
    area_names = [a["Name"] for a in w.load_areas()]
    with open(os.path.join(TESTS, "mara_effects_defs.csv"), "w", newline="\n") as f:
        for name, e in FX.items():
            closes = "|".join(k for k, v in fx.SURFACES.items() if e["closes"] & v)
            f.write(f"X,{name},{e['radius']!r},{e['linger']},{closes},{e['spot']!r},{e['speed']!r},{e['fault']!r},"
                    f"{'|'.join(e['attract'])},{e['attract_w']!r}\n")
    rng = random.Random(23)
    lines = []
    while len(lines) < 1500:
        seed = rng.randrange(1 << 32)
        day = rng.randint(1, 900)
        rank = rng.randint(0, 4)
        opened = sorted(a for a in area_names if a == "HomeConservancy" or rng.random() < 0.6)
        evs = (t.events_for_day(seed, E, day, rank, set(opened), A, S)
               + t.events_for_day(seed, E, day - 1, rank, set(opened), A, S))
        if not evs and rng.random() < 0.8:
            continue                                   # keep most vectors where something is happening
        if evs:
            name, start, dur, col, row, ex, ey = rng.choice(evs)
            minute = rng.choice([start + rng.uniform(-30, dur + 30), rng.uniform(300, 1620)])
            spread = rng.choice([FX[name]["radius"] * 1.1 + 0.2, 14.0])
            x, y = ex + rng.uniform(-spread, spread), ey + rng.uniform(-spread, spread)
        else:
            minute, x, y = rng.uniform(300, 1620), rng.uniform(0, 70), rng.uniform(0, 70)
        z = fx.active_zones(seed, E, FX, day, minute, rank, set(opened), A, S)
        r = fx.effects_at(z, x, y)
        att = ";".join(f"{k}:{v!r}" for k, v in sorted(r["attract"].items()))
        lines.append(f"{seed},{day},{minute!r},{rank},{'|'.join(opened)},{x!r},{y!r},{r['closed']},{r['spot']!r},"
                     f"{r['speed']!r},{r['fault']!r},{att}")
    with open(os.path.join(TESTS, "mara_effects_vectors.csv"), "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {len(lines)} effect vectors")


if __name__ == "__main__":
    main()
