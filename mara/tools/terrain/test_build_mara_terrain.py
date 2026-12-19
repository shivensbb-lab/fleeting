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


def test_world_grid_puts_hero_tile_in_its_cell_and_neighbours_share_edges():
    import json
    hero = json.load(open(os.path.join(os.path.dirname(__file__), "../../terrain/mara_home_slice_unreal_import.json")))
    assert math.isclose(b.WORLD_TILE_SIDE_M, (hero["size_px"] - 1) * hero["metres_per_px"], rel_tol=1e-3)
    x0, y1 = b.world_tile_origin(*b.WORLD_HERO_CELL)
    assert (round(x0, 2), round(y1, 2)) == tuple(hero["utm_origin_top_left_m"])
    xa, ya = b.world_tile_origin(4, 4)
    xb, yb = b.world_tile_origin(4, 5)
    assert math.isclose(xa - x0, b.WORLD_TILE_SIDE_M) and ya == y1
    assert math.isclose(ya - yb, b.WORLD_TILE_SIDE_M)


def test_world_grid_z_range_covers_the_full_map():
    import json
    full = json.load(open(os.path.join(os.path.dirname(__file__), "../../terrain/mara_full_unreal_import.json")))
    lo, hi = b.WORLD_Z_RANGE
    assert lo < full["elevation_min_m"] and hi > full["elevation_max_m"]
    assert (hi - lo) / 65535 < 0.02  # under 2 cm per height step


def test_snap_bounds_lands_on_source_pixels():
    from rasterio.transform import from_origin
    tf = from_origin(34.0, -1.0, 1 / 3600, 1 / 3600)
    l, bt, r, t = b.snap_bounds((34.50001, -1.70002, 34.60003, -1.40004), tf)
    for v, o in ((l, 34.0), (r, 34.0), (bt, -1.0), (t, -1.0)):
        assert math.isclose(round((v - o) * 3600), (v - o) * 3600, abs_tol=1e-6)
    assert l <= 34.50001 and r >= 34.60003 and bt <= -1.70002 and t >= -1.40004
