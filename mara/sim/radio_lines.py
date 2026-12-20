"""What rangers, other guides, the head guide and the camp manager say on the radio (DT_RadioLines.csv).

Lines are data, tied to a trigger: a park-rule breach (park_rules.py), a sighting, a crossing or an incident.
pick_line() chooses one by weight from a 0..1 roll; fill() puts in the {Tokens}. Ported to C++ in MaraRadioLines.h
(the pick and the breach -> trigger map), checked on shared vectors (make_radio_vectors.py).
"""
import csv
import os
import re

import park_rules as p

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data", "DT_RadioLines.csv")

# Same order as EMaraRadioTrigger.
TRIGGERS = ("CurfewWarning", "AfterCurfew", "OffRoad", "TooCloseToCat", "SightingFull", "Overstayed", "Speeding",
            "ClosedArea", "FineIssued", "RadioNearWildlife", "SightingShared", "SightingAskedFor", "SightingOver",
            "CrossingBuilding", "CrossingOn", "VehicleStuck", "Breakdown", "GuestHurt", "CampCheckIn", "CampRequest")
SPEAKERS = ("Ranger", "HeadGuide", "CampManager", "RivalGuide")
CHANNELS = ("Camp", "ConservancyGuides", "ReserveShared", "Emergency")   # EMaraRadioChannel
LANGUAGES = ("English", "Swahili", "Maa")
TOKENS = ("Player", "Species", "Place", "Minutes", "Fine", "Code")

# park_rules breach index -> trigger index (None -> -1).
BREACH_TRIGGER = {p.OK: -1, p.AFTER_CURFEW: TRIGGERS.index("AfterCurfew"), p.OFF_ROAD: TRIGGERS.index("OffRoad"),
                  p.TOO_CLOSE_TO_CAT: TRIGGERS.index("TooCloseToCat"),
                  p.SIGHTING_FULL: TRIGGERS.index("SightingFull"), p.OVERSTAYED: TRIGGERS.index("Overstayed")}


def load(path=DATA):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def lines_for(rows, trigger):
    return [r for r in rows if r["Trigger"] == trigger]


def pick_index(weights, roll):
    """Index chosen by weight for a roll in [0, 1); -1 if there is nothing to pick."""
    total = sum(w for w in weights if w > 0)
    if total <= 0:
        return -1
    target = min(max(roll, 0.0), 1.0) * total
    acc = 0.0
    last = -1
    for i, w in enumerate(weights):
        if w <= 0:
            continue
        acc += w
        last = i
        if target < acc:
            return i
    return last


def pick_line(rows, trigger, roll):
    cands = lines_for(rows, trigger)
    i = pick_index([float(r["Weight"]) for r in cands], roll)
    return cands[i] if i >= 0 else None


def tokens_in(line):
    return re.findall(r"\{(\w+)\}", line)


def fill(line, values):
    return re.sub(r"\{(\w+)\}", lambda m: str(values.get(m.group(1), m.group(0))), line)
