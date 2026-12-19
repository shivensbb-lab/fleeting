"""Behaviour checks for event effects (effects_sim.py)."""
import territory_sim as t
import effects_sim as fx

E = t.load_events()
S = t.load_season_rows()
A = t.load_area_cells()
FX = fx.load_effects()
ALL = set(A)
FAUNA = {r["Name"] for r in t._read("DT_Fauna.csv")}


def test_every_event_has_an_effect_row_and_species_exist():
    assert set(FX) == {e["name"] for e in E}
    for name, e in FX.items():
        assert all(sp in FAUNA for sp in e["attract"]), name
        assert e["radius"] >= 0 and e["linger"] >= 0
        assert 0 < e["spot"] <= 1 and 0 < e["speed"] <= 1 and e["fault"] >= 1


def test_strength_falls_off_at_the_edge():
    assert fx.zone_strength(10, 0, 0) == 1.0
    assert fx.zone_strength(10, 8, 0) == 1.0
    assert abs(fx.zone_strength(10, 9, 0) - 0.5) < 1e-12
    assert fx.zone_strength(10, 10, 0) == 0.0
    assert fx.zone_strength(0, 500, 500) == 1.0       # radius 0 covers the map


def _find(name, min_day=2, seed=7):
    for d in range(min_day, 4000):
        for ev in t.events_for_day(seed, E, d, 4, ALL, A, S):
            if ev[0] == name:
                return seed, d, ev
    raise AssertionError(name)


def test_rain_closes_black_cotton_until_the_next_morning():
    seed, d, (name, start, dur, col, row, x, y) = _find("AfternoonDownpour")
    during = fx.effects_at(fx.active_zones(seed, E, FX, d, start + 10, 4, ALL, A, S), x, y)
    assert during["closed"] & fx.SURFACES["BlackCotton"] and during["spot"] < 1 and during["speed"] < 1
    after = fx.effects_at(fx.active_zones(seed, E, FX, d, start + dur + 60, 4, ALL, A, S), x, y)
    assert after["closed"] & fx.SURFACES["BlackCotton"] and after["spot"] == 1.0 and after["fault"] > 1
    end_of_linger = start + dur + FX[name]["linger"]           # in day d's minutes
    if end_of_linger - 1 - 1440 >= 0:                          # still closed early the next morning
        z = fx.active_zones(seed, E, FX, d + 1, end_of_linger - 1 - 1440, 4, ALL, A, S)
        assert [zz for zz in z if zz[0] == name and zz[1] == "lingering" and (zz[2], zz[3]) == (x, y)]
    z = fx.active_zones(seed, E, FX, d + 1, end_of_linger + 1 - 1440, 4, ALL, A, S)
    assert not [zz for zz in z if zz[0] == name and (zz[2], zz[3]) == (x, y)]

def test_flood_closes_drifts_everywhere_that_day():
    seed, d, (name, start, dur, *_) = _find("RiverInFlood")
    z = fx.active_zones(seed, E, FX, d, 600, 4, ALL, A, S)
    for p in ((1, 1), (35, 35), (69, 69)):
        assert fx.effects_at(z, *p)["closed"] & fx.SURFACES["Drift"]


def test_crossing_attracts_herds_and_predators_near_the_spot_only():
    seed, d, (name, start, dur, col, row, x, y) = _find("RiverCrossingGathering")
    z = fx.active_zones(seed, E, FX, d, start + 30, 4, ALL, A, S)
    here = fx.effects_at(z, x, y)["attract"]
    assert here["Wildebeest"] == 3.0 and here["NileCrocodile"] == 3.0
    assert "Wildebeest" not in fx.effects_at(z, x + 5, y)["attract"]


def test_nothing_happens_before_an_event_starts():
    seed, d, (name, start, dur, col, row, x, y) = _find("GrassFire")
    z = fx.active_zones(seed, E, FX, d, start - 1, 4, ALL, A, S)
    assert not [zz for zz in z if zz[0] == name and (zz[2], zz[3]) == (x, y)]
    z = fx.active_zones(seed, E, FX, d, start, 4, ALL, A, S)
    assert [zz for zz in z if zz[0] == name and zz[1] == "running" and (zz[2], zz[3]) == (x, y)]

def test_neutral_world_has_no_effects():
    e = fx.effects_at([], 30, 30)
    assert e == {"closed": 0, "spot": 1.0, "speed": 1.0, "fault": 1.0, "attract": {}}
