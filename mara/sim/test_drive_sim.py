"""Run: python -m pytest mara/sim"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import drive_sim as d  # noqa: E402

DATA = d.load_data()


def test_data_tables_are_consistent():
    tiers = set(d.BEHAVIOUR_WEIGHTS)
    for name, row in DATA["fauna"].items():
        assert row["Tier"] in tiers, name
        assert row["Activity"] in d.OFF_PEAK, name
        assert int(row["GroupSizeMin"]) <= int(row["GroupSizeMax"]), name
        assert 0 <= float(row["StressSensitivity"]) <= 1 and 0 <= float(row["DefaultHabituation"]) <= 1, name
        assert d.peak_hours(row["PeakHours"]), name
        if row["Seasonal"]:
            assert row["Seasonal"] in DATA["season"], name
    for tier_weights in d.BEHAVIOUR_WEIGHTS.values():
        assert set(tier_weights) <= set(DATA["behaviour"])
    for g in DATA["guests"].values():
        assert set(g["WishlistTags"].split("|")) <= set(DATA["fauna"])


def test_peak_hours_and_activity():
    lion = DATA["fauna"]["Lion"]
    assert d.peak_hours("5-9|16-20") == [(5, 9), (16, 20)]
    assert d.activity_factor(lion, 6) == 1.0
    assert d.activity_factor(lion, 13) == d.OFF_PEAK["Nocturnal"]


def test_migration_is_seasonal():
    wb = DATA["fauna"]["Wildebeest"]
    assert d.seasonal_factor(DATA, wb, 8) == 1.0
    assert d.seasonal_factor(DATA, wb, 4) < 0.1
    assert d.seasonal_factor(DATA, DATA["fauna"]["Lion"], 4) == 1.0


def _wildebeest_sightings(month, n=200):
    rng = random.Random(3)
    return sum(sum(s.species == "Wildebeest" for s in d.simulate_drive(DATA, [], d.RESPECTFUL, month, rng=rng).sightings)
               for _ in range(n))


def test_more_wildebeest_in_august_than_april():
    assert _wildebeest_sightings(8) > 5 * max(1, _wildebeest_sightings(4))


def test_stars_bounded_and_deterministic():
    r1 = d.simulate_drive(DATA, list(DATA["guests"]), d.RESPECTFUL, 8, rng=random.Random(7))
    r2 = d.simulate_drive(DATA, list(DATA["guests"]), d.RESPECTFUL, 8, rng=random.Random(7))
    assert r1.guest_scores == r2.guest_scores
    for stars, tip in r1.guest_scores.values():
        assert 1.0 <= stars <= 5.0 and tip >= 0


def test_respectful_guide_never_breaches_distance_rules():
    rng = random.Random(11)
    for _ in range(100):
        r = d.simulate_drive(DATA, [], d.RESPECTFUL, 8, rng=rng)
        assert all(s.distance_m >= float(DATA["fauna"][s.species]["MinApproachVehicle_m"]) - 1e-6
                   for s in r.sightings if s.outcome != "skipped_crowded")
        assert all(s.vehicles <= d.RESPECTFUL.max_vehicles_joined for s in r.sightings
                   if s.outcome != "skipped_crowded")


def test_pushy_guide_erodes_habituation_and_scores_worse_over_a_season():
    guests = list(DATA["guests"])
    log_r, hab_r = d.season(DATA, guests, d.RESPECTFUL, days=20, seed=5)
    log_p, hab_p = d.season(DATA, guests, d.PUSHY, days=20, seed=5)
    assert hab_p.get("Cheetah", 1) < hab_r.get("Cheetah", 1)
    assert d._mean(r[2] for r in log_p) < d._mean(r[2] for r in log_r)
    assert sum(r[4] for r in log_p) > 0 and sum(r[4] for r in log_r) == 0


def test_rain_lowers_satisfaction():
    g = "FirstTimer"
    def mean_stars(month):
        rng = random.Random(9)
        return d._mean(d.simulate_drive(DATA, [g], d.RESPECTFUL, month, rng=rng).guest_scores[g][0] for _ in range(200))
    assert mean_stars(4) < mean_stars(8)


def test_vehicle_tables_are_consistent():
    vehicles = d._read("DT_Vehicles.csv")
    faults = d._read("DT_VehicleFaults.csv")
    assert "KifaruLX" in vehicles
    for name, v in vehicles.items():
        assert 0 <= float(v["Comfort"]) <= 1 and 0 < float(v["BaseReliability"]) <= 1, name
        assert float(v["FuelTankL"]) > 0 and int(v["GuestSeats"]) >= 0, name
    for name, f in faults.items():
        assert f["PlayerMustGetOut"] in ("0", "1") and f["DrivableAfter"] in ("0", "1"), name
        if float(f["FieldFixMinutes"]) == 0:
            assert f["PlayerMustGetOut"] == "0", name
    # A dry-season drive (~60 km) should usually be fault-free (about a puncture a week),
    # while a long-rains drive through mud should go wrong far more often
    dry = sum(float(f["BasePer100km"]) * 0.6 for f in faults.values())
    wet = sum(float(f["BasePer100km"]) * float(f["MudMult"]) * 0.6 for f in faults.values())
    assert 0.05 < dry < 0.3
    assert wet > 2 * dry
