#!/usr/bin/env python3
"""Exports a morning drive for the placeholder demo (mara/tools/demo/index.html), using the real MARA models.

Nothing here is invented for the demo: the terrain is the real heightmap (mara_full, Copernicus DEM), the rivers are
the real splines, and every animal, the sun and the river-crossing event come from the same Python models the C++
ports are checked against (territory_sim, effects_sim, spawn_sim, world_sim). Only the shapes are placeholders.

    python mara/tools/demo/make_demo_data.py [--out FILE]   -> mara/tools/demo/demo_data.js
"""
import json
import math
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
SIM = os.path.join(HERE, "..", "..", "sim")
sys.path.insert(0, SIM)
import effects_sim as fx  # noqa: E402
import spawn_sim as sp  # noqa: E402
import territory_sim as t  # noqa: E402
import world_sim as w  # noqa: E402

TERRAIN = os.path.join(HERE, "..", "..", "terrain")
DATA = os.path.join(HERE, "..", "..", "data")

# The scenario: found by searching seeds for a morning crossing near camp (see README.md).
SEED, DAY, RANK = 154, 2, 1
OPEN = {"HomeConservancy", "TalekCentral"}
T0, T1 = 370, 510               # 06:10 .. 08:30 game time, one sample per game minute
DEPART, DRIVE_MIN, STOP_MIN = 410, 50, 10   # leave camp 06:50; 50 min at the wheel plus a 10 min sighting stop
SIGHTING = "ThreeBrothers"       # the guide stops for the first lions the route passes (closest approach)
WIN = (24.0, 44.0, 25.0, 38.0)   # x0, x1, y0, y1 in grid km (X east, Y south)
STEP_PX = 1                      # full heightmap resolution (mara_full is 69.3 m/px)
CAMP = (w.CAMP_LOCAL_CM[0] / 1e5, w.CAMP_LOCAL_CM[1] / 1e5)   # grid km, in cell (5,2)


def terrain():
    meta = json.load(open(os.path.join(TERRAIN, "mara_full_unreal_import.json")))
    im = Image.open(os.path.join(TERRAIN, "mara_full_height_r16.png"))
    px = meta["metres_per_px"] / 1000.0
    e0, e1 = meta["elevation_min_m"], meta["elevation_max_m"]
    ox, oy = t.GRID_FROM_MARA_FULL_CM[0] / 1e5, t.GRID_FROM_MARA_FULL_CM[1] / 1e5
    i0, i1 = int((WIN[0] - ox) / px), int(math.ceil((WIN[1] - ox) / px))
    j0, j1 = int((WIN[2] - oy) / px), int(math.ceil((WIN[3] - oy) / px))
    cols = list(range(i0, i1 + 1, STEP_PX))
    rows = list(range(j0, j1 + 1, STEP_PX))
    h = [round(e0 + im.getpixel((i, j)) / 65535.0 * (e1 - e0), 1) for j in rows for i in cols]
    return {"nx": len(cols), "ny": len(rows), "x0": round(ox + i0 * px, 4), "y0": round(oy + j0 * px, 4),
            "dx": round(px * STEP_PX, 5), "h": h, "attribution": meta["attribution"]}


def rivers():
    out = []
    for pts in t.load_rivers(150.0):
        keep = [(round(x, 3), round(y, 3)) for x, y in pts if WIN[0] - 1 < x < WIN[1] + 1 and WIN[2] - 1 < y < WIN[3] + 1]
        if len(keep) > 1:
            out.append(keep)
    return out


def drive_path(start, goal, rv):
    """start -> goal, each point pushed away from the nearest river until it is 300 m clear, then smoothed."""
    n = 40
    pts = []
    for k in range(n + 1):
        f = k / n
        x, y = start[0] + (goal[0] - start[0]) * f, start[1] + (goal[1] - start[1]) * f
        if 0 < k < n:
            for _ in range(40):
                dist, px, py = nearest(rv, x, y)
                if dist >= 0.3:
                    break
                d = math.hypot(x - px, y - py) or 1e-6
                x, y = x + (x - px) / d * 0.03, y + (y - py) / d * 0.03
        pts.append([x, y])
    for _ in range(6):   # smooth the bends
        pts = [pts[0]] + [[(a[0] + 2 * b[0] + c[0]) / 4, (a[1] + 2 * b[1] + c[1]) / 4]
                          for a, b, c in zip(pts, pts[1:], pts[2:])] + [pts[-1]]
    return pts


CHUNK = 32        # river segments per bounding box
_boxes = {}       # id(lines) -> (lines, [(x0, x1, y0, y1, points), ...]); holds lines so the id stays valid


def _chunks(lines):
    if id(lines) not in _boxes:
        out = []
        for pts in lines:
            for k in range(0, len(pts) - 1, CHUNK):
                c = pts[k:k + CHUNK + 1]
                xs, ys = [p[0] for p in c], [p[1] for p in c]
                out.append((min(xs), max(xs), min(ys), max(ys), c))
        _boxes[id(lines)] = (lines, out)
    return _boxes[id(lines)][1]


def nearest(lines, x, y):
    """(distance, px, py) of the closest point on the lines. Boxes are tried nearest first, and the search stops once a
    box is further away than the best hit, so the answer is the same as checking every segment."""
    best = (float("inf"), x, y)
    order = sorted((math.hypot(max(x0 - x, 0.0, x - x1), max(y0 - y, 0.0, y - y1)), i)
                   for i, (x0, x1, y0, y1, _) in enumerate(_chunks(lines)))
    for lower, i in order:
        if lower > best[0] + 1e-9:
            break
        pts = _chunks(lines)[i][4]
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            vx, vy = bx - ax, by - ay
            l2 = vx * vx + vy * vy
            u = 0.0 if l2 == 0 else max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / l2))
            px, py = ax + u * vx, ay + u * vy
            best = min(best, (math.hypot(px - x, py - y), px, py))
    return best


def nearest_on(lines, x, y):
    return nearest(lines, x, y)[1:]


def along(path, f):
    seg = [math.dist(a, b) for a, b in zip(path, path[1:])]
    d = f * sum(seg)
    for (a, b), s in zip(zip(path, path[1:]), seg):
        if d <= s or s == 0:
            u = 0 if s == 0 else d / s
            return a[0] + (b[0] - a[0]) * u, a[1] + (b[1] - a[1]) * u
        d -= s
    return tuple(path[-1])


def main():
    E, S, A, FX = t.load_events(), t.load_season_rows(), t.load_area_cells(), fx.load_effects()
    T = t.load_territories()
    vis = {r["Name"]: r for r in t._read("DT_SpeciesVisuals.csv")}
    fauna = {r["Name"]: r for r in t._read("DT_Fauna.csv")}
    rv = t.load_rivers(150.0)

    events = t.events_for_day(SEED, E, DAY, RANK, OPEN, A, S)
    crossing = next(e for e in events if e[0] == "RiverCrossingGathering")
    name, start, dur, col, row, zx, zy = crossing
    # The sim gives a spot in the cell; the event handler snaps it to the river (MaraWildlifeSubsystem.h). Same here:
    # the nearest point on a main river (catchment >= 1000 km2, the Mara and the Talek).
    main = t.load_rivers(1000.0)
    ex, ey = nearest_on(main, zx, zy)
    ux, uy = CAMP[0] - ex, CAMP[1] - ey
    ul = math.hypot(ux, uy)
    ux, uy = ux / ul, uy / ul
    goal = (ex + ux * 0.25, ey + uy * 0.25)                       # park on the camp side, 250 m+ from the water
    while nearest(main, goal[0], goal[1])[0] < 0.22:
        goal = (goal[0] + ux * 0.03, goal[1] + uy * 0.03)
    # Ridge Camp is on the Talek's north bank and the crossing is south of it: the route fords the Talek at the drift
    # below camp (the 'Drift' surface in DT_EventEffects), then keeps 300 m off the rivers to the crossing. On the way
    # it swings past the first lions the sim puts near the route (SIGHTING) and stops 70 m from them, as a guide would.
    dx_, dy_ = nearest_on(main, *CAMP)
    drift = [[dx_, dy_ - 0.08], [dx_, dy_ + 0.12]]
    leg0 = (dx_, dy_ + 0.30)
    rv150 = rv
    tr = next(x for x in T if x["name"] == SIGHTING)

    def build(via):
        a = [list(CAMP)] + drift + drive_path(leg0, via, rv150)
        b = drive_path(via, goal, rv150)
        full = a + b[1:]
        lens = [math.dist(p, q) for p, q in zip(full, full[1:])]
        return full, sum(lens[:len(a) - 1]) / sum(lens)

    via = goal
    _, f_s = build(via)
    for _ in range(8):
        _, gx, gy = t.territory_state(SEED, tr, DAY, DEPART + f_s * DRIVE_MIN)
        vx, vy = gx - ex, gy - ey
        vl = math.hypot(vx, vy)
        via = (gx - vx / vl * 0.07, gy - vy / vl * 0.07)       # 70 m short of the lions, on the crossing side
        path, f_s = build(via)
    stop0 = DEPART + f_s * DRIVE_MIN
    stop1, arrive = stop0 + STOP_MIN, DEPART + DRIVE_MIN + STOP_MIN

    minutes = list(range(T0, T1 + 1))

    def ease(u):
        u = min(1.0, max(0.0, u))
        return u * u * (3 - 2 * u)

    car = []
    for m in minutes:
        if m < stop0:
            f = f_s * ease((m - DEPART) / (stop0 - DEPART))
        elif m < stop1:
            f = f_s
        else:
            f = f_s + (1 - f_s) * ease((m - stop1) / (arrive - stop1))
        x, y = along(path, f)
        car.append([round(x, 4), round(y, 4)])

    # Groups: territories near the window, and the herds the running crossing pulls in (as the spawner does).
    groups = []
    for tr in T:
        if not (tr["cx"] + tr["radius"] > WIN[0] and tr["cx"] - tr["radius"] < WIN[1]
                and tr["cy"] + tr["radius"] > WIN[2] and tr["cy"] - tr["radius"] < WIN[3]):
            continue
        track = [t.territory_state(SEED, tr, DAY, m) for m in minutes]
        if all(s[0] == "absent" for s in track):
            continue
        groups.append({"key": tr["name"], "gid": tr["id"], "species": tr["species"], "kind": tr["kind"],
                       "size": t.group_size(SEED, tr, DAY), "track": track})
    zones_at_start = fx.active_zones(SEED, E, FX, DAY, start + 1, RANK, OPEN, A, S)
    attract = fx.effects_at(zones_at_start, zx, zy)["attract"]   # full strength at the zone centre
    for species, wgt in sorted(attract.items()):
        prefix = f"Event:{name}:{species}"
        size = round(max(1, int(fauna[species]["GroupSizeMin"])) * (1.0 + wgt) * 1.0)
        track = []
        for m in minutes:
            running = any(z[0] == name and z[1] == "running" for z in fx.active_zones(SEED, E, FX, DAY, m, RANK, OPEN, A, S))
            track.append(("active", ex, ey) if running else ("absent", 0.0, 0.0))
        groups.append({"key": prefix, "gid": t.name_id(prefix), "species": species, "kind": "EventHerd",
                       "size": size, "track": track})

    # Members and LOD, step by step with hysteresis, exactly as MaraWildlifeSpawner::Refresh does.
    prev = {}
    out_groups = []
    member_lods = {}
    for g in groups:
        g["size"] = max(1, min(150, g["size"]))
        g["offsets"] = {}
        for st in sorted({s[0] for s in g["track"] if s[0] != "absent"}):
            g["offsets"][st] = [[round(dx, 1), round(dy, 1), round(h)] for dx, dy, h in
                                sp.member_offsets(SEED, g["gid"], DAY, g["size"], float(vis[g["species"]]["SpacingM"]), st)]
        for i in range(g["size"]):
            member_lods[(g["key"], i)] = []
    for m_i, m in enumerate(minutes):
        cx, cy = car[m_i]
        cands = []
        for g in groups:
            st, gx, gy = g["track"][m_i]
            if st == "absent":
                for i in range(g["size"]):
                    prev[(g["key"], i)] = sp.LOD_NONE
                continue
            for i, (dx, dy, _) in enumerate(g["offsets"][st]):
                d = math.hypot((gx - cx) * 1000 + dx, (gy - cy) * 1000 + dy)
                key = f"{g['key']}#{i}"
                cands.append((key, d, prev.get((g["key"], i), sp.LOD_NONE)))
        lods = sp.assign_lods(cands)
        for g in groups:
            for i in range(g["size"]):
                lod = lods.get(f"{g['key']}#{i}", sp.LOD_NONE)
                prev[(g["key"], i)] = lod
                member_lods[(g["key"], i)].append(str(lod))
    for g in groups:
        out_groups.append({
            "key": g["key"], "species": g["species"], "kind": g["kind"], "size": g["size"],
            "state": "".join({"absent": "x", "active": "a", "resting": "r", "on_kill": "k"}[s[0]] for s in g["track"]),
            "xy": [[round(s[1], 4), round(s[2], 4)] for s in g["track"]],
            "offsets": g["offsets"],
            "lod": ["".join(member_lods[(g["key"], i)]) for i in range(g["size"])],
        })

    _, month, dom, doy = w.date_from_day(DAY)
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    sun = []
    for m in minutes:
        el, az = w.sun_position(doy, m / 60.0)
        sun.append([round(el, 2), round(az, 2)])

    data = {
        "seed": SEED, "day": DAY, "date": f"{dom} {months[month - 1]}", "minutes": [T0, T1], "depart": DEPART, "arrive": arrive, "stop": [stop0, stop1, SIGHTING],
        "camp": [round(CAMP[0], 4), round(CAMP[1], 4)], "drift": [round(dx_, 4), round(dy_, 4)], "car": car, "path": [[round(a, 4), round(b, 4)] for a, b in path],
        "event": {"name": name, "start": start, "duration": dur, "x": round(ex, 4), "y": round(ey, 4), "sim_spot": [round(zx, 4), round(zy, 4)],
                  "radius_km": FX[name]["radius"], "attract": {k: round(v, 3) for k, v in attract.items()}},
        "sun": sun, "terrain": terrain(), "rivers": rivers(), "groups": out_groups,
        "lod_m": {"full": sp.FULL_M, "mid": sp.MID_M, "budget": sp.FULL_BUDGET},
    }
    out = sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else os.path.join(HERE, "demo_data.js")
    with open(out, "w", newline="\n") as f:
        f.write("// Generated by make_demo_data.py from the real MARA sim. Do not edit.\nwindow.MARA_DEMO = ")
        json.dump(data, f, separators=(",", ":"))
        f.write(";\n")
    n = sum(g["size"] for g in out_groups)
    print(f"seed {SEED} day {DAY} ({data['date']}): {len(out_groups)} groups, {n} animals, crossing at {start // 60:02d}:{start % 60:02d}"
          f" ({ex:.2f}, {ey:.2f}) km, stop for {SIGHTING} {stop0:.0f}-{stop1:.0f}, arrive {arrive}, attract {attract}; terrain {data['terrain']['nx']}x{data['terrain']['ny']}")


if __name__ == "__main__":
    main()
