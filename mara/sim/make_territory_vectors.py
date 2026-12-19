#!/usr/bin/env python3
"""Writes shared test vectors so the C++ port (MaraTerritory.h) is checked against territory_sim.py.
Run after changing either side or the tables:  python mara/sim/make_territory_vectors.py

Two files in unreal/Tests:
  mara_territory_defs.csv     the tables as the model reads them (T = territory, E = event, A = area), so the C++
                              test needs no CSV quoting rules
  mara_territory_vectors.csv  P rows: position of a group at (seed, day, minute); D rows: a day's events
"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import territory_sim as t  # noqa: E402
import world_sim as w  # noqa: E402

TESTS = os.path.join(os.path.dirname(__file__), "..", "..", "unreal", "Tests")
STATES = {"absent": 0, "on_kill": 1, "active": 2, "resting": 3}


def cells_spec(cells):
    return "|".join(f"{c}-{c}/{r}-{r}" for c, r in sorted(cells))


def main():
    T, E, S = t.load_territories(), t.load_events(), t.load_season_rows()
    areas = w.load_areas()
    area_cells = t.load_area_cells()
    area_names = [a["Name"] for a in areas]
    with open(os.path.join(TESTS, "mara_territory_defs.csv"), "w", newline="\n") as f:
        for a in area_names:
            f.write(f"A,{a},{cells_spec(area_cells[a])}\n")
        for x in T:
            peaks = "|".join(f"{a:g}-{b:g}" for a, b in x["peaks"])
            f.write(f"T,{x['name']},{x['cx']!r},{x['cy']!r},{x['radius']!r},{x['roam']!r},{x['presence']!r},"
                    f"{x['kill_chance']!r},{x['kill_stay']},{x['group_min']},{x['group_max']},{peaks}\n")
        for e in E:
            season = ";".join(repr(v) for v in S[e["season"]]) if e["season"] else ""
            ar = "|".join(e["areas"]) if e["areas"] else ""
            cs = cells_spec(e["cells"]) if e["cells"] else ""
            f.write(f"E,{e['name']},{e['chance']!r},{season},{e['min_rank']},{e['min_day']},{ar},{cs},{e['h0']},"
                    f"{e['h1']},{e['duration']},{e['cooldown']},{e['priority']}\n")

    rng = random.Random(11)
    lines = []
    for _ in range(1500):
        seed = rng.randrange(1 << 32)
        x = rng.choice(T)
        day = rng.randint(1, 1200)
        minute = rng.choice([rng.uniform(300, 1620), float(rng.randrange(300, 1620))])
        st, px, py = t.territory_state(seed, x, day, minute)
        g = t.group_size(seed, x, day)
        lines.append(f"P,{seed},{x['name']},{day},{minute!r},{STATES[st]},{px!r},{py!r},{g}")
    for _ in range(1500):
        seed = rng.randrange(1 << 32)
        day = rng.randint(1, 1200)
        rank = rng.randint(0, 4)
        opened = sorted(a for a in area_names if a == "HomeConservancy" or rng.random() < 0.5)
        evs = t.events_for_day(seed, E, day, rank, set(opened), area_cells, S)
        enc = ";".join(f"{n}:{s}:{d}:{c}:{r}:{ex!r}:{ey!r}" for n, s, d, c, r, ex, ey in evs)
        lines.append(f"D,{seed},{day},{rank},{'|'.join(opened)},{len(evs)},{enc}")
    with open(os.path.join(TESTS, "mara_territory_vectors.csv"), "w", newline="\n") as f:
        f.write("\n".join(lines) + "\n")
    print(f"wrote {len(lines)} vectors and the defs for {len(T)} territories, {len(E)} events")


if __name__ == "__main__":
    main()
