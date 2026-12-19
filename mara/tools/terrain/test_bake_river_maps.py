"""Tests for bake_river_maps.py on small synthetic rivers (plain numpy, no downloads)."""
import json
import os

import numpy as np
import pytest

import bake_river_maps as b

HERE = os.path.dirname(os.path.abspath(__file__))
MPP = 2.0


def straight(slope=0.002, width=20.0, n=60, x=40.0):
    """A river running south (+Y) down the middle of a 200 x 200 px map (400 m), dropping `slope`."""
    ys = np.linspace(0, 399, n)
    return {"points_m": [[x * MPP / 2 + 60.0, y, -slope * y] for y in ys], "width_m": width, "catchment_km2": 100.0}


def test_flow_follows_the_river_and_is_fastest_mid_channel():
    flow, depth, foam, info = b.bake([straight()], 200, MPP)
    row = flow[100]                     # a cross-section at y = 200 m
    sp = np.linalg.norm(row, axis=-1)
    wet = depth[100] > 0
    assert wet.sum() >= 8               # 20 m wide at 2 m/px
    assert np.all(row[wet, 1] > 0)      # flows south
    assert np.all(np.abs(row[wet, 0]) < 1e-9)
    c = int(round(100.0 / MPP))         # centre column (x = 100 m)
    assert sp[c] == pytest.approx(sp[wet].max())
    edge = np.where(wet)[0][[0, -1]]
    # slower at the banks; the profile is blunt (1 - u^4) like turbulent river flow, so the last wet pixel
    # (u = 0.9 here) still runs at ~60% of mid-channel
    assert sp[edge].max() < 0.7 * sp[c]
    assert depth[100, c] == pytest.approx(b.depth_from_width(20.0), rel=0.02)
    assert depth[100, edge].max() < 0.5 * depth[100, c]


def test_dry_outside_and_symmetric():
    flow, depth, foam, _ = b.bake([straight()], 200, MPP)
    c = int(round(100.0 / MPP))
    assert depth[100, c + 8:].max() == 0 and depth[100, :c - 8].max() == 0
    assert np.allclose(depth[100, c - 4:c], depth[100, c + 4:c:-1])
    assert foam[depth == 0].max() == 0


def test_steeper_is_faster_and_foams():
    calm = b.bake([straight(slope=0.001)], 200, MPP)
    steep = b.bake([straight(slope=0.01)], 200, MPP)
    c = int(round(100.0 / MPP))
    assert np.linalg.norm(steep[0][100, c]) > np.linalg.norm(calm[0][100, c]) * 1.5
    assert steep[2][100, c] > 0.5 and calm[2][100, c] < 0.05   # riffle foam mid-channel on the steep one only


def test_speed_is_capped_and_realistic_for_the_mara():
    assert b.manning_speed(b.depth_from_width(33.0), 0.0015) == pytest.approx(1.4, abs=0.3)  # mean, m/s
    assert b.manning_speed(5.0, 0.5) == b.MAX_MEAN_SPEED


def test_confluence_foams():
    main = straight(width=24.0)
    side = {"points_m": [[20.0, 200.0, -0.4], [100.0, 200.0, -0.4]], "width_m": 12.0, "catchment_km2": 10.0}
    _, depth, foam, _ = b.bake([main, side], 200, MPP)
    assert foam[100, 50] > 0.5          # where the side stream meets the main river
    assert foam[20, 50] < 0.2           # main river upstream, calm


def test_encode_round_trip():
    flow, depth, foam, _ = b.bake([straight()], 200, MPP)
    f2, d2, fo2 = b.decode(b.encode(flow, depth, foam))
    assert np.abs(f2 - flow).max() <= b.MAX_SPEED / 127 + 1e-9
    assert np.abs(d2 - depth).max() <= b.DEPTH_SCALE_M / 255 + 1e-9
    assert np.abs(fo2 - foam).max() <= 1 / 255 + 1e-9


def test_real_hero_slice_bakes(tmp_path):
    prefix = os.path.join(HERE, "..", "..", "terrain", "mara_home_slice")
    if not os.path.exists(prefix + "_river_splines.json"):
        pytest.skip("terrain outputs not present")
    assert b.main([prefix, "--out", str(tmp_path)]) == 0
    r = json.load(open(tmp_path / "mara_home_slice_river_maps.json"))
    mara = max(r["rivers"], key=lambda x: x["catchment_km2"])
    assert 1.5 < mara["max_depth_m"] < 3.0
    assert 0.8 < mara["mean_speed_m_s"][1] < 2.0          # median mean speed
    assert len(mara["point_velocity_cm_s"]) > 100
    assert 0.002 < r["wet_fraction"] < 0.05
