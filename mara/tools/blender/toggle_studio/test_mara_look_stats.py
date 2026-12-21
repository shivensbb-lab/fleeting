"""Sandbox tests for mara_look_stats.py (numpy + Pillow, no Blender)."""
import json
import subprocess
import sys
from pathlib import Path

import numpy as np
from PIL import Image

from mara_look_stats import compare, stats

HERE = Path(__file__).resolve().parent

SKY = (0.45, 0.62, 0.85)       # blue sky
GRASS = (0.72, 0.58, 0.30)     # gold red oat grass
SOIL = (0.55, 0.32, 0.20)      # red-brown murram
ANIMAL = (0.30, 0.30, 0.31)    # grey elephant
SHUKA = (0.85, 0.10, 0.08)     # red accent


def _savanna(h=120, w=160, seed=0, sky_rows=40, animal=True, accent=True):
    rng = np.random.default_rng(seed)
    a = np.zeros((h, w, 3), np.float32)
    a[:sky_rows] = SKY
    a[sky_rows:] = GRASS
    a[sky_rows + 40:, : w // 3] = SOIL
    if animal:
        a[45:95, 50:110] = ANIMAL
    if accent:
        a[95:100, 120:124] = SHUKA
    a += rng.normal(0, 0.03, a.shape).astype(np.float32)   # texture, so nothing reads as flat
    return np.clip(a, 0.02, 0.97)


def test_balanced_savanna_frame_has_no_findings():
    s, _, _ = stats(_savanna())
    assert s["clipped_pct"] == 0 and s["crushed_pct"] == 0
    sh = s["shares_pct"]
    assert 70 <= sh["ground"] + sh["sky"] <= 90
    assert 0 < sh["accent"] < 5
    assert sh["hero"] > 5
    assert s["findings"] == []


def test_blown_sky_is_clipped_and_flat_pale():
    a = _savanna()
    a[:30] = 1.0                       # blown-out, featureless sky
    s, _, _ = stats(a)
    assert s["clipped_pct"] > 0.5
    assert s["flat_pale_worst_tile"] > 15
    joined = " ".join(s["findings"])
    assert "clipped" in joined and "flat pale" in joined


def test_empty_frame_and_accent_everywhere_are_flagged():
    s, _, _ = stats(_savanna(animal=False, accent=False))
    assert any("too empty" in f for f in s["findings"])
    a = _savanna()
    a[60:80, :] = SHUKA                # the accent in many places means nothing
    s, _, _ = stats(a)
    assert any("accent over 5%" in f for f in s["findings"])


def test_compare_flags_a_render_softer_than_the_real_photo():
    real = _savanna(seed=1)
    soft = _savanna(seed=1)
    soft[:] = np.asarray(Image.fromarray((soft * 255).astype(np.uint8)).resize((40, 30)).resize((160, 120)),
                         np.float32) / 255.0
    res = compare(soft, real, (4, 3))
    assert res["ground_band"]["finding"] == "too soft vs real"
    same = compare(real, real, (4, 3))
    assert all(v["finding"] is None and v["sharpness_ratio"] == 1.0 for v in same.values())


def test_cli_writes_json_and_exits_nonzero_on_findings(tmp_path):
    good, bad = tmp_path / "good.png", tmp_path / "bad.png"
    Image.fromarray((_savanna() * 255).astype(np.uint8)).save(good)
    b = _savanna()
    b[:30] = 1.0
    Image.fromarray((b * 255).astype(np.uint8)).save(bad)
    out = tmp_path / "s.json"
    ok = subprocess.run([sys.executable, str(HERE / "mara_look_stats.py"), str(good), "--ref", str(good),
                         "--json", str(out)], capture_output=True, text=True)
    assert ok.returncode == 0, ok.stdout + ok.stderr
    assert "vs_ref" in json.loads(out.read_text())
    fail = subprocess.run([sys.executable, str(HERE / "mara_look_stats.py"), str(bad)], capture_output=True)
    assert fail.returncode == 1
