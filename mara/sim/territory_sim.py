"""
MARA - resident animal territories and random world events across days (reference model).

Everything here is deterministic from (career seed, day, minute), so nothing about the animals needs saving. Same
seed and day = same pride in the same place: guides can remember yesterday's kill, and the radio can talk about it.
The C++ port is unreal/Source/MaraCore/Public/MaraTerritory.h, checked against this file on shared vectors
(python mara/sim/make_territory_vectors.py, then unreal/Tests/mara_territory_test.cpp).

Coordinates are km in the whole-landscape frame of the 9 x 9 grid: X east, Y south, origin = top-left of tile x0_y0
(the same frame as world_sim.cell_from_local_cm, divided by 1e5).
"""
import csv
import json
import math
import os

import world_sim as w

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
TERRAIN_DIR = os.path.join(os.path.dirname(__file__), "..", "terrain")

TILE_SIDE_KM = w.TILE_SIDE_CM / 1e5
MAP_SIDE_KM = TILE_SIDE_KM * w.GRID_N

# ---- deterministic hashing (identical in C++; all uint32) -------------------------------------------------------------
M32 = 0xFFFFFFFF


def mix32(x):
    """'lowbias32' integer finaliser."""
    x &= M32
    x ^= x >> 16
    x = (x * 0x7FEB352D) & M32
    x ^= x >> 15
    x = (x * 0x846CA68B) & M32
    x ^= x >> 16
    return x


def hash_u32(*vals):
    h = 0x9E3779B9
    for v in vals:
        h = mix32(h ^ (v & M32))
    return h


def hash01(*vals):
    """Uniform in [0, 1)."""
    return hash_u32(*vals) / 4294967296.0


def name_id(name):
    """FNV-1a of the row name (ASCII): stable ids that don't depend on table order."""
    h = 0x811C9DC5
    for b in name.encode("ascii"):
        h = ((h ^ b) * 0x01000193) & M32
    return h


SALT_PRESENT, SALT_REST, SALT_ROAM, SALT_KILL, SALT_KILL_SITE = 1, 2, 3, 10, 11
SALT_EVENT, SALT_EVENT_START, SALT_EVENT_CELL, SALT_EVENT_SPOT = 20, 21, 22, 23

REST_CORE_FRACTION = 0.5   # the day's resting spot lies in the inner half of the home range
MAX_EVENTS_PER_DAY = 2
FIRST_EVENT_DAY = 2        # Crossing Day (day 1) is scripted: no random events


# ---- data ---------------------------------------------------------------------------------------------------------
def _read(name):
    with open(os.path.join(DATA_DIR, name), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def parse_peaks(spec):
    """'5-9|16-20' -> [(5.0, 9.0), (16.0, 20.0)]."""
    out = []
    for part in filter(None, spec.split("|")):
        a, b = part.split("-")
        out.append((float(a), float(b)))
    return out


def load_territories():
    fauna = {r["Name"]: r for r in _read("DT_Fauna.csv")}
    out = []
    for r in _read("DT_Territories.csv"):
        out.append({
            "name": r["Name"], "id": name_id(r["Name"]), "species": r["Species"], "kind": r["Kind"],
            "cx": float(r["CenterXKm"]), "cy": float(r["CenterYKm"]), "radius": float(r["RadiusKm"]),
            "roam": float(r["RoamScale"]), "group_min": int(r["GroupMin"]), "group_max": int(r["GroupMax"]),
            "presence": float(r["PresenceChance"]), "kill_chance": float(r["KillChancePerDay"]),
            "kill_stay": int(r["KillStayDays"]), "peaks": parse_peaks(fauna[r["Species"]]["PeakHours"]),
        })
    return out


def load_events():
    out = []
    for r in _read("DT_WorldEvents.csv"):
        out.append({
            "name": r["Name"], "id": name_id(r["Name"]), "category": r["Category"],
            "chance": float(r["BaseChancePerDay"]), "season": r["SeasonRow"] or None,
            "min_rank": int(r["MinRank"]), "min_day": int(r["MinDay"]),
            "areas": None if r["Areas"] == "Any" else r["Areas"].split("|"),
            "cells": w.parse_cells(r["Cells"]) if r["Cells"] else None,
            "h0": int(r["StartHourMin"]), "h1": int(r["StartHourMax"]), "duration": int(r["DurationMin"]),
            "cooldown": int(r["CooldownDays"]), "priority": int(r["Priority"]),
            "goodwill": float(r["GoodwillReward"]),
        })
    return out


def load_season_rows():
    months = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
    return {r["Name"]: [float(r[m]) for m in months] for r in _read("DT_Seasonality.csv")}


# ---- territories --------------------------------------------------------------------------------------------------
def _clamp_map(v):
    return max(0.0, min(MAP_SIDE_KM, v))


def disc_point(seed, tid, day, salt, cx, cy, radius):
    """Uniform point in a disc, from the hash; clamped to the map."""
    r = radius * math.sqrt(hash01(seed, tid, day, salt, 0))
    a = 2.0 * math.pi * hash01(seed, tid, day, salt, 1)
    return _clamp_map(cx + r * math.cos(a)), _clamp_map(cy + r * math.sin(a))


def is_present(seed, t, day):
    return hash01(seed, t["id"], day, SALT_PRESENT) < t["presence"]


def killed_on(seed, t, day):
    return day >= 1 and hash01(seed, t["id"], day, SALT_KILL) < t["kill_chance"]


def rest_site(seed, t, day):
    return disc_point(seed, t["id"], day, SALT_REST, t["cx"], t["cy"], t["radius"] * REST_CORE_FRACTION)


def kill_site(seed, t, day):
    return disc_point(seed, t["id"], day, SALT_KILL_SITE, t["cx"], t["cy"], t["radius"])


def territory_state(seed, t, day, minute):
    """-> (state, x_km, y_km). state: 'absent' | 'on_kill' | 'active' | 'resting'.

    A group that made a kill stays on it for KillStayDays (the kill day included), whatever the hour. Otherwise it
    rests at the day's resting spot and, in each of its species' peak-activity windows (DT_Fauna.PeakHours), goes
    out towards a roaming point and back (sin curve), scaled by RoamScale. Hours after midnight use minute % 1440.
    """
    if not is_present(seed, t, day):
        return "absent", 0.0, 0.0
    for k in range(t["kill_stay"]):
        if killed_on(seed, t, day - k):
            x, y = kill_site(seed, t, day - k)
            return "on_kill", x, y
    rx, ry = rest_site(seed, t, day)
    hour = (minute % 1440) / 60.0
    for i, (h0, h1) in enumerate(t["peaks"]):
        if h0 <= hour < h1:
            ax, ay = disc_point(seed, t["id"], day, SALT_ROAM + i, t["cx"], t["cy"], t["radius"])
            s = math.sin(math.pi * (hour - h0) / (h1 - h0)) * t["roam"]
            return "active", rx + (ax - rx) * s, ry + (ay - ry) * s
    return "resting", rx, ry


def group_size(seed, t, day):
    span = t["group_max"] - t["group_min"] + 1
    return t["group_min"] + hash_u32(seed, t["id"], day, SALT_PRESENT, 7) % span


def residents_near(seed, territories, day, minute, x_km, y_km, range_km):
    """Groups within range of a point, nearest first: [(name, dist_km, state, x, y)]."""
    out = []
    for t in territories:
        st, tx, ty = territory_state(seed, t, day, minute)
        if st == "absent":
            continue
        dist = math.hypot(tx - x_km, ty - y_km)
        if dist <= range_km:
            out.append((t["name"], dist, st, tx, ty))
    out.sort(key=lambda e: (e[1], e[0]))
    return out


# ---- random world events -------------------------------------------------------------------------------------------
def season_weight_on_day(weights12, day_of_year):
    return w.seasonal_weight(weights12, (day_of_year - 0.5) / 365.0 * 12.0)


def event_chance(ev, day, season_rows, start_doy=w.START_DAY_OF_YEAR):
    if not ev["season"]:
        return ev["chance"]
    doy = w.date_from_day(day, start_doy)[3]
    return ev["chance"] * season_weight_on_day(season_rows[ev["season"]], doy)


def event_rolled(seed, ev, day, season_rows, start_doy=w.START_DAY_OF_YEAR):
    """The raw daily roll, before rank/area checks and cooldown."""
    return day >= FIRST_EVENT_DAY and hash01(seed, ev["id"], day, SALT_EVENT) < event_chance(ev, day, season_rows,
                                                                                          start_doy)


def event_cells(ev, open_areas, area_cells):
    """Grid cells the event can happen in: cells of the listed areas (or all areas) that are open to you, limited
    to the event's own Cells if it has them (river crossings must be on the Mara River), sorted (col, row)."""
    names = [a for a in (ev["areas"] or sorted(area_cells)) if a in open_areas]
    return sorted(c for a in names for c in area_cells[a] if ev["cells"] is None or c in ev["cells"])


def events_for_day(seed, events, day, rank, open_areas, area_cells, season_rows, start_doy=w.START_DAY_OF_YEAR):
    """The day's events: [(name, start_minute, duration, col, row, x_km, y_km)], most important first, at most 2.

    Cooldown: an event can't fire if its raw roll came up on any of the previous CooldownDays days (raw rolls, so
    the rule needs no saved history).
    """
    out = []
    for ev in events:
        if day < FIRST_EVENT_DAY or day < ev["min_day"] or rank < ev["min_rank"]:
            continue
        if not event_rolled(seed, ev, day, season_rows, start_doy):
            continue
        if any(event_rolled(seed, ev, day - k, season_rows, start_doy) for k in range(1, ev["cooldown"] + 1)):
            continue
        cells = event_cells(ev, open_areas, area_cells)
        if not cells:
            continue
        col, row = cells[hash_u32(seed, ev["id"], day, SALT_EVENT_CELL) % len(cells)]
        span = (ev["h1"] - ev["h0"]) * 60
        start = ev["h0"] * 60 + math.floor(hash01(seed, ev["id"], day, SALT_EVENT_START) * span)
        x = (col + 0.25 + 0.5 * hash01(seed, ev["id"], day, SALT_EVENT_SPOT, 0)) * TILE_SIDE_KM
        y = (row + 0.25 + 0.5 * hash01(seed, ev["id"], day, SALT_EVENT_SPOT, 1)) * TILE_SIDE_KM
        out.append((ev["priority"], start, ev["name"], ev["duration"], col, row, x, y))
    out.sort()
    return [(n, s, d, c, r, x, y) for (_, s, n, d, c, r, x, y) in out[:MAX_EVENTS_PER_DAY]]


def load_area_cells():
    return {a["Name"]: w.parse_cells(a["Cells"]) for a in w.load_areas()}


# ---- terrain helpers (tests and placement only; the game uses its own spline actors) -------------------------------
GRID_FROM_MARA_FULL_CM = (128264.5, 185423.0)   # mara_full origin -> grid origin; see world_sim.CAMP_LOCAL_CM


def load_rivers(min_catchment_km2=150.0):
    with open(os.path.join(TERRAIN_DIR, "mara_full_river_splines.json")) as f:
        d = json.load(f)
    dx, dy = GRID_FROM_MARA_FULL_CM
    return [[((p[0] + dx) / 1e5, (p[1] + dy) / 1e5) for p in r["points_cm"]]
            for r in d["rivers"] if r["catchment_km2"] >= min_catchment_km2]


def distance_to_river_km(x, y, rivers):
    best = float("inf")
    for pts in rivers:
        for (ax, ay), (bx, by) in zip(pts, pts[1:]):
            vx, vy = bx - ax, by - ay
            l2 = vx * vx + vy * vy
            t = 0.0 if l2 == 0 else max(0.0, min(1.0, ((x - ax) * vx + (y - ay) * vy) / l2))
            best = min(best, math.hypot(ax + t * vx - x, ay + t * vy - y))
    return best
