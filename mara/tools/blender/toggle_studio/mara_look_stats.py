"""mara_look_stats.py - measured look checks for a Mara still, alone or against a real Mara photo.

  python mara_look_stats.py render.png                       # numbers for one still
  python mara_look_stats.py render.png --ref real_mara.jpg   # plus per-region comparison
  python mara_look_stats.py render.png --json out.json --grid 4x3

Prints (numpy + Pillow only):
  clipped %   pixels at the top of the range (bar: under 0.5% unless a real light source)
  crushed %   pixels at the bottom (bar: under 0.5%)
  flat-pale % per tile: low-saturation, low-detail pixels - empty sky or bare ground (tell #1)
  colour shares: ground (golden grass / red soil), sky, hero (non-ground, non-sky), accent
               bar: ground+sky 70-90%, accent under 5%
  with --ref, per region (sky band, horizon band, ground band) and per tile:
     brightness and saturation delta (render minus ref), and sharpness ratio
     (Laplacian variance render/ref; outside 0.6-1.67 is a finding for the detail critic)
Complements realism_checks.py (doc 19 3b); written for doc 20 from Toggle Studio's frame-stats,
colour-check and colour-roles rules.
"""
import sys, json, argparse
import numpy as np
from PIL import Image

def load(p, size=None):
    im = Image.open(p).convert("RGB")
    if size: im = im.resize(size, Image.LANCZOS)
    a = np.asarray(im).astype(np.float32) / 255.0
    return a

def hsv(a):
    mx, mn = a.max(-1), a.min(-1)
    v = mx; s = np.where(mx > 1e-6, (mx - mn) / np.maximum(mx, 1e-6), 0)
    r, g, b = a[..., 0], a[..., 1], a[..., 2]
    d = np.maximum(mx - mn, 1e-6)
    h = np.where(mx == r, ((g - b) / d) % 6, np.where(mx == g, (b - r) / d + 2, (r - g) / d + 4)) * 60
    h = np.where(mx - mn < 1e-6, 0, h)
    return h, s, v

def lap_var(gray):
    k = (-4 * gray[1:-1, 1:-1] + gray[:-2, 1:-1] + gray[2:, 1:-1] + gray[1:-1, :-2] + gray[1:-1, 2:])
    return float(k.var())

def local_detail(gray):
    k = np.abs(-4 * gray[1:-1, 1:-1] + gray[:-2, 1:-1] + gray[2:, 1:-1] + gray[1:-1, :-2] + gray[1:-1, 2:])
    return np.pad(k, 1, mode="edge")

def stats(a, grid=(4, 3)):
    h, s, v = hsv(a)
    gray = a @ np.array([0.2126, 0.7152, 0.0722], np.float32)
    det = local_detail(gray)
    lum = gray
    out = {"clipped_pct": float((a.max(-1) >= 0.995).mean() * 100),
           "crushed_pct": float((a.max(-1) <= 0.01).mean() * 100),
           "mean_lum": float(lum.mean()), "mean_sat": float(s.mean())}
    flat = (s < 0.12) & (v > 0.55) & (det < 0.01)
    gx, gy = grid; H, W = lum.shape
    tiles = []
    for j in range(gy):
        for i in range(gx):
            t = flat[j * H // gy:(j + 1) * H // gy, i * W // gx:(i + 1) * W // gx]
            tiles.append(round(float(t.mean() * 100), 1))
    out["flat_pale_pct_tiles"] = tiles
    out["flat_pale_worst_tile"] = max(tiles)
    # colour roles for a savanna frame
    sky = (h >= 180) & (h <= 260) & (s > 0.03) & (v > 0.5)
    sky |= (s < 0.06) & (v > 0.80)                            # overcast / hazy sky
    ground = (h >= 8) & (h <= 65) & (s > 0.10) & (v > 0.12) & ~sky   # golden grass, red-brown soil, dust
    accent = (s > 0.55) & (v > 0.5) & ~ground & ~sky            # a lit flame, a red shuka, a sunset rim
    hero = ~(sky | ground | accent)
    out["shares_pct"] = {k: round(float(m.mean() * 100), 1) for k, m in
                         (("ground", ground), ("sky", sky), ("hero", hero), ("accent", accent))}
    gs = out["shares_pct"]["ground"] + out["shares_pct"]["sky"]
    fl = []
    if out["clipped_pct"] > 0.5: fl.append("clipped over 0.5%: lower sun/exposure or bloom")
    if out["crushed_pct"] > 0.5: fl.append("crushed over 0.5%: lift shadows with bounce, not ambient")
    if out["flat_pale_worst_tile"] > 15: fl.append(f"flat pale tile {out['flat_pale_worst_tile']}%: add haze layers, grass variation, clouds or a prop")
    if not 70 <= gs <= 90: fl.append(f"ground+sky {gs:.1f}% (bar 70-90): frame is {'too empty' if gs > 90 else 'too busy'}")
    if out["shares_pct"]["accent"] > 5: fl.append("accent over 5%: one accent, one place per shot")
    out["findings"] = fl
    return out, gray, s

def regions(arr):
    H = arr.shape[0]
    return {"sky_band": arr[: H // 3], "horizon_band": arr[H // 3: H // 2], "ground_band": arr[H // 2:]}

def compare(a, r, grid):
    _, ga, sa = stats(a, grid); _, gr, sr = stats(r, grid)
    res = {}
    for name in ("sky_band", "horizon_band", "ground_band"):
        A, R = regions(ga)[name], regions(gr)[name]
        SA, SR = regions(sa)[name], regions(sr)[name]
        lv = lap_var(A) / max(lap_var(R), 1e-9)
        res[name] = {"brightness_delta": round(float(A.mean() - R.mean()), 3),
                     "saturation_delta": round(float(SA.mean() - SR.mean()), 3),
                     "sharpness_ratio": round(lv, 2),
                     "finding": None if 0.6 <= lv <= 1.67 else ("too soft vs real" if lv < 0.6 else "too crisp/noisy vs real")}
    return res

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("render"); ap.add_argument("--ref"); ap.add_argument("--json"); ap.add_argument("--grid", default="4x3")
    o = ap.parse_args()
    grid = tuple(int(x) for x in o.grid.split("x"))
    a = load(o.render)
    s, _, _ = stats(a, grid)
    if o.ref:
        r = load(o.ref, size=(a.shape[1], a.shape[0]))
        s["vs_ref"] = compare(a, r, grid)
    print(json.dumps(s, indent=2))
    if o.json:
        json.dump(s, open(o.json, "w"), indent=2)
    return 1 if s["findings"] else 0

if __name__ == "__main__":
    sys.exit(main())
