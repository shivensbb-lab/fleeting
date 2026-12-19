#!/usr/bin/env python3
"""
MARA game-drive prototype: a fast, engine-free model of the safari-guide loop, driven by the same CSV
DataTables Unreal imports (mara/data/*.csv). Use it to tune numbers before they are built in Unreal.

One drive:  sightings appear (species x season x time of day), the guide chooses how close to go and
whether to join crowded sightings, animals get stressed (or not), guests score what they saw, and the
guide earns stars, tips and reputation.

A season:   30 days x 2 drives. Animal habituation carries over between drives, so a pushy guide who
crowds animals gets them skittish and loses sightings later. That trade-off is the core design pillar.

    python drive_sim.py                 # compare guide styles, Aug vs Apr
    python drive_sim.py --season        # 30-day season, habituation carry-over
"""
import argparse
import csv
import math
import os
import random
from dataclasses import dataclass, field

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")
MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun", "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
OFF_PEAK = {"Diurnal": 0.6, "Nocturnal": 0.25, "Crepuscular": 0.35, "Cathemeral": 0.6}
CONSERVANCY_VEHICLE_CAP = 5
DANGEROUS = {"Aggressive", "Ambush"}

# Behaviour weights per tier (row names of DT_SightingBehaviour). Tuning, not data.
BEHAVIOUR_WEIGHTS = {
    "Apex": {"Resting": 0.50, "Walking": 0.14, "Feeding": 0.05, "Hunting": 0.09, "Kill": 0.08,
             "Mating": 0.04, "YoungPresent": 0.06, "Interaction": 0.04},
    "Megafauna": {"Resting": 0.15, "Walking": 0.30, "Feeding": 0.40, "Mating": 0.02, "YoungPresent": 0.10,
                  "Interaction": 0.03},
    "Plains": {"Resting": 0.20, "Walking": 0.30, "Feeding": 0.40, "YoungPresent": 0.06, "Interaction": 0.04},
    "Small": {"Resting": 0.30, "Walking": 0.30, "Feeding": 0.30, "YoungPresent": 0.07, "Interaction": 0.03},
    "Bird": {"Resting": 0.40, "Walking": 0.20, "Feeding": 0.35, "Interaction": 0.05},
    "Rare": {"Resting": 0.35, "Walking": 0.35, "Feeding": 0.15, "YoungPresent": 0.10, "Interaction": 0.05},
}


def _read(name):
    with open(os.path.join(DATA_DIR, name), newline="") as f:
        return {r["Name"]: r for r in csv.DictReader(f)}


def _f(row, key):
    return float(row[key])


def load_data():
    return {
        "fauna": _read("DT_Fauna.csv"),
        "season": _read("DT_Seasonality.csv"),
        "behaviour": _read("DT_SightingBehaviour.csv"),
        "guests": _read("DT_GuestArchetypes.csv"),
    }


def peak_hours(spec):
    out = []
    for part in filter(None, spec.split("|")):
        a, b = part.split("-")
        out.append((int(a), int(b)))
    return out


def activity_factor(fauna_row, hour):
    for a, b in peak_hours(fauna_row["PeakHours"]):
        if a <= hour < b:
            return 1.0
    return OFF_PEAK[fauna_row["Activity"]]


def seasonal_factor(data, fauna_row, month):
    key = fauna_row.get("Seasonal") or ""
    return _f(data["season"][key], MONTHS[month - 1]) if key else 1.0


def poisson(rng, lam):
    # Knuth; lam is small here
    if lam <= 0:
        return 0
    l, k, p = math.exp(-lam), 0, 1.0
    while True:
        p *= rng.random()
        if p <= l:
            return k
        k += 1


@dataclass
class GuidePolicy:
    name: str
    approach_factor: float = 1.0      # 1.0 = stop at MinApproach; <1 pushes closer (breach)
    max_vehicles_joined: int = 5      # won't join a sighting with more vehicles than this
    interpretation_skill: float = 0.6  # 0..1: how well the guide explains what guests see
    noise: float = 0.1                # 0..1: engine revving, chatter, fast approach


RESPECTFUL = GuidePolicy("respectful", approach_factor=1.0, max_vehicles_joined=4, interpretation_skill=0.7, noise=0.1)
PUSHY = GuidePolicy("pushy", approach_factor=0.55, max_vehicles_joined=99, interpretation_skill=0.4, noise=0.5)


@dataclass
class Sighting:
    species: str
    behaviour: str
    minute: float
    vehicles: int
    distance_m: float
    stress: float
    outcome: str      # "stayed" | "moved_off" | "fled" | "skipped_crowded"
    value: float
    breach: bool


@dataclass
class DriveResult:
    sightings: list = field(default_factory=list)
    guest_scores: dict = field(default_factory=dict)  # archetype -> (stars, tip)
    breaches: int = 0
    stressed: int = 0
    rain: float = 0.0

    @property
    def total_value(self):
        return sum(s.value for s in self.sightings)


def pick_behaviour(rng, data, fauna_name, fauna_row, month):
    tier = fauna_row["Tier"]
    weights = dict(BEHAVIOUR_WEIGHTS[tier])
    if fauna_name == "Leopard":
        weights["TreeClimb"] = 0.15
    if fauna_row.get("Seasonal") == "Migration":
        weights["RiverCrossing"] = 0.06 * _f(data["season"]["RiverCrossings"], MONTHS[month - 1])
    names, w = zip(*weights.items())
    return rng.choices(names, weights=w)[0]


def simulate_drive(data, guests, policy, month=8, start_hour=6.25, hours=3.5, habituation=None, rng=None):
    """Simulate one game drive. `habituation` (species -> 0..1) is updated in place if given."""
    rng = rng or random.Random()
    habituation = habituation if habituation is not None else {}
    occupancy = _f(data["season"]["GuestOccupancy"], MONTHS[month - 1])
    rain = _f(data["season"]["LongRains"], MONTHS[month - 1])
    res = DriveResult(rain=rain)

    events = []
    for name, row in data["fauna"].items():
        hour = start_hour + hours / 2
        lam = _f(row, "EncountersPerDrive") * seasonal_factor(data, row, month) * activity_factor(row, int(hour))
        lam *= hours / 3.5
        lam *= 1.0 - 0.35 * rain  # long grass, dispersed game, closed black-cotton tracks
        # Skittish animals are seen less (they move off before you find them)
        lam *= 0.4 + 0.6 * habituation.get(name, _f(row, "DefaultHabituation"))
        for _ in range(poisson(rng, lam)):
            events.append((rng.uniform(0, hours * 60), name))
    events.sort()

    for minute, name in events:
        row = data["fauna"][name]
        hab = habituation.get(name, _f(row, "DefaultHabituation"))
        behaviour = pick_behaviour(rng, data, name, row, month)
        bmult = _f(data["behaviour"][behaviour], "ValueMultiplier")
        base = _f(row, "BaseSightingValue")
        # Other vehicles turn up in proportion to how good the sighting is and how busy the season is
        vehicles = min(poisson(rng, occupancy * base * bmult / 40.0), CONSERVANCY_VEHICLE_CAP + 3)
        if vehicles > policy.max_vehicles_joined:
            res.sightings.append(Sighting(name, behaviour, minute, vehicles, 0, 0, "skipped_crowded", 0, False))
            continue

        min_app = _f(row, "MinApproachVehicle_m")
        distance = max(min_app * policy.approach_factor, 3.0)
        breach = is_breach(distance, min_app, vehicles)
        stress = disturbance_stress(_f(row, "StressSensitivity"), hab, distance, min_app, vehicles, policy.noise)
        outcome, keep = sighting_outcome(stress)
        value = sighting_value(base, bmult, distance, min_app, start_hour + minute / 60, keep, vehicles)
        habituation[name] = habituation_after(hab, stress)

        res.breaches += int(breach)
        res.stressed += int(stress > 0.6)
        res.sightings.append(Sighting(name, behaviour, minute, vehicles, distance, stress, outcome, value, breach))

    for g in guests:
        res.guest_scores[g] = score_guest(data, data["guests"][g], res, policy, hours)
    return res


STAR_MIDPOINT = 6.0   # raw satisfaction that maps to 3 stars (calibrated from the p10/p50/p90 spread)
STAR_SPREAD = 2.5     # how quickly stars move away from 3 as satisfaction changes


def score_guest(data, gr, res, policy, hours):
    sat = guest_satisfaction(data, gr, res, policy, hours)
    stars = stars_from_satisfaction(sat)
    return round(stars, 2), round(tip_usd(_f(gr, "TipBaseUSD"), stars), 2)


def guest_satisfaction(data, gr, res, policy, hours):
    wish = set(gr["WishlistTags"].split("|"))
    seen, sat = {}, 0.0
    last_minute, longest_gap = 0.0, 0.0
    fear = 0.0
    for s in res.sightings:
        if s.outcome == "skipped_crowded":
            continue
        row = data["fauna"][s.species]
        w = _f(gr, "BirdWeight") if row["Tier"] == "Bird" else _f(gr, "SightingWeight")
        bmult = _f(data["behaviour"][s.behaviour], "ValueMultiplier")
        v = guest_sighting_delta(s.value, w, bmult, _f(gr, "BehaviourWeight"),
                                 s.species in wish and s.species not in seen, seen.get(s.species, 0), s.vehicles,
                                 _f(gr, "CrowdPenalty"), policy.interpretation_skill, _f(gr, "InterpretationWeight"),
                                 _f(gr, "PhotoWeight"), s.outcome == "stayed")
        if row["ThreatLevel"] in DANGEROUS and s.distance_m < 15:
            fear += 0.15
        sat += v
        seen[s.species] = seen.get(s.species, 0) + 1
        longest_gap = max(longest_gap, s.minute - last_minute)
        last_minute = s.minute
    longest_gap = max(longest_gap, hours * 60 - last_minute)
    sat += guest_drive_end_delta(longest_gap, _f(gr, "PatienceMinutes"), _f(gr, "BaseFear"), fear, res.breaches,
                                 _f(gr, "InterpretationWeight"), sum(1 for s in res.sightings if s.outcome == "fled"),
                                 _f(gr, "ComfortWeight"), policy.noise, res.rain)
    return sat


def season(data, guests, policy, month=8, days=30, seed=0):
    rng = random.Random(seed)
    hab = {}
    log = []
    for day in range(days):
        for start in (6.25, 16.0):
            r = simulate_drive(data, guests, policy, month, start, 3.0 if start > 12 else 3.5, hab, rng)
            stars = sum(s for s, _ in r.guest_scores.values()) / len(r.guest_scores)
            tips = sum(t for _, t in r.guest_scores.values())
            log.append((day, start, stars, tips, r.breaches, r.stressed, len([s for s in r.sightings if s.value])))
    return log, hab



# ---- Core maths -------------------------------------------------------------------------------------------
# Pure functions, mirrored 1:1 in C++ (unreal/Source/MaraCore/Public/MaraScoring.h). If you change one,
# change both and regenerate the shared test vectors: python mara/sim/make_test_vectors.py

def is_breach(distance_m, min_approach_m, vehicles):
    return distance_m < min_approach_m - 0.01 or vehicles >= CONSERVANCY_VEHICLE_CAP


def disturbance_stress(sensitivity, habituation, distance_m, min_approach_m, vehicles, noise):
    """0..1 stress an animal takes from one vehicle visit."""
    closeness = max(0.0, (min_approach_m - distance_m) / min_approach_m)
    stress = sensitivity * (0.6 * closeness + 0.08 * vehicles + 0.4 * noise)
    stress *= 1.3 - habituation
    return min(max(stress, 0.0), 1.0)


def sighting_outcome(stress):
    """(outcome, fraction of the sighting's value kept)."""
    if stress > 0.8:
        return "fled", 0.3
    if stress > 0.6:
        return "moved_off", 0.6
    return "stayed", 1.0


def sighting_value(base, behaviour_mult, distance_m, min_approach_m, hour, keep, vehicles):
    proximity = min(1.3, max(0.6, (2 * min_approach_m) / max(distance_m, 1.0) * 0.65))
    light = 1.2 if hour < 8 or hour > 17 else 1.0
    return base * behaviour_mult * proximity * light * keep / (1 + 0.08 * vehicles)


def habituation_after(habituation, stress):
    """Stress erodes habituation; calm sightings slowly restore it."""
    h = habituation - 0.12 * stress if stress > 0.3 else habituation + 0.02
    return min(1.0, max(0.05, h))


def stars_from_satisfaction(sat):
    return 1.0 + 4.0 / (1.0 + math.exp(-(sat - STAR_MIDPOINT) / STAR_SPREAD))


def tip_usd(tip_base, stars):
    return tip_base * max(0.0, (stars - 2.5) / 2.0)


def fault_chance(base_per_100km, km, rough_mult=1.0, mud_mult=1.0, skipped_check_mult=1.0, reliability=1.0):
    """Probability of at least one occurrence of a fault over `km` (Poisson)."""
    # reliability 0.92 (the hero 4x4) is the 1x reference; 0.94 -> 0.75x, 0.88 -> 1.5x
    reliability_mult = max(0.1, (1.0 - reliability) / 0.08)
    lam = base_per_100km * km / 100.0 * rough_mult * mud_mult * skipped_check_mult * reliability_mult
    return 1.0 - math.exp(-lam)


def guest_sighting_delta(value, weight, behaviour_mult, behaviour_weight, first_wishlist_sighting, times_seen_before,
                         vehicles, crowd_penalty, interpretation_skill, interpretation_weight, photo_weight, stayed):
    """Satisfaction one guest gets from one sighting."""
    v = value / 100.0 * weight
    v += (behaviour_mult - 1.0) * 0.15 * behaviour_weight
    if first_wishlist_sighting:
        v *= 1.6
    v /= 1 + times_seen_before  # the third impala herd of the morning adds little
    v -= 0.03 * vehicles * crowd_penalty
    v += 0.06 * interpretation_skill * interpretation_weight
    v += 0.05 * photo_weight * (1.0 if stayed else 0.0) * min(1.0, behaviour_mult - 0.5)
    return v


def guest_drive_end_delta(longest_gap_min, patience_min, base_fear, fear, breaches, interpretation_weight, fled,
                          comfort_weight, noise, rain):
    """End-of-drive adjustments: boredom, fear, rule-breaking seen, animals bolting, rough driving, weather."""
    d = 0.0
    if longest_gap_min > patience_min:
        d -= 0.25 * (longest_gap_min - patience_min) / 30.0
    d -= base_fear * fear * 2.0
    d -= 0.12 * breaches * interpretation_weight
    d -= 0.2 * fled
    d -= 0.3 * comfort_weight * noise
    d -= 1.0 * comfort_weight * rain
    return d

def _mean(xs):
    xs = list(xs)
    return sum(xs) / len(xs) if xs else 0.0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--runs", type=int, default=400)
    ap.add_argument("--season", action="store_true")
    a = ap.parse_args()
    data = load_data()
    guests = list(data["guests"])

    if a.season:
        print("30-day season in August, a full vehicle of mixed guests, two drives a day\n")
        print(f"{'policy':<11} {'week':>4} {'stars':>6} {'tips/drive':>11} {'breaches':>9} {'sightings':>10}")
        for pol in (RESPECTFUL, PUSHY):
            log, hab = season(data, guests, pol)
            for wk in range(4):
                rows = [r for r in log if wk * 7 <= r[0] < (wk + 1) * 7]
                print(f"{pol.name:<11} {wk + 1:>4} {_mean(r[2] for r in rows):>6.2f} {_mean(r[3] for r in rows):>11.0f} "
                      f"{_mean(r[4] for r in rows):>9.2f} {_mean(r[6] for r in rows):>10.1f}")
            low = sorted(hab.items(), key=lambda kv: kv[1])[:4]
            print(f"{'':<11} most skittish after 30 days: " + ", ".join(f"{k} {v:.2f}" for k, v in low) + "\n")
        return

    print(f"{a.runs} morning drives per cell; mean stars (1-5) and tip per guest\n")
    print(f"{'guest':<13}" + "".join(f"{p.name + ' ' + m:>18}" for m in ("Aug", "Apr") for p in (RESPECTFUL, PUSHY)))
    for g in guests:
        cells = []
        for month in (8, 4):
            for pol in (RESPECTFUL, PUSHY):
                rng = random.Random(1)
                sc = [simulate_drive(data, [g], pol, month, rng=rng).guest_scores[g] for _ in range(a.runs)]
                cells.append(f"{_mean(s for s, _ in sc):>9.2f} ${_mean(t for _, t in sc):>6.0f}")
        print(f"{g:<13}" + "".join(f"{c:>18}" for c in cells))


if __name__ == "__main__":
    main()
