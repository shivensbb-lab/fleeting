"""Animal behaviour sheets (doc 15), written from the data tables so the doc and the game never disagree.

    python3 mara/sim/behaviour_sheets.py          # rewrite docs/mara-reboot/15-animal-behaviour-sheets.md

Sources: DT_SpeciesBehaviour.csv (one row per species), DT_AnimClipSets.csv (base clips per skeleton family),
DT_Fauna.csv (distances, group sizes, activity) and mara/tools/blender/rig_families.json (skeleton families).
test_behaviour_sheets.py checks the tables against each other and that the doc is up to date.
"""
import csv
import json
import os
from collections import OrderedDict

import species_ranges

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.normpath(os.path.join(HERE, "..", ".."))
DATA = os.path.join(ROOT, "mara", "data")
DOC = os.path.join(ROOT, "docs", "mara-reboot", "15-animal-behaviour-sheets.md")
RIG_FAMILIES = os.path.join(ROOT, "mara", "tools", "blender", "rig_families.json")

# What each reaction means to the herd/animal controller (MaraHerd.h uses the same order).
REACTIONS = OrderedDict([
    ("Ignore", "carries on as if you weren't there"),
    ("Watch", "stops, faces you and watches"),
    ("MoveOff", "walks away at its own pace"),
    ("Flee", "runs away"),
    ("MockCharge", "warns (stare, ears out, head shake), then bluff-charges and stops short if you keep coming"),
    ("Charge", "warns first, then charges for real if you keep coming or surprise it close"),
])
DIETS = ("Carnivore", "Scavenger", "Grazer", "Browser", "Mixed", "Omnivore", "Insectivore")
HUNT_STYLES = ("None", "Stalk", "Sprint", "Chase", "WaterAmbush", "Pounce", "Dig", "Forage", "StrikeFromAir",
               "StompStrike", "PerchDrop")
SOCIAL = ("Pride", "Solitary", "Coalition", "Clan", "Pack", "Family", "Herd", "Harem", "Troop", "Pair", "Pod",
          "Aggregation")


def read_csv(name):
    with open(os.path.join(DATA, name), newline="") as f:
        return list(csv.DictReader(f))


def load():
    behaviour = read_csv("DT_SpeciesBehaviour.csv")
    clips = {r["Name"]: r for r in read_csv("DT_AnimClipSets.csv")}
    fauna = {r["Name"]: r for r in read_csv("DT_Fauna.csv")}
    with open(RIG_FAMILIES) as f:
        families = json.load(f)["families"]
    return behaviour, clips, fauna, families


def pipe(s):
    return [x for x in s.split("|") if x]


def kmh(mps):
    return round(float(mps) * 3.6)


def species_section(b, fauna_row, clip_row, families):
    f = fauna_row
    fam = b["Family"]
    shared = families[fam]["shared"]
    fam_label = fam.replace("_", " ") + (" (shared skeleton)" if shared else " (own skeleton)")
    if float(b["FlyMps"]) > 0 and float(b["SprintMps"]) == 0:
        speed = "flies at about %s km/h" % kmh(b["FlyMps"])
    else:
        speed = "walk %s, trot %s, run %s, top %s km/h" % (
            kmh(b["WalkMps"]), kmh(b["TrotMps"]), kmh(b["RunMps"]), kmh(b["SprintMps"]))
        if float(b["FlyMps"]) > 0:
            speed += "; flies at about %s km/h" % kmh(b["FlyMps"])
    group = f["GroupSizeMin"] if f["GroupSizeMin"] == f["GroupSizeMax"] else "%s–%s" % (
        f["GroupSizeMin"], f["GroupSizeMax"])
    lines = [
        "### %s (*%s*)" % (f["CommonName"], f["ScientificName"]),
        "",
        "| Skeleton | Size | Speed | Group | Active |",
        "|---|---|---|---|---|",
        "| %s | %s m tall, %s m long, %s kg | %s | %s, %s | %s (peaks %s) |" % (
            fam_label, b["ShoulderHeight_m"], b["BodyLength_m"], b["Mass_kg"], speed, b["Social"].lower(),
            group, f["Activity"].lower(), f["PeakHours"].replace("|", ", ")),
        "",
        "- **Moves:** %s Gaits: %s." % (b["Movement"], ", ".join(pipe(b["Gaits"]))),
        "- **Vehicle** (alert inside %s m, never closer than %s m): %s. **On foot** (alert at %s m): %s. %s" % (
            f["FlightDistanceVehicle_m"], f["MinApproachVehicle_m"], REACTIONS[b["VehicleReaction"]],
            f["AlertDistanceOnFoot_m"], REACTIONS[b["FootReaction"]], b["Reactions"]),
        "- **Feeds and hunts:** %s" % b["Feeding"],
        "- **For the animator:** %s" % b["AnimatorNotes"],
        "- **Clips:** the %s set (%d clips) plus its own: %s." % (
            fam.replace("_", " "), len(pipe(clip_row["BaseClips"])), ", ".join(pipe(b["SpecialClips"]))),
        "",
    ]
    return lines


def render():
    behaviour, clips, fauna, families = load()
    out = [
        "# 15: Animal behaviour sheets",
        "",
        "<!-- Written by mara/sim/behaviour_sheets.py from mara/data/DT_SpeciesBehaviour.csv, DT_AnimClipSets.csv"
        " and DT_Fauna.csv. Edit the tables, then run the script; test_all.sh fails if this file is stale. -->",
        "",
        "How each of the 36 species moves, reacts to the vehicle and to people on foot, feeds and hunts, and which"
        " animation clips it needs. These sheets are what the animators, the herd code (`MaraHerd.h`) and the"
        " MoCapAnything clip list (doc 13 §15) work from.",
        "",
        "- **Numbers** are adult (male where the sexes differ), rounded, and **checked against published adult"
        " ranges** (2026-12-20, table below; `test_species_ranges.py` fails if one drifts outside). The game reads"
        " them from `DT_SpeciesBehaviour`, so a fix is one cell.",
        "- **Distances** come from `DT_Fauna` (doc 07 §4): the alert distance for a vehicle, the closest the park"
        " rules let you go, and the alert distance on foot. Closer than the alert distance, the animal does its"
        " reaction below. The reaction is per species; the herd code (`MaraHerd.h`) adds the real-world build-up: a stare first, then the reaction if you keep coming.",
        "- **Clips:** each skeleton family has a base set (shared, retargeted); each species adds its own"
        " signature clips. Every species still has its own model (Shiv's rule).",
        "",
        "## Reactions",
        "",
        "| Reaction | What the animal does |",
        "|---|---|",
    ]
    out += ["| %s | %s |" % (k, v) for k, v in REACTIONS.items()]
    out += [
        "",
        "## At a glance",
        "",
        "| Species | Skeleton | Walk / top speed (km/h) | Vehicle | On foot | Diet | Hunts by |",
        "|---|---|---|---|---|---|---|",
    ]
    for b in behaviour:
        f = fauna[b["Name"]]
        top = b["SprintMps"] if float(b["SprintMps"]) > 0 else b["FlyMps"]
        out.append("| %s | %s | %s / %s | %s | %s | %s | %s |" % (
            f["CommonName"], b["Family"].replace("_", " "), kmh(b["WalkMps"]), kmh(top) if float(top) else "–",
            b["VehicleReaction"], b["FootReaction"], b["Diet"], b["HuntStyle"]))
    out += [
        "",
        "## Checked against published ranges",
        "",
        "Game value, then the published adult range (both sexes). Top speed: the game's sprint (flight for perching"
        " birds) and the fastest reported. Sources: " + "; ".join("**%s** = %s" % (k, v) for k, v in
                                                                 species_ranges.LABELS.items()) + ".",
        "",
        "| Species | Height m | Length m | Mass kg | Top km/h | Sources |",
        "|---|---|---|---|---|---|",
    ]
    for b in behaviour:
        h, ln, kg, top, src = species_ranges.RANGES[b["Name"]]
        game_top = b["SprintMps"] if float(b["SprintMps"]) > 0 else b["FlyMps"]
        out.append("| %s | %s (%g–%g) | %s (%g–%g) | %s (%g–%g) | %s (max %s) | %s |" % (
            fauna[b["Name"]]["CommonName"], b["ShoulderHeight_m"], h[0], h[1], b["BodyLength_m"], ln[0], ln[1],
            b["Mass_kg"], kg[0], kg[1], kmh(game_top), kmh(top[1]), ", ".join(src)))
    out += [
        "",
        "## Clip sets per skeleton family",
        "",
        "Base clips first, in the order to make them. Footage is what to feed MoCapAnything (doc 13 §15): Shiv's own"
        " video, CC0/CC-BY, or licensed, never YouTube rips. Families are listed by how many species share them, so"
        " the first rows unlock the most animals.",
        "",
        "| Family | Species | Base clips | Footage for MoCap |",
        "|---|---|---|---|",
    ]
    by_size = sorted(families.items(), key=lambda kv: (-len(kv[1]["species"]), kv[0]))
    for fam, info in by_size:
        c = clips[fam]
        out.append("| %s | %d | %s | %s |" % (
            fam.replace("_", " "), len(info["species"]), ", ".join(pipe(c["BaseClips"])), c["FootageForMoCap"]))
    total = sum(len(pipe(clips[b["Family"]]["BaseClips"])) + len(pipe(b["SpecialClips"])) for b in behaviour)
    unique = sum(len(pipe(c["BaseClips"])) for c in clips.values()) + sum(
        len(pipe(b["SpecialClips"])) for b in behaviour)
    out += [
        "",
        "That's %d clips across all species, but only %d to make, because base sets are shared and retargeted." % (
            total, unique),
        "",
        "## Species",
        "",
    ]
    for b in behaviour:
        out += species_section(b, fauna[b["Name"]], clips[b["Family"]], families)
    return "\n".join(out).rstrip() + "\n"


if __name__ == "__main__":
    with open(DOC, "w") as fh:
        fh.write(render())
    print("wrote", os.path.relpath(DOC, ROOT))
