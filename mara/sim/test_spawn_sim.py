"""Behaviour checks for the spawner logic (spawn_sim.py)."""
import csv
import math
import os

import spawn_sim as sp
import territory_sim as t

DATA = os.path.join(os.path.dirname(__file__), "..", "data")


def test_every_species_has_visuals():
    with open(os.path.join(DATA, "DT_SpeciesVisuals.csv"), newline="") as f:
        vis = {r["Name"]: r for r in csv.DictReader(f)}
    fauna = {r["Name"] for r in t._read("DT_Fauna.csv")}
    assert set(vis) == fauna
    for name, r in vis.items():
        assert float(r["SpacingM"]) > 0 and float(r["WalkSpeedMps"]) >= 0, name


def test_every_species_has_its_own_model():
    """Shiv's rule: every species gets its own model, from an ant to a lion. No two rows may point at the same Full
    actor class or Mid mesh (empty = not made yet, which is allowed until the model exists)."""
    with open(os.path.join(DATA, "DT_SpeciesVisuals.csv"), newline="") as f:
        rows = list(csv.DictReader(f))
    for col in ("FullActorClass", "MidMesh"):
        used = {}
        for r in rows:
            path = r[col].strip()
            if path:
                assert path not in used, f"{r['Name']} and {used[path]} share {col} {path}"
                used[path] = r["Name"]


def test_members_are_stable_and_inside_the_spread():
    a = sp.member_offsets(1, 2, 3, 12, 6.0, "active")
    assert a == sp.member_offsets(1, 2, 3, 12, 6.0, "active")
    spread = sp.group_spread_m(6.0, 12, "active")
    assert all(math.hypot(dx, dy) <= spread + 1e-9 and 0 <= h < 360 for dx, dy, h in a)
    assert len({(round(dx, 6), round(dy, 6)) for dx, dy, _ in a}) == 12


def test_resting_and_feeding_groups_bunch_up():
    assert sp.group_spread_m(6, 10, "on_kill") < sp.group_spread_m(6, 10, "resting") < sp.group_spread_m(6, 10, "active")


def test_lod_bands_and_hysteresis():
    assert sp.lod_for(100, sp.LOD_NONE) == sp.LOD_FULL
    assert sp.lod_for(310, sp.LOD_NONE) == sp.LOD_MID
    assert sp.lod_for(310, sp.LOD_FULL) == sp.LOD_FULL          # stays full until 330 m
    assert sp.lod_for(331, sp.LOD_FULL) == sp.LOD_MID
    assert sp.lod_for(2100, sp.LOD_MID) == sp.LOD_MID           # stays mid until 2200 m
    assert sp.lod_for(2100, sp.LOD_NONE) == sp.LOD_NONE
    assert sp.lod_for(5000, sp.LOD_FULL) == sp.LOD_NONE


def test_full_budget_goes_to_the_nearest():
    members = [(f"m{i}", float(i), sp.LOD_NONE) for i in range(100)]
    lods = sp.assign_lods(members, budget=10)
    assert [k for k, v in lods.items() if v == sp.LOD_FULL] == [f"m{i}" for i in range(10)]
    assert all(lods[f"m{i}"] == sp.LOD_MID for i in range(10, 100))
