import csv
import json
import os
import re

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "..", "data")
METARIGS = {"horse", "cat", "wolf", "bird", "basic_quadruped", "basic_human", "human", "shark"}  # Rigify's built-ins


def _load():
    with open(os.path.join(HERE, "rig_families.json")) as f:
        return json.load(f)


def test_every_species_has_exactly_one_skeleton_family():
    with open(os.path.join(DATA, "DT_SpeciesVisuals.csv"), newline="") as f:
        species = [r["Name"] for r in csv.DictReader(f)]
    seen = {}
    for fam, cfg in _load()["families"].items():
        for s in cfg["species"]:
            assert s not in seen, f"{s} is in both {seen[s]} and {fam}"
            seen[s] = fam
    assert set(seen) == set(species), (set(species) - set(seen), set(seen) - set(species))


def test_families_use_real_metarigs_and_one_offs_are_single():
    cfg = _load()
    re.compile(cfg["strip_bones"])
    for fam, c in cfg["families"].items():
        assert c["metarig"] in METARIGS, fam
        if not c["shared"]:
            assert len(c["species"]) == 1, f"one-off family {fam} must hold one species"
