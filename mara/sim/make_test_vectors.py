#!/usr/bin/env python3
"""Writes shared test vectors so the C++ port (MaraScoring.h) is checked against the Python model.
Run after changing either side:  python mara/sim/make_test_vectors.py"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import drive_sim as d  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "unreal", "Tests", "mara_scoring_vectors.csv")


def main():
    rng = random.Random(42)
    vecs = []
    for _ in range(300):
        sens, hab = rng.random(), rng.random()
        min_app = rng.choice([10, 15, 20, 25, 30, 40, 50])
        dist = max(3.0, min_app * rng.uniform(0.3, 1.5))
        veh = rng.randint(0, 8)
        noise = rng.random()
        base, bmult = rng.choice([8, 20, 40, 80, 100]), rng.choice([1.0, 1.3, 1.7, 2.5, 3.0])
        hour = rng.uniform(5, 20)
        stress = d.disturbance_stress(sens, hab, dist, min_app, veh, noise)
        outcome, keep = d.sighting_outcome(stress)
        sat = rng.uniform(-2, 14)
        stars = d.stars_from_satisfaction(sat)
        tipb = rng.choice([35, 40, 60, 120])
        gw, bw, cp, isk, iw, pw = (rng.uniform(0.3, 2) for _ in range(6))
        first, seen_before, stayed = rng.random() < 0.3, rng.randint(0, 3), rng.random() < 0.7
        gap, pat, bf, fear, br, fled = rng.uniform(0, 200), rng.uniform(30, 150), rng.random(), rng.random(), rng.randint(0, 5), rng.randint(0, 2)
        rain = rng.random()
        fb, km = rng.choice([0.003, 0.01, 0.04, 0.12]), rng.uniform(10, 120)
        rough, mud, skip, rel = rng.choice([1, 3]), rng.choice([1, 12]), rng.choice([1, 1.5, 4]), rng.choice([0.88, 0.92, 0.95])
        vecs.append({
            "in": dict(sens=sens, hab=hab, min_app=min_app, dist=dist, veh=veh, noise=noise, base=base, bmult=bmult,
                       hour=hour, sat=sat, tipb=tipb, fb=fb, km=km, rough=rough, mud=mud, skip=skip, rel=rel,
                       gw=gw, bw=bw, first=first, seen_before=seen_before, cp=cp, isk=isk, iw=iw, pw=pw, stayed=stayed,
                       gap=gap, pat=pat, bf=bf, fear=fear, br=br, fled=fled, rain=rain),
            "out": dict(breach=d.is_breach(dist, min_app, veh), stress=stress, outcome=outcome, keep=keep,
                        value=d.sighting_value(base, bmult, dist, min_app, hour, keep, veh),
                        hab_after=d.habituation_after(hab, stress), stars=stars, tip=d.tip_usd(tipb, stars),
                        fault=d.fault_chance(fb, km, rough, mud, skip, rel),
                        g_sight=d.guest_sighting_delta(d.sighting_value(base, bmult, dist, min_app, hour, keep, veh), gw,
                                                       bmult, bw, first, seen_before, veh, cp, isk, iw, pw, stayed),
                        g_end=d.guest_drive_end_delta(gap, pat, bf, fear, br, iw, fled, gw, noise, rain)),
        })
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    in_keys = ["sens", "hab", "min_app", "dist", "veh", "noise", "base", "bmult", "hour", "sat", "tipb", "fb", "km",
               "rough", "mud", "skip", "rel", "gw", "bw", "first", "seen_before", "cp", "isk", "iw", "pw", "stayed",
               "gap", "pat", "bf", "fear", "br", "fled", "rain"]
    out_keys = ["breach", "stress", "outcome", "keep", "value", "hab_after", "stars", "tip", "fault", "g_sight", "g_end"]
    code = {"stayed": 0, "moved_off": 1, "fled": 2}
    with open(OUT, "w") as f:
        f.write(",".join(in_keys + out_keys) + "\n")
        for v in vecs:
            o = dict(v["out"], breach=int(v["out"]["breach"]), outcome=code[v["out"]["outcome"]])
            f.write(",".join(repr(float(v["in"][k])) for k in in_keys) + "," +
                    ",".join(repr(float(o[k])) for k in out_keys) + "\n")
    print(f"wrote {len(vecs)} vectors to {os.path.normpath(OUT)}")


if __name__ == "__main__":
    main()
