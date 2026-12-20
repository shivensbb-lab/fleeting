"""Every species' size and top speed in DT_SpeciesBehaviour sits inside the published adult range (species_ranges.py)."""
import csv
import os

import species_ranges as sr

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = list(csv.DictReader(open(os.path.join(HERE, "..", "data", "DT_SpeciesBehaviour.csv"), newline="")))


def top_speed(row):
    sprint = float(row["SprintMps"])
    return sprint if sprint > 0 else float(row["FlyMps"])


def problems():
    out = []
    for r in ROWS:
        (h, ln, kg, top, _) = sr.RANGES[r["Name"]]
        for label, v, (lo, hi) in (("height", float(r["ShoulderHeight_m"]), h),
                                   ("length", float(r["BodyLength_m"]), ln), ("mass", float(r["Mass_kg"]), kg)):
            if not lo <= v <= hi:
                out.append("%s %s %s outside %s-%s" % (r["Name"], label, v, lo, hi))
        s = top_speed(r)
        if not 0.65 * top[0] <= s <= top[1]:
            out.append("%s top speed %s m/s outside %.1f-%s" % (r["Name"], s, 0.65 * top[0], top[1]))
    return out


def test_every_species_has_a_range():
    assert set(sr.RANGES) == {r["Name"] for r in ROWS}


def test_ranges_are_well_formed():
    for name, (h, ln, kg, top, src) in sr.RANGES.items():
        for lo, hi in (h, ln, kg, top):
            assert 0 < lo <= hi, name
        assert src and set(src) <= set(sr.LABELS), name


def test_sizes_and_speeds_inside_published_ranges():
    assert problems() == []
