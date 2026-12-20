"""Checks for vehicle_sim.py, against DT_Vehicles and the surface enum."""
import csv
import os
import re

import vehicle_sim as v

ROOT = os.path.join(os.path.dirname(__file__), "..", "..")


def test_surfaces_match_unreal_enum():
    h = open(os.path.join(ROOT, "unreal", "Source", "MaraCore", "Public", "MaraVehicleStateComponent.h")).read()
    body = re.search(r"enum class EMaraSurface : uint8\s*\{(.*?)\}", h, re.S).group(1)
    names = [re.match(r"\s*(\w+)", ln).group(1) for ln in body.split("\n") if re.match(r"\s*\w+", ln)]
    assert names == [s[0] for s in v.SURFACES]


def test_wet_black_cotton_is_the_worst_road():
    wet = v.SURFACES.index(next(s for s in v.SURFACES if s[0] == "BlackCottonWet"))
    murram = 0
    assert v.grip(wet, v.TWO_HIGH, False) < v.grip(wet, v.FOUR_LOW, True) < v.grip(murram, v.TWO_HIGH, False)


def test_modes_only_matter_off_hard_ground():
    for i, s in enumerate(v.SURFACES):
        if s[0] not in v.LOOSE:
            assert v.grip(i, v.TWO_HIGH, False) == v.grip(i, v.FOUR_LOW, True)
            assert v.stuck_mult(i, v.TWO_HIGH, False, 0) == 1.0
        else:
            assert v.stuck_mult(i, v.FOUR_LOW, True, 15) < v.stuck_mult(i, v.FOUR_HIGH, False, 15) \
                < v.stuck_mult(i, v.TWO_HIGH, False, 15)
            assert v.grip(i, v.FOUR_HIGH, True) <= 1.0


def test_diff_lock_needs_four_wheel_drive():
    wet = 2
    assert v.grip(wet, v.TWO_HIGH, True) == v.grip(wet, v.TWO_HIGH, False)


def test_momentum_matters():
    sand = 3
    assert v.stuck_mult(sand, v.FOUR_HIGH, False, 2) > v.stuck_mult(sand, v.FOUR_HIGH, False, 15) \
        < v.stuck_mult(sand, v.FOUR_HIGH, False, 45)


def test_top_speed_and_low_range():
    vehicles = {r["Name"]: r for r in csv.DictReader(open(os.path.join(ROOT, "mara", "data", "DT_Vehicles.csv")))}
    top = float(vehicles["KifaruLX"]["TopSpeedKmh"])
    assert v.top_speed_kmh(0, v.TWO_HIGH, top) == 60.0
    assert v.top_speed_kmh(0, v.FOUR_LOW, top) == 30.0
    assert v.top_speed_kmh(5, v.FOUR_HIGH, top) == v.FORD_MAX_KMH


def test_ford():
    wading = float(next(csv.DictReader(open(os.path.join(ROOT, "mara", "data", "DT_Vehicles.csv"))))["WadingDepthMm"])
    assert v.ford_check(500, wading, 5) == v.FORD_OK
    assert v.ford_check(800, wading, 5) == v.FORD_TOO_DEEP
    assert v.ford_check(500, wading, 12) == v.FORD_TOO_FAST


def test_speeding_needs_ten_seconds_and_fires_once():
    t, breaches = 0.0, 0
    for _ in range(40):  # 20 s at 60 on a 50 road
        t, b = v.speeding_step(t, 60.0, 50.0, 0.5)
        breaches += b
    assert breaches == 1
    t, b = v.speeding_step(t, 54.0, 50.0, 0.5)  # inside the tolerance: reset
    assert t == 0 and not b
    t = 0.0
    for _ in range(19):  # 9.5 s: no breach
        t, b = v.speeding_step(t, 70.0, 50.0, 0.5)
        assert not b


def test_mode_and_ford_enums_match_unreal():
    h = open(os.path.join(ROOT, "unreal", "Source", "MaraCore", "Public", "MaraVehicleStateComponent.h")).read()

    def enum(name):
        body = re.search(r"enum class " + name + r" : uint8\s*\{(.*?)\}", h, re.S).group(1)
        return [re.match(r"\s*(\w+)", ln).group(1) for ln in body.split("\n") if re.match(r"\s*\w+", ln)]
    assert enum("EMaraDriveMode") == ["TwoHigh", "FourHigh", "FourLow"]
    assert (v.TWO_HIGH, v.FOUR_HIGH, v.FOUR_LOW) == (0, 1, 2)
    assert enum("EMaraFordResult") == ["Ok", "TooDeep", "TooFast"]
    assert (v.FORD_OK, v.FORD_TOO_DEEP, v.FORD_TOO_FAST) == (0, 1, 2)
