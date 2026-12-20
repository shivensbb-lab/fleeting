"""Checks DT_SpeciesBehaviour / DT_AnimClipSets against the other tables, and that doc 15 is up to date."""
import re

import behaviour_sheets as bs

BEHAVIOUR, CLIPS, FAUNA, FAMILIES = bs.load()
VISUALS = {r["Name"]: r for r in bs.read_csv("DT_SpeciesVisuals.csv")}
CLIP_NAME = re.compile(r"^[A-Z][A-Za-z]+$")


def test_one_row_per_species_in_fauna_order():
    assert [b["Name"] for b in BEHAVIOUR] == list(FAUNA)


def test_family_matches_the_rig_families():
    fam_of = {s: fam for fam, info in FAMILIES.items() for s in info["species"]}
    for b in BEHAVIOUR:
        assert b["Family"] == fam_of[b["Name"]], b["Name"]


def test_every_family_has_a_clip_set_and_nothing_extra():
    assert set(CLIPS) == set(FAMILIES)


def test_walk_speed_matches_species_visuals():
    for b in BEHAVIOUR:
        assert float(b["WalkMps"]) == float(VISUALS[b["Name"]]["WalkSpeedMps"]), b["Name"]


def test_speeds_go_up_walk_trot_run_sprint():
    for b in BEHAVIOUR:
        w, t, r, s, fly = (float(b[k]) for k in ("WalkMps", "TrotMps", "RunMps", "SprintMps", "FlyMps"))
        if w == 0:  # perched fliers: they don't walk in the game, they fly
            assert t == r == s == 0 and fly > 0, b["Name"]
        else:
            assert 0 < w <= t <= r <= s <= 30, b["Name"]  # nothing on land beats ~30 m/s (cheetah ~28)


def test_birds_fly_and_mammals_dont():
    for b in BEHAVIOUR:
        is_bird = FAUNA[b["Name"]]["Tier"] == "Bird"
        assert (float(b["FlyMps"]) > 0) == is_bird, b["Name"]


def test_sizes_are_sane():
    for b in BEHAVIOUR:
        assert 0.2 <= float(b["ShoulderHeight_m"]) <= 4.0, b["Name"]
        assert 0.3 <= float(b["BodyLength_m"]) <= 7.0, b["Name"]
        assert 0.05 <= float(b["Mass_kg"]) <= 7000, b["Name"]
    mass = {b["Name"]: float(b["Mass_kg"]) for b in BEHAVIOUR}
    assert max(mass, key=mass.get) == "Elephant"
    assert mass["Lion"] > mass["Leopard"] > mass["Cheetah"] > mass["Serval"]


def test_enums_are_known():
    for b in BEHAVIOUR:
        assert b["VehicleReaction"] in bs.REACTIONS and b["FootReaction"] in bs.REACTIONS, b["Name"]
        assert b["Diet"] in bs.DIETS and b["HuntStyle"] in bs.HUNT_STYLES, b["Name"]
        assert b["Social"] in bs.SOCIAL, b["Name"]


def test_reactions_fit_the_threat_level():
    order = list(bs.REACTIONS)
    for b in BEHAVIOUR:
        threat = FAUNA[b["Name"]]["ThreatLevel"]
        if threat == "Aggressive":  # doc 07: aggressive animals are the ones that charge people on foot
            assert b["FootReaction"] in ("MockCharge", "Charge"), b["Name"]
        if threat == "Passive":
            assert b["FootReaction"] not in ("MockCharge", "Charge"), b["Name"]
            assert b["VehicleReaction"] not in ("MockCharge", "Charge"), b["Name"]
        # people on foot are never less alarming than the vehicle (except chargers, which are their own scale)
        if b["FootReaction"] not in ("MockCharge", "Charge"):
            assert order.index(b["FootReaction"]) >= order.index(b["VehicleReaction"]), b["Name"]


def test_diet_and_hunting_agree():
    for b in BEHAVIOUR:
        if b["Diet"] in ("Grazer", "Browser", "Mixed"):
            assert b["HuntStyle"] == "None", b["Name"]
        else:
            assert b["HuntStyle"] != "None", b["Name"]


def test_clip_names_are_clean_and_specials_add_something():
    for fam, c in CLIPS.items():
        base = bs.pipe(c["BaseClips"])
        assert len(base) == len(set(base)) and all(CLIP_NAME.match(x) for x in base), fam
        assert c["FootageForMoCap"], fam
    for b in BEHAVIOUR:
        base = set(bs.pipe(CLIPS[b["Family"]]["BaseClips"]))
        special = bs.pipe(b["SpecialClips"])
        assert special and all(CLIP_NAME.match(x) for x in special), b["Name"]
        assert not base & set(special), (b["Name"], base & set(special))
        assert len(special) == len(set(special)), b["Name"]


def test_every_sheet_has_its_notes():
    for b in BEHAVIOUR:
        for k in ("Movement", "Reactions", "Feeding", "AnimatorNotes"):
            assert len(b[k]) > 20, (b["Name"], k)


def test_doc_15_is_up_to_date():
    with open(bs.DOC) as f:
        assert f.read() == bs.render(), "doc 15 is stale: run python3 mara/sim/behaviour_sheets.py"
