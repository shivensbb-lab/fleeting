"""Checks the reserve map data (DT_MapPlaces / DT_MapRoutes) against its sources and the world grid."""
import csv
import io
import math
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "mara", "tools", "map"))
sys.path.insert(0, os.path.join(ROOT, "mara", "tools", "terrain"))
import make_map_data as m  # noqa: E402
import world_sim  # noqa: E402


def rows(name):
    return list(csv.DictReader(open(os.path.join(ROOT, "mara", "data", name), newline="")))


def pts(s):
    return [tuple(map(float, p.split(":"))) for p in s.split("|")]


def seg_dist(p, a, b):
    dx, dy = b[0] - a[0], b[1] - a[1]
    t = max(0.0, min(1.0, ((p[0] - a[0]) * dx + (p[1] - a[1]) * dy) / ((dx * dx + dy * dy) or 1e-12)))
    return math.hypot(p[0] - a[0] - t * dx, p[1] - a[1] - t * dy)


def dist_to(p, line):
    return min(seg_dist(p, line[i], line[i + 1]) for i in range(len(line) - 1))


def test_grid_matches_the_terrain_tool():
    import build_mara_terrain as t
    assert (m.TILE_SIDE_M, m.HERO_ORIGIN, m.HERO_CELL, m.GRID_N) == \
        (t.WORLD_TILE_SIDE_M, t.WORLD_HERO_ORIGIN, t.WORLD_HERO_CELL, t.WORLD_GRID_N)
    assert m.world_sim.CAMP_LOCAL_CM == world_sim.CAMP_LOCAL_CM


def test_csvs_are_up_to_date():
    places, routes = m.build()
    for name, fields, data in (("DT_MapPlaces.csv", m.PLACE_FIELDS, places), ("DT_MapRoutes.csv", m.ROUTE_FIELDS, routes)):
        buf = io.StringIO()
        w = csv.DictWriter(buf, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(data)
        assert open(os.path.join(ROOT, "mara", "data", name)).read() == buf.getvalue(), \
            name + " is stale: run python mara/tools/map/make_map_data.py"


def test_everything_is_on_the_grid():
    for r in rows("DT_MapPlaces.csv"):
        assert 0 <= float(r["GridXKm"]) <= m.GRID_KM and 0 <= float(r["GridYKm"]) <= m.GRID_KM, r["Name"]
    for r in rows("DT_MapRoutes.csv"):
        p = pts(r["PointsKm"])
        assert len(p) >= 2, r["Name"]
        assert all(0 <= x <= m.GRID_KM and 0 <= y <= m.GRID_KM for x, y in p), r["Name"]


def test_camp_is_where_the_sim_puts_it():
    camp = next(r for r in rows("DT_MapPlaces.csv") if r["Name"] == "RidgeCamp")
    assert abs(float(camp["GridXKm"]) * 1e5 - world_sim.CAMP_LOCAL_CM[0]) < 100
    assert abs(float(camp["GridYKm"]) * 1e5 - world_sim.CAMP_LOCAL_CM[1]) < 100


def test_bridges_and_crossings_sit_on_the_mara():
    # The DEM river and OSM's bridges are independent sources: agreement checks the whole projection.
    river = pts(next(r for r in rows("DT_MapRoutes.csv") if r["Name"] == "MaraRiver")["PointsKm"])
    for r in rows("DT_MapPlaces.csv"):
        if r["Kind"] in ("Bridge", "Crossing"):
            assert dist_to((float(r["GridXKm"]), float(r["GridYKm"])), river) < 0.3, r["Name"]


def test_kinds_and_credit():
    for r in rows("DT_MapPlaces.csv"):
        assert r["Kind"] in ("Gate", "Bridge", "Crossing", "Village", "Landmark", "Airstrip", "Camp"), r
        assert r["Approximate"] == ("true" if r["Kind"] == "Crossing" else "false"), r
    for r in rows("DT_MapRoutes.csv"):
        assert r["Kind"] in ("Road", "Track", "River", "Boundary"), r
        assert r["Graded"] == ("true" if r["Kind"] == "Road" else "false"), r
    import json
    osm = json.load(open(os.path.join(ROOT, "mara", "data", "sources", "osm_mara_extract.json")))
    assert "OpenStreetMap contributors" in osm["attribution"] and "ODbL" in osm["attribution"]


def test_camp_is_outside_the_reserve():
    # Shiv (2026-12-20): the camp sits in the conservancy, so night drives and off-road stay allowed near home.
    route = next(r for r in rows("DT_MapRoutes.csv") if r["Name"] == "ReserveBoundary")
    poly = pts(route["PointsKm"])
    cx, cy = (v / 1e5 for v in world_sim.CAMP_LOCAL_CM)
    inside = False
    for i in range(len(poly)):
        (x1, y1), (x2, y2) = poly[i], poly[i - 1]
        if (y1 > cy) != (y2 > cy) and cx < (x2 - x1) * (cy - y1) / (y2 - y1) + x1:
            inside = not inside
    assert not inside
    assert dist_to((cx, cy), poly + poly[:1]) > 1.0
