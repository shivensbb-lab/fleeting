"""Behaviour checks for resident territories and random world events (territory_sim.py)."""
import math
from collections import Counter

import territory_sim as t
import world_sim as w

T = t.load_territories()
E = t.load_events()
S = t.load_season_rows()
A = t.load_area_cells()
ALL_AREAS = set(A)
SEED = 12345


def by_name(name):
    return next(x for x in T if x["name"] == name)


def test_hash_matches_known_values():
    # Pinned so the C++ port can't drift silently.
    assert t.mix32(0) == 0
    assert t.mix32(1) == 0x688990C0
    assert t.name_id("") == 0x811C9DC5
    assert t.name_id("a") == 0xE40C292C          # FNV-1a reference value
    assert 0.0 <= t.hash01(1, 2, 3) < 1.0


def test_territory_rows_are_valid():
    names = [x["name"] for x in T]
    assert len(names) == len(set(names))
    ids = [x["id"] for x in T]
    assert len(ids) == len(set(ids))
    for x in T:
        assert 0 <= x["cx"] <= t.MAP_SIDE_KM and 0 <= x["cy"] <= t.MAP_SIDE_KM, x["name"]
        assert x["radius"] > 0 and 0 < x["roam"] <= 1 and 0 < x["presence"] <= 1
        assert 1 <= x["group_min"] <= x["group_max"]
        assert x["peaks"], x["name"]
        assert (x["kill_chance"] > 0) == (x["kill_stay"] > 0), x["name"]


def test_water_animals_live_on_rivers_and_leopards_near_them():
    rivers = t.load_rivers(150.0)
    for x in T:
        d = t.distance_to_river_km(x["cx"], x["cy"], rivers)
        if x["species"] in ("Hippo", "NileCrocodile"):
            assert d < 0.3, (x["name"], d)
        if x["species"] == "Leopard" and x["name"] != "KopjeLeopard":
            assert d < 2.0, (x["name"], d)


def test_camp_has_a_pride_and_a_hippo_pod_nearby():
    cx, cy = (v / 1e5 for v in w.CAMP_LOCAL_CM)
    assert math.hypot(by_name("RidgePride")["cx"] - cx, by_name("RidgePride")["cy"] - cy) < 6
    assert math.hypot(by_name("TalekHippos")["cx"] - cx, by_name("TalekHippos")["cy"] - cy) < 2


def test_every_area_has_lions():
    lion_cells = {w.cell_from_local_cm(x["cx"] * 1e5, x["cy"] * 1e5) for x in T if x["kind"] == "Pride"}
    for name, cells in A.items():
        assert cells & lion_cells, name


def test_positions_are_deterministic_and_stay_in_range():
    for x in T:
        for day in (1, 2, 37, 200):
            for minute in (330, 480, 720, 1020, 1300, 1500):
                st, px, py = t.territory_state(SEED, x, day, minute)
                assert (st, px, py) == t.territory_state(SEED, x, day, minute)
                if st == "absent":
                    continue
                assert math.hypot(px - x["cx"], py - x["cy"]) <= x["radius"] + 1e-9 or px in (0, t.MAP_SIDE_KM) \
                    or py in (0, t.MAP_SIDE_KM)


def test_a_different_career_seed_moves_the_animals():
    x = by_name("ConfluencePride")
    assert t.territory_state(1, x, 5, 720) != t.territory_state(2, x, 5, 720)


def test_lions_rest_at_midday_and_move_at_dawn():
    x = by_name("RidgePride")
    days = [d for d in range(2, 200) if t.territory_state(SEED, x, d, 720)[0] == "resting"]
    assert len(days) > 100
    for d in days[:20]:
        noon = t.territory_state(SEED, x, d, 720)
        dawn = t.territory_state(SEED, x, d, 7 * 60)
        assert dawn[0] == "active"
        assert noon[1:] == t.rest_site(SEED, x, d)


def test_a_kill_holds_the_pride_for_its_stay():
    x = by_name("RidgePride")
    d = next(d for d in range(2, 400) if t.killed_on(SEED, x, d) and not t.killed_on(SEED, x, d + 1))
    site = t.kill_site(SEED, x, d)
    for day in (d, d + 1):                       # KillStayDays = 2
        for minute in (360, 720, 1100):
            st, px, py = t.territory_state(SEED, x, day, minute)
            assert st == "on_kill" and (px, py) == site


def test_kill_rate_matches_the_table():
    x = by_name("TalekClan")
    n = sum(t.killed_on(SEED, x, d) for d in range(1, 3001))
    assert abs(n / 3000 - x["kill_chance"]) < 0.03


def test_wild_dogs_are_rarely_around():
    x = by_name("WildDogPack")
    n = sum(t.is_present(SEED, x, d) for d in range(1, 3001))
    assert 0.05 < n / 3000 < 0.11


def test_hippos_stay_by_the_water():
    x = by_name("CrossingHippos")
    rivers = t.load_rivers(150.0)
    for d in range(2, 30):
        for minute in range(300, 1300, 60):
            st, px, py = t.territory_state(SEED, x, d, minute)
            assert t.distance_to_river_km(px, py, rivers) < 1.0


def test_residents_near_sorts_by_distance():
    cx, cy = (v / 1e5 for v in w.CAMP_LOCAL_CM)
    near = t.residents_near(SEED, T, 3, 7 * 60, cx, cy, 8.0)
    assert near and all(a[1] <= b[1] for a, b in zip(near, near[1:]))
    assert "TalekHippos" in [n[0] for n in near]


def test_event_rows_are_valid():
    seasons = set(S)
    for e in E:
        assert e["season"] is None or e["season"] in seasons, e["name"]
        assert e["areas"] is None or all(a in ALL_AREAS for a in e["areas"]), e["name"]
        assert 0 <= e["h0"] <= e["h1"] <= 23
        assert e["min_day"] >= t.FIRST_EVENT_DAY


def test_crossings_only_on_the_mara_river():
    rivers = t.load_rivers(9000.0)        # the Mara River itself
    ev = next(e for e in E if e["name"] == "RiverCrossingGathering")
    cells = t.event_cells(ev, ALL_AREAS, A)
    assert cells
    for c, r in cells:
        x0, y0 = c * t.TILE_SIDE_KM, r * t.TILE_SIDE_KM
        cx, cy = x0 + t.TILE_SIDE_KM / 2, y0 + t.TILE_SIDE_KM / 2
        assert t.distance_to_river_km(cx, cy, rivers) < t.TILE_SIDE_KM * 0.71, (c, r)


def test_no_events_on_crossing_day_and_at_most_two_a_day():
    assert t.events_for_day(SEED, E, 1, 4, ALL_AREAS, A, S) == []
    for d in range(2, 400):
        assert len(t.events_for_day(SEED, E, d, 4, ALL_AREAS, A, S)) <= t.MAX_EVENTS_PER_DAY


def test_events_follow_the_seasons():
    counts = Counter()
    for seed in range(20):
        for d in range(2, 367):
            month = w.date_from_day(d)[1]
            for ev in t.events_for_day(seed, E, d, 4, ALL_AREAS, A, S):
                counts[(ev[0], month)] += 1
    assert counts[("RiverCrossingGathering", 8)] > 10 * max(1, counts[("RiverCrossingGathering", 2)])
    assert counts[("AfternoonDownpour", 4)] > 5 * max(1, counts[("AfternoonDownpour", 8)])
    assert counts[("GrassFire", 9)] > counts[("GrassFire", 5)]


def test_events_respect_cooldown_rank_and_open_areas():
    home_only = {"HomeConservancy"}
    for d in range(2, 400):
        evs = t.events_for_day(SEED, E, d, 0, home_only, A, S)
        for name, start, dur, col, row, x, y in evs:
            assert (col, row) in A["HomeConservancy"]
            assert name not in ("InjuredAnimal", "VipBooking", "RiverCrossingGathering")
            assert int(x // t.TILE_SIDE_KM) == col and int(y // t.TILE_SIDE_KM) == row
    days = {}
    for d in range(2, 2000):
        for ev in t.events_for_day(SEED, E, d, 4, ALL_AREAS, A, S):
            days.setdefault(ev[0], []).append(d)
    cd = {e["name"]: e["cooldown"] for e in E}
    for name, ds in days.items():
        assert all(b - a > cd[name] for a, b in zip(ds, ds[1:])), name


def test_event_start_times_are_in_their_window():
    hours = {e["name"]: (e["h0"], e["h1"]) for e in E}
    for d in range(2, 400):
        for name, start, *_ in t.events_for_day(SEED, E, d, 4, ALL_AREAS, A, S):
            h0, h1 = hours[name]
            assert h0 * 60 <= start <= max(h0 * 60, h1 * 60 - 1)
