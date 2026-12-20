#!/usr/bin/env python3
"""
Build Unreal-ready terrain for the Maasai Mara from real elevation data.

Source data: Copernicus DEM GLO-30 (30 m), read from the public AWS open-data bucket
`copernicus-dem-30m`. Attribution required when distributing (see README.md next to this file).

Outputs (per area):
  <name>_height_r16.png      16-bit greyscale heightmap for Landscape import
  <name>_rivers_mask.png     8-bit drainage mask traced from the terrain, graded by catchment size
  <name>_slope_mask.png      8-bit slope mask (0 = flat, 255 = >= 35 degrees)
  <name>_preview.png         hillshade + rivers preview for humans
  <name>_unreal_import.json  the Landscape import settings (XY/Z scale, size, elevation range)
  <name>_river_splines.json  smoothed river centrelines in Landscape-local cm, for Water plugin river splines

Usage:
  pip install rasterio pysheds pillow numpy
  python build_mara_terrain.py --out ./out            # full reserve + home-area slice
  python build_mara_terrain.py --out ./out --slice-center 35.05 -1.50 --slice-km 8
  python build_mara_terrain.py --out ./out --world-tiles 3,2 4,2 5,2 3,3 4,3 5,3 3,4 4,4 5,4   # open world, phase 1 (camp at 5,2)

Only standard, documented libraries are used; nothing here talks to Unreal directly.
"""
import argparse
import json
import math
import os
import urllib.request

import numpy as np
import rasterio
from rasterio.merge import merge
from rasterio.warp import Resampling, calculate_default_transform, reproject
from rasterio.transform import from_origin
from PIL import Image

TILE_URL = ("https://copernicus-dem-30m.s3.amazonaws.com/"
            "Copernicus_DSM_COG_10_{t}_DEM/Copernicus_DSM_COG_10_{t}_DEM.tif")
UTM_36S = "EPSG:32736"  # metric grid for the Mara (zone 36 south)
UE_SIZES = (505, 1009, 2017, 4033, 8129)  # Epic's recommended Landscape resolutions
ATTRIBUTION = ("Contains modified Copernicus DEM data (GLO-30). Produced using Copernicus WorldDEM-30 "
               "(c) DLR e.V. 2010-2014 and (c) Airbus Defence and Space GmbH 2014-2018 provided under "
               "COPERNICUS by the European Union and ESA; all rights reserved.")


def tile_names(lon_min, lat_min, lon_max, lat_max):
    names = []
    for lat in range(math.floor(lat_min), math.ceil(lat_max)):
        for lon in range(math.floor(lon_min), math.ceil(lon_max)):
            # Tiles are named by their south-west corner: S02_00_E034_00 covers lat -2..-1, lon 34..35
            ns = f"{'N' if lat >= 0 else 'S'}{abs(lat):02d}_00"
            ew = f"{'E' if lon >= 0 else 'W'}{abs(lon):03d}_00"
            names.append(f"{ns}_{ew}")
    return names


def fetch_tiles(names, cache_dir):
    os.makedirs(cache_dir, exist_ok=True)
    paths = []
    for t in names:
        p = os.path.join(cache_dir, f"{t}.tif")
        if not os.path.exists(p):
            print(f"downloading {t} ...")
            urllib.request.urlretrieve(TILE_URL.format(t=t), p)
        paths.append(p)
    return paths


def snap_bounds(bbox, transform):
    """Grow a lon/lat box outward to whole source pixels, so every crop shares the source grid exactly."""
    l, b_, r, t = bbox
    rx, ry = transform.a, -transform.e
    ox, oy = transform.c, transform.f
    return (ox + math.floor((l - ox) / rx) * rx, oy - math.ceil((oy - b_) / ry) * ry,
            ox + math.ceil((r - ox) / rx) * rx, oy - math.floor((oy - t) / ry) * ry)


def read_mosaic(paths, bbox, snap=False):
    srcs = [rasterio.open(p) for p in paths]
    try:
        bounds = snap_bounds(bbox, srcs[0].transform) if snap else tuple(bbox)
        mosaic, tf = merge(srcs, bounds=bounds)
        return mosaic[0], tf, srcs[0].crs
    finally:
        for s in srcs:
            s.close()


def flow_area_km2(paths, hydro_bbox, res_m=90.0):
    """Upstream catchment area (km2) for every cell of a wide hydrology box, on a UTM grid.

    The box must contain the rivers' headwaters (the Mau escarpment for the Mara), otherwise a river that
    enters from outside the box looks like a small stream.
    """
    if not hasattr(np, "in1d"):  # pysheds 0.5 still calls np.in1d, removed in NumPy 2.x
        np.in1d = np.isin
    import pyproj
    from pysheds.grid import Grid
    from pysheds.sview import Raster, ViewFinder

    dem_geo, geo_tf, geo_crs = read_mosaic(paths, hydro_bbox)
    h, w = dem_geo.shape
    l, b, r, t = hydro_bbox
    tf, ww, hh = calculate_default_transform(geo_crs, UTM_36S, w, h, left=l, bottom=b, right=r, top=t,
                                             resolution=res_m)
    dem = np.full((hh, ww), -9999.0, dtype=np.float64)
    reproject(dem_geo, dem, src_transform=geo_tf, src_crs=geo_crs, dst_transform=tf, dst_crs=UTM_36S,
              dst_nodata=-9999.0, resampling=Resampling.average)
    vf = ViewFinder(affine=tf, shape=dem.shape, crs=pyproj.Proj(UTM_36S), nodata=np.float64(-9999))
    grid = Grid(viewfinder=vf)
    filled = grid.resolve_flats(grid.fill_depressions(grid.fill_pits(Raster(dem, viewfinder=vf))))
    fdir = grid.flowdir(filled)
    acc = np.asarray(grid.accumulation(fdir), dtype=np.float64)
    return (acc * res_m * res_m / 1e6).astype(np.float32), tf, np.asarray(fdir).astype(np.int32)


# pysheds default D8 codes -> (row, col) step
D8 = {64: (-1, 0), 128: (-1, 1), 1: (0, 1), 2: (1, 1), 4: (1, 0), 8: (1, -1), 16: (0, -1), 32: (-1, -1)}


def trace_river_lines(flow, x_min, y_max, side_m, min_km2):
    """Follow D8 flow downstream for every channel >= min_km2 inside a square (UTM). Returns a list of
    rivers: {"catchment_km2": max area, "utm": [(x, y, area), ...]} ordered upstream -> downstream."""
    area, tf, fdir = flow
    res = tf.a
    rows, cols = area.shape
    c0 = max(int((x_min - tf.c) / res) - 1, 0)
    c1 = min(int((x_min + side_m - tf.c) / res) + 2, cols)
    r0 = max(int((tf.f - y_max) / res) - 1, 0)
    r1 = min(int((tf.f - (y_max - side_m)) / res) + 2, rows)

    def centre(r, c):
        return tf.c + (c + 0.5) * res, tf.f - (r + 0.5) * res

    def inside(r, c):
        x, y = centre(r, c)
        return x_min <= x <= x_min + side_m and y_max - side_m <= y <= y_max

    def down(r, c):
        step = D8.get(int(fdir[r, c]))
        if step is None:
            return None
        rr, cc = r + step[0], c + step[1]
        return (rr, cc) if 0 <= rr < rows and 0 <= cc < cols else None

    cand = {(r, c) for r in range(r0, r1) for c in range(c0, c1) if area[r, c] >= min_km2 and inside(r, c)}
    # At each junction the main stem continues from the inflow with the largest catchment
    main_up = {}
    for rc in cand:
        d = down(*rc)
        if d in cand and (d not in main_up or area[rc] > area[main_up[d]]):
            main_up[d] = rc
    heads = sorted(cand - set(main_up), key=lambda rc: -area[rc])  # cells with no inflow inside the square
    rivers = []
    for head in heads:
        pts, rc, joins = [], head, False
        while rc in cand:
            pts.append((*centre(*rc), float(area[rc])))
            d = down(*rc)
            if d in cand and main_up.get(d) != rc:  # flows into a larger river: add the junction, stop
                pts.append((*centre(*d), float(area[d])))
                joins = True
                break
            rc = d
        if len(pts) >= 3:
            own = pts[:-1] if joins else pts  # the junction cell carries the bigger river's catchment
            rivers.append({"catchment_km2": round(max(p[2] for p in own), 1), "joins_larger_river": joins,
                           "utm": pts})
    return rivers


def chaikin(pts, iterations=3):
    """Corner-cutting smoothing; keeps the end points so rivers still meet at junctions."""
    pts = np.asarray(pts, dtype=np.float64)
    for _ in range(iterations):
        if len(pts) < 3:
            break
        q = 0.75 * pts[:-1] + 0.25 * pts[1:]
        r = 0.25 * pts[:-1] + 0.75 * pts[1:]
        mid = np.empty((2 * len(q), pts.shape[1]))
        mid[0::2], mid[1::2] = q, r
        pts = np.vstack([pts[:1], mid, pts[-1:]])
    return pts


def channel_width_m(area_km2):
    """Rough bank-full width from catchment: ~8 m lugga at 50 km2, ~35 m for the Mara below the Talek."""
    return float(np.clip(8 + 12 * math.log10(max(area_km2, 50) / 50), 4, 60))


# Catchment sizes that map to the ends of the graded river mask (log scale)
RIVER_MAX_KM2 = 10000.0  # the Mara at the Tanzanian border drains roughly this order of area


def grade_rivers(area_km2, threshold_km2):
    """0 below threshold, then 0.25 (gully/lugga) .. 1.0 (Mara River) on a log scale of catchment area."""
    lo, hi = math.log10(threshold_km2), math.log10(RIVER_MAX_KM2)
    g = 0.25 + 0.75 * (np.log10(np.maximum(area_km2, threshold_km2)) - lo) / (hi - lo)
    return np.where(area_km2 >= threshold_km2, np.clip(g, 0, 1), 0.0).astype(np.float32)


def build_area(paths, bbox, size_px, out_dir, name, flow, river_threshold_km2=2.0, exact=None, z_range=None,
               grid_cell=None):
    """Build one square Landscape area.

    exact=(x_min, y_max, side_m) in UTM 36S places the square exactly (open-world grid tiles); otherwise it is
    centred on the bbox. z_range=(zmin, zmax) fixes the height encoding so neighbouring tiles share one Z scale.
    grid_cell=(col, row) marks an open-world tile: river splines are then written in the local space of the whole
    tiled Landscape (origin = top-left of tile x0_y0, Z relative to the middle of z_range).
    """
    lon_min, lat_min, lon_max, lat_max = bbox
    dem_geo, geo_tf, geo_crs = read_mosaic(paths, bbox, snap=exact is not None)

    # Square crop in metres, centred on the reprojected box, so Unreal gets a square Landscape.
    # Shrink 3% so the slightly rotated lon/lat box fully covers the square (no empty corners).
    if exact is not None:
        x0, y1, side_m = exact
        px = side_m / (size_px - 1)
        tf_out = from_origin(x0, y1, px, px)
    else:
        h, w = dem_geo.shape
        tf_box, wb, hb = calculate_default_transform(geo_crs, UTM_36S, w, h, left=lon_min, bottom=lat_min,
                                                     right=lon_max, top=lat_max, resolution=30.0)
        side_m = min(wb, hb) * 30.0 * 0.97
        cx, cy = tf_box.c + wb * 30.0 / 2, tf_box.f - hb * 30.0 / 2
        px = side_m / (size_px - 1)
        tf_out = from_origin(cx - side_m / 2, cy + side_m / 2, px, px)

    height = np.full((size_px, size_px), np.nan, dtype=np.float32)
    reproject(dem_geo, height, src_transform=geo_tf, src_crs=geo_crs, dst_nodata=np.nan,
              dst_transform=tf_out, dst_crs=UTM_36S, resampling=Resampling.cubic,
              # exact per-pixel transform for grid tiles, so neighbours agree on their shared edge
              **({"tolerance": 0.0} if exact is not None else {}))
    if np.isnan(height).any():
        raise RuntimeError(f"{name}: {int(np.isnan(height).sum())} empty pixels - widen the bbox or fetch more tiles")

    # Rivers: catchment area from the wide hydrology grid, resampled to this area
    flow_area, flow_tf, _ = flow
    area = np.zeros((size_px, size_px), dtype=np.float32)
    reproject(flow_area, area, src_transform=flow_tf, src_crs=UTM_36S, dst_transform=tf_out, dst_crs=UTM_36S,
              resampling=Resampling.max if px > 90 else Resampling.nearest)
    rivers = grade_rivers(area, river_threshold_km2)

    # River centrelines for Water-plugin splines, and a smooth mask drawn from them where the output is
    # finer than the 90 m hydrology grid (otherwise the mask shows 90 m stair-steps).
    x_min, y_max = tf_out.c, tf_out.f
    spline_min_km2 = max(river_threshold_km2 * 20, 20.0)
    lines = trace_river_lines(flow, x_min, y_max, side_m, spline_min_km2)
    mid_z = (float(np.nanmin(height)) + float(np.nanmax(height))) / 2 if z_range is None else sum(z_range) / 2
    off_x_cm, off_y_cm = (0.0, 0.0) if grid_cell is None else (grid_cell[0] * side_m * 100, grid_cell[1] * side_m * 100)
    splines = []
    for ln in lines:
        sm = chaikin(ln["utm"])
        cols_f = np.clip((sm[:, 0] - x_min) / px, 0, size_px - 1)
        rows_f = np.clip((y_max - sm[:, 1]) / px, 0, size_px - 1)
        z = height[rows_f.round().astype(int), cols_f.round().astype(int)]
        splines.append({
            "catchment_km2": ln["catchment_km2"],
            "joins_larger_river": ln["joins_larger_river"],
            "width_m": round(channel_width_m(ln["catchment_km2"]), 1),
            # Unreal local space of the Landscape actor: X east, Y south, Z relative to the actor
            "points_cm": [[round(float(c * px * 100 + off_x_cm), 1), round(float(r * px * 100 + off_y_cm), 1),
                           round(float((zz - mid_z) * 100), 1)] for c, r, zz in zip(cols_f, rows_f, z)],
            "_px": list(zip(cols_f.tolist(), rows_f.tolist())),
        })
    if px < 90:
        from PIL import ImageDraw, ImageFilter
        soft = Image.fromarray((rivers * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(90 / px / 2))
        draw_img = Image.new("L", (size_px, size_px), 0)
        d = ImageDraw.Draw(draw_img)
        for sp in sorted(splines, key=lambda s_: s_["catchment_km2"]):
            g = float(grade_rivers(np.array([sp["catchment_km2"]], dtype=np.float32), river_threshold_km2)[0])
            d.line(sp["_px"], fill=int(g * 255), width=max(1, int(round(sp["width_m"] / px))), joint="curve")
        # channels too small for a spline keep the (softened) traced mask, at reduced strength
        rivers = np.maximum(np.asarray(draw_img, dtype=np.float32) / 255,
                            np.where(np.asarray(draw_img) > 0, 0, np.asarray(soft, dtype=np.float32) / 255 * 0.8))
    for sp in splines:
        sp.pop("_px")

    hmin, hmax = float(height.min()), float(height.max())
    zmin, zmax = (hmin, hmax) if z_range is None else (float(z_range[0]), float(z_range[1]))
    rng = max(zmax - zmin, 1.0)
    if z_range is not None and (height.min() < zmin or height.max() > zmax):
        raise RuntimeError(f"{name}: heights {height.min():.1f}-{height.max():.1f} m outside fixed z_range")
    h16 = np.round((height - zmin) / rng * 65535).astype(np.uint16)
    gy, gx = np.gradient(height, px)
    slope_deg = np.degrees(np.arctan(np.hypot(gx, gy)))

    os.makedirs(out_dir, exist_ok=True)
    Image.fromarray(h16).save(os.path.join(out_dir, f"{name}_height_r16.png"))
    Image.fromarray((rivers * 255).astype(np.uint8)).save(os.path.join(out_dir, f"{name}_rivers_mask.png"))
    Image.fromarray((np.clip(slope_deg / 35.0, 0, 1) * 255).astype(np.uint8)).save(
        os.path.join(out_dir, f"{name}_slope_mask.png"))
    save_preview(height, rivers, px, os.path.join(out_dir, f"{name}_preview.png"))

    # Unreal Landscape: 16-bit spans -256..+256 m at Z scale 100 -> Z scale = range / 512 * 100
    info = {
        "name": name,
        "bbox_lonlat": [round(v, 6) for v in (lon_min, lat_min, lon_max, lat_max)],
        "projection": UTM_36S,
        "utm_origin_top_left_m": [round(tf_out.c, 2), round(tf_out.f, 2)],
        "size_px": size_px,
        "side_km": round(side_m / 1000, 3),
        "metres_per_px": round(px, 3),
        "elevation_min_m": round(zmin, 1),
        "elevation_max_m": round(zmax, 1),
        "terrain_min_max_m": [round(hmin, 1), round(hmax, 1)],
        "largest_catchment_km2": round(float(area.max()), 1),
        "unreal_import": {
            "resolution": f"{size_px} x {size_px}",
            "scale_x_cm": round(px * 100, 3),
            "scale_y_cm": round(px * 100, 3),
            "scale_z": round(rng / 512.0 * 100, 4),
            "note": "Heightmap mid-value (32768) sits at the actor's Z; real elevation there is "
                    f"{round((zmin + zmax) / 2, 1)} m above sea level.",
        },
        "rivers_mask": {
            "threshold_km2": river_threshold_km2,
            "encoding": f"0 = no channel; 64..255 = log10 catchment from {river_threshold_km2} to {RIVER_MAX_KM2:g} km2",
        },
        "attribution": ATTRIBUTION,
    }
    with open(os.path.join(out_dir, f"{name}_unreal_import.json"), "w") as f:
        json.dump(info, f, indent=2)
    with open(os.path.join(out_dir, f"{name}_river_splines.json"), "w") as f:
        json.dump({"name": name, "space": "Landscape actor local, cm; X east, Y south, Z relative to actor",
                   "min_catchment_km2": spline_min_km2, "rivers": splines, "attribution": ATTRIBUTION}, f)
    if grid_cell is not None:
        info["world_grid"] = {"cell": list(grid_cell), "tile_side_m": side_m,
                              "unreal_tiled_import": "all mara_world_x*_y* heightmaps as ONE Landscape; same Z scale",
                              "splines": "already in whole-Landscape local space; import each tile with clear=False"}
        with open(os.path.join(out_dir, f"{name}_unreal_import.json"), "w") as f:
            json.dump(info, f, indent=2)
    print(f"{name}: {info['side_km']} km square, {px:.2f} m/px, terrain {hmin:.0f}-{hmax:.0f} m, "
          f"largest catchment {area.max():.0f} km2, {len(splines)} river splines")
    return info


# Open-world grid: hero-tile-sized squares (2017 px at 3.868 m) anchored so the Crossing Day hero tile is one cell.
WORLD_TILE_SIDE_M = 7798.785            # = hero tile: 2016 px * 3.868 m (from mara_home_slice_unreal_import.json)
WORLD_HERO_ORIGIN = (723648.57, 9842406.21)  # hero tile's top-left, UTM 36S
WORLD_HERO_CELL = (3, 4)                # (col, row) of the hero tile in a 9 x 9 grid covering the full map
WORLD_GRID_N = 9
# One height encoding for every tile (full-map range 1376-2251 m, padded) so seams match; 1.4 cm per step.
WORLD_Z_RANGE = (1350.0, 2280.0)


def world_tile_origin(col, row, side_m=WORLD_TILE_SIDE_M, hero_origin=WORLD_HERO_ORIGIN, hero_cell=WORLD_HERO_CELL):
    """Top-left (x_min, y_max) in UTM 36S of grid cell (col, row); rows run south. Neighbours share an edge
    exactly, so the last pixel column of one tile is the first of the next (as Unreal's tiled import expects)."""
    hc, hr = hero_cell
    return hero_origin[0] + (col - hc) * side_m, hero_origin[1] - (row - hr) * side_m


def utm_square_bbox_lonlat(x_min, y_max, side_m, pad_deg=0.01):
    """Lon/lat box covering a UTM square, padded so resampling has data past the edges."""
    from pyproj import Transformer
    t = Transformer.from_crs(UTM_36S, "EPSG:4326", always_xy=True)
    corners = [t.transform(x, y) for x in (x_min, x_min + side_m) for y in (y_max, y_max - side_m)]
    lons, lats = zip(*corners)
    return [min(lons) - pad_deg, min(lats) - pad_deg, max(lons) + pad_deg, max(lats) + pad_deg]


def save_preview(height, rivers, px, path):
    gy, gx = np.gradient(height, px)
    az, alt = np.radians(315), np.radians(40)
    slope = np.arctan(np.hypot(gx, gy))
    aspect = np.arctan2(-gx, gy)
    shade = np.sin(alt) * np.cos(slope) + np.cos(alt) * np.sin(slope) * np.cos(az - aspect)
    shade = np.clip(shade, 0, 1)
    t = (height - height.min()) / max(np.ptp(height), 1)
    # savannah-ish colour ramp: low gold -> high olive
    base = np.stack([0.78 - 0.30 * t, 0.66 - 0.12 * t, 0.36 - 0.10 * t], -1)
    rgb = base * (0.35 + 0.65 * shade[..., None])
    m = np.clip((rivers - 0.25) / 0.75, 0, 1)[..., None] ** 0.7  # big rivers strong, gullies faint
    rgb = rgb * (1 - m) + np.array([0.10, 0.30, 0.80]) * m
    img = Image.fromarray((np.clip(rgb, 0, 1) * 255).astype(np.uint8))
    if img.width > 1600:
        img = img.resize((1600, 1600), Image.LANCZOS)
    img.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", default="out")
    ap.add_argument("--cache", default="dem_cache")
    ap.add_argument("--bbox", nargs=4, type=float, default=[34.80, -1.80, 35.45, -1.15],
                    metavar=("LON_MIN", "LAT_MIN", "LON_MAX", "LAT_MAX"),
                    help="Full area (default covers the National Reserve and Mara Triangle)")
    ap.add_argument("--size", type=int, default=4033, choices=UE_SIZES)
    ap.add_argument("--slice-center", nargs=2, type=float, default=None, metavar=("LON", "LAT"))
    ap.add_argument("--slice-km", type=float, default=8.0)
    ap.add_argument("--slice-size", type=int, default=1009, choices=UE_SIZES)
    ap.add_argument("--slice-name", default="mara_home_slice")
    ap.add_argument("--world-tiles", nargs="+", default=None, metavar="COL,ROW",
                    help="open-world grid tiles to build, e.g. 2,3 3,3 4,3 (hero is 3,4), or 'all' for 9x9")
    ap.add_argument("--hydro-bbox", nargs=4, type=float, default=[34.40, -1.99, 35.99, -0.40],
                    metavar=("LON_MIN", "LAT_MIN", "LON_MAX", "LAT_MAX"),
                    help="Wide box for river tracing; must include the Mau headwaters of the Mara")
    a = ap.parse_args()

    hb = a.hydro_bbox
    paths = fetch_tiles(tile_names(*hb), a.cache)
    print("tracing drainage over the hydrology box (this takes a minute) ...")
    flow = flow_area_km2(paths, hb)
    build_area(paths, a.bbox, a.size, a.out, "mara_full", flow, river_threshold_km2=2.0)

    if a.slice_center:
        lon, lat = a.slice_center
        half_deg_lat = a.slice_km / 2 / 110.574
        half_deg_lon = a.slice_km / 2 / (111.320 * math.cos(math.radians(lat)))
        sb = [lon - half_deg_lon, lat - half_deg_lat, lon + half_deg_lon, lat + half_deg_lat]
        build_area(paths, sb, a.slice_size, a.out, a.slice_name, flow, river_threshold_km2=0.3)

    if a.world_tiles is not None:
        cells = ([(c, r) for r in range(WORLD_GRID_N) for c in range(WORLD_GRID_N)] if a.world_tiles == ["all"]
                 else [tuple(int(v) for v in t.split(",")) for t in a.world_tiles])
        for c, r in cells:
            x0, y1 = world_tile_origin(c, r)
            bb = utm_square_bbox_lonlat(x0, y1, WORLD_TILE_SIDE_M)
            build_area(paths, bb, 2017, a.out, f"mara_world_x{c}_y{r}", flow, river_threshold_km2=0.3,
                       exact=(x0, y1, WORLD_TILE_SIDE_M), z_range=WORLD_Z_RANGE, grid_cell=(c, r))

if __name__ == "__main__":
    main()
