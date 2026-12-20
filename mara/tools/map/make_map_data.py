#!/usr/bin/env python3
"""Builds the reserve map as game data: DT_MapPlaces.csv (gates, bridges, crossings, villages, landmarks, airstrips,
Ridge Camp) and DT_MapRoutes.csv (main roads, rivers, the reserve boundary), in grid km on the 9 x 9 world grid.

Sources:
  * mara/data/sources/osm_mara_extract.json: roads, rivers, gates and places from OpenStreetMap (ODbL), fetched
    through Nominatim and simplified to about 20 m. Credit: "(c) OpenStreetMap contributors".
  * mara/terrain/mara_full_river_splines.json: the Mara River itself, traced from the Copernicus DEM (OSM only had
    short pieces of it).
  * Ridge Camp is fictional; its spot comes from world_sim.CAMP_LOCAL_CM.
  * Wildebeest crossings are APPROXIMATE: put on the DEM river nearest a known landmark. Check against a crossing map.

Grid km: x east, y south, from the top-left corner of grid cell (0,0), the same frame as world_sim and the demo.
Run:  python mara/tools/map/make_map_data.py
"""
import csv
import json
import math
import os
import sys

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", ".."))
DATA = os.path.join(ROOT, "mara", "data")
sys.path.insert(0, os.path.join(ROOT, "mara", "sim"))
import world_sim  # noqa: E402

UTM_36S = "EPSG:32736"
# Same numbers as mara/tools/terrain/build_mara_terrain.py (checked by test_map_data.py).
TILE_SIDE_M = 7798.785
HERO_ORIGIN = (723648.57, 9842406.21)
HERO_CELL = (3, 4)
GRID_N = 9
GRID_ORIGIN = (HERO_ORIGIN[0] - HERO_CELL[0] * TILE_SIDE_M, HERO_ORIGIN[1] + HERO_CELL[1] * TILE_SIDE_M)
GRID_KM = GRID_N * TILE_SIDE_M / 1000.0

# Crossings: (name, display name, landmark the river point is nearest to, note).
CROSSINGS = [
    ("LookoutCrossing", "Crossing below Lookout Hill", "LookoutHill", "Approximate: the river point nearest Lookout Hill"),
    ("SerenaCrossing", "Crossing near Iseiya", "IseiyaCampsite", "Approximate: the river point nearest Iseiya campsite"),
]
PLACE_FIELDS = ["Name", "DisplayName", "Kind", "Lon", "Lat", "GridXKm", "GridYKm", "Approximate", "Source", "Notes"]
ROUTE_FIELDS = ["Name", "DisplayName", "Kind", "Graded", "PointsKm", "Source", "Notes"]


def transformers():
    from pyproj import Transformer
    return (Transformer.from_crs("EPSG:4326", UTM_36S, always_xy=True),
            Transformer.from_crs(UTM_36S, "EPSG:4326", always_xy=True))


def to_grid(fwd, lon, lat):
    e, n = fwd.transform(lon, lat)
    return (e - GRID_ORIGIN[0]) / 1000.0, (GRID_ORIGIN[1] - n) / 1000.0


def mara_river_km():
    """The Mara River (largest catchment) from the DEM splines, in grid km."""
    with open(os.path.join(ROOT, "mara", "terrain", "mara_full_unreal_import.json")) as f:
        ox, oy = json.load(f)["utm_origin_top_left_m"]
    with open(os.path.join(ROOT, "mara", "terrain", "mara_full_river_splines.json")) as f:
        river = max(json.load(f)["rivers"], key=lambda r: r["catchment_km2"])
    dx, dy = (ox - GRID_ORIGIN[0]) / 1000.0, (GRID_ORIGIN[1] - oy) / 1000.0
    return [(p[0] / 1e5 + dx, p[1] / 1e5 + dy) for p in river["points_cm"]]


def thin(points, step_km):
    out = [points[0]]
    for p in points[1:]:
        if math.dist(p, out[-1]) >= step_km:
            out.append(p)
    if out[-1] != points[-1]:
        out.append(points[-1])
    return out


def inside(p):
    return 0.0 <= p[0] <= GRID_KM and 0.0 <= p[1] <= GRID_KM


def fmt(points):
    return "|".join(f"{x:.3f}:{y:.3f}" for x, y in points)


def build():
    fwd, back = transformers()
    with open(os.path.join(DATA, "sources", "osm_mara_extract.json")) as f:
        osm = json.load(f)
    places, by_name = [], {}
    for p in osm["points"]:
        x, y = to_grid(fwd, p["lon"], p["lat"])
        row = dict(Name=p["name"], DisplayName=p["display"], Kind=p["kind"], Lon=f"{p['lon']:.5f}",
                   Lat=f"{p['lat']:.5f}", GridXKm=f"{x:.3f}", GridYKm=f"{y:.3f}", Approximate="false",
                   Source="OpenStreetMap (ODbL)", Notes="")
        places.append(row)
        by_name[p["name"]] = (x, y)
    river = mara_river_km()
    for name, disp, near, note in CROSSINGS:
        lx, ly = by_name[near]
        x, y = min(river, key=lambda q: math.dist(q, (lx, ly)))
        lon, lat = back.transform(GRID_ORIGIN[0] + x * 1000.0, GRID_ORIGIN[1] - y * 1000.0)
        places.append(dict(Name=name, DisplayName=disp, Kind="Crossing", Lon=f"{lon:.5f}", Lat=f"{lat:.5f}",
                           GridXKm=f"{x:.3f}", GridYKm=f"{y:.3f}", Approximate="true",
                           Source="DEM river (Copernicus) + OSM landmark", Notes=note + "; check against a crossing map"))
    cx, cy = world_sim.CAMP_LOCAL_CM[0] / 1e5, world_sim.CAMP_LOCAL_CM[1] / 1e5
    lon, lat = back.transform(GRID_ORIGIN[0] + cx * 1000.0, GRID_ORIGIN[1] - cy * 1000.0)
    places.append(dict(Name="RidgeCamp", DisplayName="Ridge Camp", Kind="Camp", Lon=f"{lon:.5f}", Lat=f"{lat:.5f}",
                       GridXKm=f"{cx:.3f}", GridYKm=f"{cy:.3f}", Approximate="false", Source="game (fictional camp)",
                       Notes="The player's lodge: 15 tents on the east bank of the river, in the home conservancy, 1.6 km north of the reserve"))

    routes = []
    for line in osm["lines"]:
        pts = [to_grid(fwd, lo, la) for lo, la in line["lonlat"]]
        if line["kind"] == "Boundary":
            pts = [(min(max(x, 0.0), GRID_KM), min(max(y, 0.0), GRID_KM)) for x, y in pts]
            note = "Clamped to the world grid where it runs past the edge"
        else:
            pts = [p for p in pts if inside(p)]
            note = ""
        routes.append(dict(Name=line["name"], DisplayName=line["display"], Kind=line["kind"],
                           Graded="true" if line["surface"] == "Graded" else "false", PointsKm=fmt(pts),
                           Source=f"OpenStreetMap {line['osm']} (ODbL)", Notes=note))
    routes.append(dict(Name="MaraRiver", DisplayName="Mara River", Kind="River", Graded="false",
                       PointsKm=fmt(thin([p for p in river if inside(p)], 0.25)),
                       Source="Copernicus DEM (mara_full_river_splines.json)",
                       Notes="Every 250 m of the DEM trace. The 1.5 km either side is the Mara River Zone (no off-road)"))
    return places, routes


def write(path, fields, rows):
    with open(path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields, lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def main():
    places, routes = build()
    write(os.path.join(DATA, "DT_MapPlaces.csv"), PLACE_FIELDS, places)
    write(os.path.join(DATA, "DT_MapRoutes.csv"), ROUTE_FIELDS, routes)
    print(f"wrote {len(places)} places and {len(routes)} routes")


if __name__ == "__main__":
    main()
