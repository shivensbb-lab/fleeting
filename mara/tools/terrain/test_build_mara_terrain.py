"""Fast tests for the pure helpers (no downloads). Run: python -m pytest mara/tools/terrain"""
import math
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(__file__))
import build_mara_terrain as b  # noqa: E402


def test_tile_names_use_south_west_corner():
    assert b.tile_names(34.8, -1.8, 35.45, -1.15) == ["S02_00_E034_00", "S02_00_E035_00"]
    assert b.tile_names(34.4, -1.99, 35.99, -0.40) == [
        "S02_00_E034_00", "S02_00_E035_00", "S01_00_E034_00", "S01_00_E035_00"]


def test_grade_rivers_is_monotonic_and_bounded():
    a = np.array([0.0, 0.29, 0.3, 50, 3000, 10000, 50000], dtype=np.float32)
    g = b.grade_rivers(a, 0.3)
    assert g[0] == 0 and g[1] == 0
    assert math.isclose(g[2], 0.25, abs_tol=1e-6)
    assert np.all(np.diff(g[2:]) >= 0)
    assert math.isclose(g[5], 1.0, abs_tol=1e-6) and g[6] == 1.0


def test_chaikin_keeps_end_points():
    pts = np.array([[0, 0], [10, 0], [10, 10]], dtype=float)
    sm = b.chaikin(pts, 2)
    assert np.allclose(sm[0], pts[0]) and np.allclose(sm[-1], pts[-1])
    assert len(sm) > len(pts)


def test_channel_width_range():
    assert b.channel_width_m(10) == 8.0
    assert 30 < b.channel_width_m(6000) < 40
    assert b.channel_width_m(1e9) == 60.0


def test_trace_river_lines_follows_d8_and_stops_at_junction():
    from rasterio.transform import from_origin
    # 5x5 grid, 100 m cells. Main river runs down column 2 (south = code 4); a tributary along row 2 flows east (1)
    fdir = np.full((5, 5), 4, dtype=np.int32)
    area = np.zeros((5, 5), dtype=np.float32)
    area[:, 2] = [200, 210, 400, 410, 420]
    fdir[2, 0:2] = 1
    area[2, 0:2] = [150, 160]
    tf = from_origin(0, 500, 100, 100)
    rivers = b.trace_river_lines((area, tf, fdir), 0, 500, 500, 100)
    assert len(rivers) == 2
    main = max(rivers, key=lambda r: r["catchment_km2"])
    trib = min(rivers, key=lambda r: r["catchment_km2"])
    assert main["catchment_km2"] == 420 and not main["joins_larger_river"]
    assert [round(p[1]) for p in main["utm"]] == [450, 350, 250, 150, 50]
    assert trib["joins_larger_river"] and trib["catchment_km2"] == 160
    assert len(trib["utm"]) == 3  # two own cells + the junction
