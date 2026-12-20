"""Reserve rules from the 2023-32 management plan and the gate rules (park_rules.py)."""
import csv
import os
import re

import park_rules as p

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))


def test_gate_times():
    assert not p.may_enter_reserve(5 * 60 + 59)
    assert p.may_enter_reserve(6 * 60) and p.may_enter_reserve(18 * 60 + 30)
    assert not p.may_enter_reserve(18 * 60 + 31)


def test_curfew():
    assert not p.after_curfew(18 * 60 + 59, True)
    assert p.after_curfew(19 * 60, True) and p.after_curfew(23 * 60, True) and p.after_curfew(5 * 60, True)
    assert not p.after_curfew(21 * 60, False)          # back in camp or out of the reserve
    assert not p.after_curfew(1440 + 10 * 60, True)    # next morning


def test_off_road_by_zone():
    far = 5000.0
    assert p.off_road_allowed(False, p.NONE, 0.0, False)             # conservancy: allowed (its own rules)
    assert not p.off_road_allowed(True, p.HIGH_USE, far, True)        # high use: never, not even for cats
    assert p.off_road_allowed(True, p.LOW_USE, far, True)
    assert not p.off_road_allowed(True, p.LOW_USE, far, False)
    assert not p.off_road_allowed(True, p.LOW_USE, 1499.0, True)      # Mara River zone: never


def test_sightings():
    assert p.sighting_breach(2, 0, 5, 20.0, True, False) == p.TOO_CLOSE_TO_CAT
    assert p.sighting_breach(2, 0, 5, 20.0, False, False) == p.OK      # 25 m is for big cats
    assert p.sighting_breach(5, 0, 1, 40.0, True, False) == p.SIGHTING_FULL
    assert p.sighting_breach(5, 3, 60, 120.0, True, False) == p.OK     # waiting 100 m back
    assert p.sighting_breach(4, 1, 15.5, 40.0, True, False) == p.OVERSTAYED
    assert p.sighting_breach(4, 1, 14.0, 40.0, True, False) == p.OK
    assert p.sighting_breach(4, 1, 10.5, 40.0, True, True) == p.OVERSTAYED   # Mara Triangle: 10 minutes
    assert p.sighting_breach(4, 0, 90, 40.0, True, False) == p.OK      # nobody waiting: no limit


def test_enums_match_the_header():
    pub = os.path.join(ROOT, "unreal", "Source", "MaraCore", "Public")
    for hdr, enum, names in (("MaraDataRows.h", "EMaraReserveZone", p.ZONES),
                             ("MaraDataRows.h", "EMaraParkBreach", p.BREACHES)):
        h = open(os.path.join(pub, hdr)).read()
        body = re.search(r"enum class %s : uint8\s*\{(.*?)\};" % enum, h, re.S).group(1)
        assert re.findall(r"^\s*(\w+)", body, re.M) == list(names), enum


def test_areas_have_a_valid_zone():
    rows = list(csv.DictReader(open(os.path.join(ROOT, "mara", "data", "DT_Areas.csv"), newline="")))
    for r in rows:
        assert r["ReserveZone"] in p.ZONES, r["Name"]
        reserve = r["Kind"] == "Reserve"
        assert (r["ReserveZone"] != "None") == reserve, r["Name"]
        assert r["OffRoadAllowed"] == ("false" if reserve else "true"), r["Name"]
