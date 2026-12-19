"""
MARA - what the day's random events do to the world (reference model).

Each running event makes a circular zone around its spot (RadiusKm; 0 = the whole map). While it runs it can close
surfaces, cut visibility and speed, raise the fault chance and attract species. After it ends, it can linger for
LingerMinutes, keeping only its closures and its fault chance (wet ground after rain, a burnt patch after a fire).
Yesterday's events are included, so rain at 16:00 still has the black cotton shut at 05:30 the next morning.

Zone strength at a point: 1 inside 80% of the radius, falling linearly to 0 at the edge. Several zones combine
by multiplying their (strength-weighted) multipliers, OR-ing closures where strength >= 0.5 and keeping the
strongest attraction per species.

The C++ port is unreal/Source/MaraCore/Public/MaraEffects.h (vectors: make_effects_vectors.py).
"""
import csv
import math
import os

import territory_sim as t

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
SURFACES = {"BlackCotton": 1, "MinorTrack": 2, "Drift": 4, "OffRoad": 8}
FULL_STRENGTH_FRACTION = 0.8
CLOSE_THRESHOLD = 0.5


def load_effects():
    with open(os.path.join(DATA_DIR, "DT_EventEffects.csv"), newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out = {}
    for r in rows:
        mask = 0
        for s in filter(None, r["ClosesSurfaces"].split("|")):
            mask |= SURFACES[s]
        out[r["Name"]] = {
            "radius": float(r["RadiusKm"]), "linger": int(r["LingerMinutes"]), "closes": mask,
            "spot": float(r["SpottingMult"]), "speed": float(r["DriveSpeedMult"]), "fault": float(r["FaultChanceMult"]),
            "attract": [s for s in r["AttractSpecies"].split("|") if s], "attract_w": float(r["AttractWeight"]),
        }
    return out


def zone_strength(radius, dx, dy):
    if radius <= 0:
        return 1.0
    d = math.hypot(dx, dy)
    full = radius * FULL_STRENGTH_FRACTION
    if d <= full:
        return 1.0
    if d >= radius:
        return 0.0
    return (radius - d) / (radius - full)


def active_zones(seed, events, effects, day, minute, rank, open_areas, area_cells, season_rows):
    """[(event name, phase 'running'|'lingering', x, y, effect row)] for today's and yesterday's events."""
    zones = []
    for d, offset in ((day - 1, 1440.0), (day, 0.0)):
        if d < 1:
            continue
        m = minute + offset                                   # this moment, in that day's minutes
        for name, start, dur, col, row, x, y in t.events_for_day(seed, events, d, rank, open_areas, area_cells,
                                                                 season_rows):
            e = effects.get(name)
            if e is None or m < start:
                continue
            end = start + dur
            if m < end:
                zones.append((name, "running", x, y, e))
            elif m < end + e["linger"]:
                zones.append((name, "lingering", x, y, e))
    return zones


def effects_at(zones, x, y):
    """-> dict(closed=mask, spot, speed, fault, attract={species: weight})."""
    out = {"closed": 0, "spot": 1.0, "speed": 1.0, "fault": 1.0, "attract": {}}
    for name, phase, zx, zy, e in zones:
        s = zone_strength(e["radius"], x - zx, y - zy)
        if s <= 0:
            continue
        if s >= CLOSE_THRESHOLD:
            out["closed"] |= e["closes"]
        out["fault"] *= 1.0 + (e["fault"] - 1.0) * s
        if phase == "running":
            out["spot"] *= 1.0 + (e["spot"] - 1.0) * s
            out["speed"] *= 1.0 + (e["speed"] - 1.0) * s
            for sp in e["attract"]:
                out["attract"][sp] = max(out["attract"].get(sp, 0.0), e["attract_w"] * s)
    return out
