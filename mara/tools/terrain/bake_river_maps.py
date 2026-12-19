"""MARA river maps: flow, depth and foam baked from the river splines (the idea behind the Godot add-on Waterways,
github.com/Arnklit/Waterways, MIT, re-done for Unreal; no code copied).

Waterways bakes flow and foam maps from a river's curve so the water speeds up mid-channel and on steep stretches and
foams at the banks. Unreal's Water plugin gives each river one velocity per spline point, the same across the
width. This script bakes the detail on top, from the same splines build_mara_terrain.py exports:

  <name>_river_maps.png   RGBA, linear (sRGB off), one pixel per Landscape vertex:
      R, G  flow velocity: X east, Y south (the Landscape's axes); 128 = still, 255 = +MAX_SPEED
      B     depth: 0 = dry bank or no river, 255 = DEPTH_SCALE_M
      A     foam: 0..1
  <name>_river_maps.json  encoding, per-river hydraulics, and per spline point velocity/depth for the Water plugin
                          (unreal/Scripts/mara_import_rivers.py reads it)
  <name>_river_maps_preview.png  speed in blue to white, foam in white, over the hillshade

The bake is "bankfull" (stage 1.0). Seasons change the river: at runtime scale depth by the stage from the weather sim,
and speed by stage^(2/3) (Manning's equation), instead of re-baking.

Hydraulics (simple, documented, tunable):
  bankfull max depth  d = 0.27 * width^0.6 m       (hydraulic geometry: Mara 33 m wide -> 2.2 m, a gully 8 m -> 0.9 m)
  mean speed          V = (1/n) * R^(2/3) * S^(1/2) (Manning; n = 0.035 natural channel, R = mean depth = 2/3 d,
                                                    S = bed slope fitted over +-1 km of the spline;
                                                    capped at 2.4 m/s, since DEM steps fake drops)
  across the channel  depth d * (1 - u^2), speed V * 1.25 * (1 - u^4), u = distance from centre / half width

  python mara/tools/terrain/bake_river_maps.py mara/terrain/mara_home_slice
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image

MAX_SPEED = 3.0       # m/s at R/G = 0 or 255
DEPTH_SCALE_M = 4.0   # m at B = 255
MANNING_N = 0.035
SLOPE_WINDOW_M = 1000.0
MIN_SLOPE = 2e-4      # 30 m DEM steps flatten some stretches to zero; real rivers here never are
MAX_MEAN_SPEED = 2.4  # m/s; DEM steps can fake a steep drop. Mid-channel peak = 1.25x = 3.0 = MAX_SPEED
FOAM_BANK_START = 0.75
RIFFLE_SLOPE = (0.004, 0.012)  # bed slope where riffle foam starts / is full; the Mara's median is ~0.0015


def depth_from_width(width_m):
    return 0.27 * width_m ** 0.6


def manning_speed(max_depth_m, slope):
    r = max_depth_m * 2.0 / 3.0
    return min((1.0 / MANNING_N) * r ** (2.0 / 3.0) * math.sqrt(max(slope, MIN_SLOPE)), MAX_MEAN_SPEED)


def smoothstep(e0, e1, x):
    t = np.clip((x - e0) / (e1 - e0), 0.0, 1.0)
    return t * t * (3 - 2 * t)


def point_slopes(pts_m):
    """Bed slope at each spline point: least-squares line of z against distance along the river, +-SLOPE_WINDOW_M."""
    s = np.concatenate([[0.0], np.cumsum(np.linalg.norm(np.diff(pts_m[:, :2], axis=0), axis=1))])
    z = pts_m[:, 2]
    out = np.empty(len(pts_m))
    for i, si in enumerate(s):
        m = np.abs(s - si) <= SLOPE_WINDOW_M
        if m.sum() < 2:
            out[i] = MIN_SLOPE
            continue
        ss, zz = s[m] - s[m].mean(), z[m] - z[m].mean()
        den = (ss * ss).sum()
        out[i] = max(-(ss * zz).sum() / den if den > 0 else 0.0, MIN_SLOPE)
    return out


def bake(rivers, size_px, metres_per_px):
    """rivers: list of dicts with points_m (N x 3, Landscape-local metres: X east, Y south, Z up), width_m,
    catchment_km2. Returns (flow (H,W,2) m/s, depth (H,W) m, foam (H,W), per-river info)."""
    h = w = size_px
    best_u = np.full((h, w), np.inf)        # normalised distance from the centre line of the river that owns the pixel
    flow = np.zeros((h, w, 2))
    depth = np.zeros((h, w))
    slope_px = np.zeros((h, w))
    speed_mean = np.zeros((h, w))
    cover = np.zeros((h, w), np.int16)      # how many rivers reach this pixel (confluences foam)
    info = []
    for river in rivers:
        p = np.asarray(river["points_m"], float)
        half = river["width_m"] / 2.0
        dmax = depth_from_width(river["width_m"])
        slopes = point_slopes(p)
        speeds = np.array([manning_speed(dmax, s) for s in slopes])
        info.append({"index": river.get("index"), "width_m": river["width_m"], "catchment_km2": river["catchment_km2"],
                     "max_depth_m": round(dmax, 2),
                     "slope_median": float(np.median(slopes)),
                     "mean_speed_m_s": [round(float(speeds.min()), 2), round(float(np.median(speeds)), 2),
                                        round(float(speeds.max()), 2)],
                     "point_velocity_cm_s": [round(float(v) * 100.0, 1) for v in speeds],
                     "point_depth_cm": round(dmax * 100.0, 1)})
        mine = np.zeros((h, w), bool)
        for i in range(len(p) - 1):
            a, b = p[i, :2], p[i + 1, :2]
            seg = b - a
            L = float(np.linalg.norm(seg))
            if L < 1e-6:
                continue
            t = seg / L
            lo = np.floor((np.minimum(a, b) - half) / metres_per_px).astype(int)
            hi = np.ceil((np.maximum(a, b) + half) / metres_per_px).astype(int)
            c0, r0 = max(lo[0], 0), max(lo[1], 0)
            c1, r1 = min(hi[0], w - 1), min(hi[1], h - 1)
            if c0 > c1 or r0 > r1:
                continue
            cols, rows = np.meshgrid(np.arange(c0, c1 + 1), np.arange(r0, r1 + 1))
            px = np.stack([cols * metres_per_px, rows * metres_per_px], -1)
            along = np.clip(((px - a) @ t), 0.0, L)
            dist = np.linalg.norm(px - (a + along[..., None] * t), axis=-1)
            u = dist / half
            k = along / L
            v_mean = speeds[i] * (1 - k) + speeds[i + 1] * k
            s_here = slopes[i] * (1 - k) + slopes[i + 1] * k
            inside = u < 1.0
            win = (slice(r0, r1 + 1), slice(c0, c1 + 1))
            mine[win] |= inside
            take = inside & (u < best_u[win])
            if not take.any():
                continue
            bu = best_u[win]; bu[take] = u[take]
            v = v_mean * 1.25 * (1 - u ** 4)
            f = flow[win]; f[take] = (v[..., None] * t)[take]
            d = depth[win]; d[take] = (dmax * (1 - u ** 2))[take]
            sp = slope_px[win]; sp[take] = s_here[take]
            sm = speed_mean[win]; sm[take] = v_mean[take]
        cover += mine
    u = np.where(np.isfinite(best_u), best_u, 1.0)
    wet = np.isfinite(best_u)
    bank = smoothstep(FOAM_BANK_START, 1.0, u) * np.clip(speed_mean / 1.5, 0, 1) * 0.5
    riffle = np.clip((slope_px - RIFFLE_SLOPE[0]) / (RIFFLE_SLOPE[1] - RIFFLE_SLOPE[0]), 0, 1) * (1 - u ** 2)
    confluence = np.where(cover >= 2, 0.7 * (1 - u), 0.0)
    foam = np.where(wet, np.maximum.reduce([bank, riffle, confluence]), 0.0)
    return flow, depth, np.clip(foam, 0, 1), info


def encode(flow, depth, foam):
    rgba = np.zeros(depth.shape + (4,), np.uint8)
    rgba[..., :2] = np.clip(np.round(128 + 127 * flow / MAX_SPEED), 1, 255)
    rgba[..., 2] = np.clip(np.round(depth / DEPTH_SCALE_M * 255), 0, 255)
    rgba[..., 3] = np.clip(np.round(foam * 255), 0, 255)
    return rgba


def decode(rgba):
    flow = (rgba[..., :2].astype(float) - 128) / 127 * MAX_SPEED
    return flow, rgba[..., 2] / 255.0 * DEPTH_SCALE_M, rgba[..., 3] / 255.0


def preview(height16, flow, foam, depth):
    hgt = height16.astype(float)
    gy, gx = np.gradient(hgt)
    shade = np.clip(0.6 + (gx - gy) / (np.percentile(np.abs(gx) + np.abs(gy), 99) + 1e-9) * 0.4, 0, 1)
    img = np.stack([shade * 200 + 30] * 3, -1)
    sp = np.clip(np.linalg.norm(flow, axis=-1) / MAX_SPEED, 0, 1)
    wet = depth > 0
    water = np.stack([40 + 215 * sp, 90 + 165 * sp, 200 + 55 * sp], -1)
    img[wet] = water[wet]
    img = img * (1 - foam[..., None]) + 255 * foam[..., None]
    return np.clip(img, 0, 255).astype(np.uint8)


def main(argv):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("prefix", help="e.g. mara/terrain/mara_home_slice (reads _river_splines.json, _unreal_import.json)")
    ap.add_argument("--out", default=None, help="output folder (default: next to the inputs)")
    a = ap.parse_args(argv)
    meta = json.load(open(a.prefix + "_unreal_import.json"))
    spl = json.load(open(a.prefix + "_river_splines.json"))
    size, mpp = int(meta["size_px"]), float(meta["metres_per_px"])
    rivers = [{"index": i, "points_m": (np.asarray(r["points_cm"], float) / 100.0).tolist(), "width_m": r["width_m"],
               "catchment_km2": r["catchment_km2"]} for i, r in enumerate(spl["rivers"]) if len(r["points_cm"]) >= 2]
    flow, depth, foam, info = bake(rivers, size, mpp)
    out = a.out or os.path.dirname(a.prefix) or "."
    name = os.path.basename(a.prefix)
    os.makedirs(out, exist_ok=True)
    # A river narrower than ~2 pixels can't be drawn across its width (the full-area map is 69 m/px): keep only the
    # per-point data there, which the Water plugin uses anyway.
    texture_ok = max(r["width_m"] for r in rivers) >= 2 * mpp
    if texture_ok:
        Image.fromarray(encode(flow, depth, foam), "RGBA").save(os.path.join(out, f"{name}_river_maps.png"))
        h16 = np.array(Image.open(a.prefix + "_height_r16.png"))
        Image.fromarray(preview(h16, flow, foam, depth)).save(os.path.join(out, f"{name}_river_maps_preview.png"))
    report = {
        "name": name, "source": os.path.basename(a.prefix) + "_river_splines.json",
        "texture": f"{name}_river_maps.png" if texture_ok else None,
        "texture_note": None if texture_ok else f"skipped: {mpp:.1f} m/px is coarser than half the widest river; "
                                                "per-point velocity/depth below are still valid",
        "encoding": {"R": "flow X (east), m/s = (R-128)/127*max_speed", "G": "flow Y (south), same scale",
                     "B": "depth m = B/255*depth_scale", "A": "foam 0..1", "srgb": False,
                     "max_speed_m_s": MAX_SPEED, "depth_scale_m": DEPTH_SCALE_M,
                     "pixel": "one per Landscape vertex, same grid as the heightmap"},
        "stage": "bankfull (1.0): scale depth by stage and speed by stage^(2/3) at runtime",
        "hydraulics": {"manning_n": MANNING_N, "slope_window_m": SLOPE_WINDOW_M, "min_slope": MIN_SLOPE,
                       "max_mean_speed_m_s": MAX_MEAN_SPEED,
                       "riffle_slope": RIFFLE_SLOPE, "depth": "0.27 * width^0.6", "lateral": "depth*(1-u^2), speed*1.25*(1-u^4)"},
        "wet_fraction": round(float((depth > 0).mean()), 4),
        "rivers": info,
        "inspired_by": "Waterways (Godot add-on by Kasper Arnklit Frandsen, MIT): ideas only, no code",
    }
    with open(os.path.join(out, f"{name}_river_maps.json"), "w") as f:
        json.dump(report, f, indent=1)
    big = max(info, key=lambda r: r["catchment_km2"])
    print(("" if texture_ok else "(no texture: map too coarse) ") + f"{name}: {len(info)} rivers, wet {report['wet_fraction']:.2%} of the map; main river "
          f"{big['width_m']} m wide, {big['max_depth_m']} m deep, mean speed {big['mean_speed_m_s']} m/s (min/median/max)")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
