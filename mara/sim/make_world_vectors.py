#!/usr/bin/env python3
"""Writes shared test vectors so the C++ port (MaraWorld.h) is checked against world_sim.py.
Run after changing either side:  python mara/sim/make_world_vectors.py"""
import os
import random
import sys

sys.path.insert(0, os.path.dirname(__file__))
import drive_sim as d  # noqa: E402
import world_sim as w  # noqa: E402

OUT = os.path.join(os.path.dirname(__file__), "..", "..", "unreal", "Tests", "mara_world_vectors.csv")
ACT = ["drive", "foot", "camp"]
IN_KEYS = ["fatigue", "minutes", "act", "minute", "bed", "collapsed", "in_bed", "day", "base", "raise_pct", "steps",
           "max_steps", "salary", "fines", "carried", "stars", "breaches", "days_in_grade", "req_days", "req_stars",
           "req_br", "x_cm", "y_cm", "rank", "gw", "u_rank", "u_day", "u_gw", "doy", "row", "hour"]
OUT_KEYS = ["f_awake", "collapse", "bed_ok", "wake", "hours", "f_after", "missed", "nap", "spot", "year", "month",
            "dom", "doy_out", "payday", "pay", "net", "carry", "raise", "exam", "cell_ok", "col", "row_out", "open",
            "mig", "el", "az", "pitch", "yaw", "scale"]


def main():
    rng = random.Random(7)
    weights = [float(d.load_data()["season"]["Migration"][m]) for m in d.MONTHS]
    rows = []
    for _ in range(400):
        v = dict(fatigue=rng.random(), minutes=rng.uniform(0, 600), act=rng.randrange(3),
                 minute=rng.uniform(300, 1620), bed=rng.uniform(1100, 1600), collapsed=int(rng.random() < 0.2),
                 in_bed=int(rng.random() < 0.7), day=rng.randint(1, 900), base=rng.choice([25000, 40000, 60000, 90000]),
                 raise_pct=rng.choice([4, 5]), steps=rng.randint(0, 9), max_steps=rng.choice([5, 6, 8]),
                 salary=rng.choice([25000, 40000, 63000]), fines=rng.choice([0, 2000, 15000, 50000]),
                 carried=rng.choice([0, 0, 5000, 30000]), stars=rng.uniform(2, 5), breaches=rng.randint(0, 3),
                 days_in_grade=rng.randint(0, 400), req_days=rng.choice([0, 30, 90, 180]),
                 req_stars=rng.choice([0, 3.2, 3.6, 4.0]), req_br=rng.choice([0, 1, 2, 99]),
                 x_cm=rng.uniform(-1e6, 7.2e6), y_cm=rng.uniform(-1e6, 7.2e6), rank=rng.randint(0, 4),
                 gw=rng.random(), u_rank=rng.randint(0, 4), u_day=rng.choice([0, 14, 30, 60, 90]),
                 u_gw=rng.choice([0, 0.3, 0.5]), doy=rng.randint(1, 365), row=rng.randint(0, 8),
                 hour=rng.uniform(4, 21))
        a = ACT[v["act"]]
        wake, hours, f_after, missed = w.sleep(v["bed"], v["fatigue"], bool(v["collapsed"]))
        y, m, dom, doy_out = w.date_from_day(v["day"])
        pay = w.monthly_salary(v["base"], v["raise_pct"], v["steps"], v["max_steps"])
        net, carry = w.payslip(v["salary"], v["fines"], v["carried"])
        cell = w.cell_from_local_cm(v["x_cm"], v["y_cm"])
        el, az = w.sun_position(v["doy"], v["hour"])
        pitch, yaw = w.sun_light_rotation(el, az)
        o = dict(f_awake=w.fatigue_after_awake(v["fatigue"], v["minutes"], a),
                 collapse=int(w.should_collapse(v["minute"], v["fatigue"])),
                 bed_ok=int(w.can_go_to_bed(v["minute"], bool(v["in_bed"]))), wake=wake, hours=hours, f_after=f_after,
                 missed=int(missed), nap=w.nap(v["fatigue"], v["minutes"]), spot=w.spotting_mult(v["fatigue"]),
                 year=y, month=m, dom=dom, doy_out=doy_out, payday=int(w.is_payday(v["day"])), pay=pay, net=net,
                 carry=carry, raise_=int(w.raise_earned(v["stars"], v["breaches"])),
                 exam=int(w.can_sit_exam(v["days_in_grade"], v["stars"], v["breaches"], v["req_days"], v["req_stars"],
                                         v["req_br"])),
                 cell_ok=int(cell is not None), col=cell[0] if cell else -1, row_out=cell[1] if cell else -1,
                 open=int(w.area_open(v["rank"], v["day"], v["gw"], v["u_rank"], v["u_day"], v["u_gw"])),
                 mig=w.migration_presence(v["doy"], v["row"], weights), el=el, az=az, pitch=pitch, yaw=yaw,
                 scale=w.time_scale(a))
        o["raise"] = o.pop("raise_")
        rows.append((v, o))
    # Money and the midday nap (doc 14): a second, smaller file so the main vector layout stays as it is.
    money = []
    for _ in range(300):
        net = rng.choice([0, 1500, 3000, 3001, 25000, 40000, 63000, 140000]) + rng.randint(0, 5) * 100
        share, living = rng.choice([0, 10, 25, 33, 50, 100, 120, -5]), rng.choice([0, 3000, 5000])
        minute = rng.uniform(600, 960)
        in_bed = int(rng.random() < 0.7)
        home, kept = w.spending_money(net, share, living)
        money.append([net, share, living, minute, in_bed, home, kept, int(w.can_nap(minute, in_bed)),
                      w.nap_minutes_until_tea(minute)])
    with open(OUT.replace(".csv", "_money.csv"), "w") as f:
        f.write("net,share,living,minute,in_bed,home,kept,can_nap,nap_minutes\n")
        for r in money:
            f.write(",".join(repr(float(x)) for x in r) + "\n")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w") as f:
        f.write(",".join(IN_KEYS + OUT_KEYS) + "\n")
        for v, o in rows:
            f.write(",".join(repr(float(v[k])) for k in IN_KEYS) + "," + ",".join(repr(float(o[k])) for k in OUT_KEYS)
                    + "\n")
    with open(OUT.replace(".csv", "_migration_weights.csv"), "w") as f:
        f.write(",".join(repr(x) for x in weights) + "\n")
    print(f"wrote {len(rows)} vectors to {os.path.normpath(OUT)}")


if __name__ == "__main__":
    main()
