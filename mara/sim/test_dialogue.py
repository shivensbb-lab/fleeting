"""Consistency checks for mara/data/DT_Dialogue.csv (the Crossing Day script, doc 08)."""
import csv
import re
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data" / "DT_Dialogue.csv"
CAST = {"Player", "Saitoti", "MamaNjeri", "Kamau", "RangerChebet", "Arjun", "Priya", "Lars", "Margaret"}
LANGS = {"English", "Swahili", "Maa"}
EFFECT = re.compile(r"^[A-Za-z]+(\.[A-Za-z]+)?:[+-]?\d+(\.\d+)?$")


def rows():
    with DATA.open(newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def test_rows_are_well_formed():
    rs = rows()
    names = [r["Name"] for r in rs]
    assert len(names) == len(set(names)), "duplicate row names"
    for r in rs:
        assert r["Speaker"] in CAST, r["Name"]
        assert r["Language"] in LANGS, r["Name"]
        assert r["Line"].strip(), r["Name"]
        assert r["IsChoice"] in ("true", "false"), r["Name"]
        assert r["NeedsReview"] in ("true", "false"), r["Name"]
        if r["IsChoice"] == "true":
            assert r["Speaker"] == "Player" and r["ChoiceGroup"], r["Name"]
        for e in filter(None, r["Effects"].split("|")):
            assert EFFECT.match(e), f"{r['Name']}: bad effect {e!r}"


def test_next_points_somewhere_and_groups_have_options():
    rs = rows()
    names = {r["Name"] for r in rs}
    groups = {}
    for r in rs:
        if r["ChoiceGroup"]:
            groups.setdefault(r["ChoiceGroup"], []).append(r["Name"])
    for r in rs:
        if r["Next"]:
            assert r["Next"] in names or r["Next"] in groups, f"{r['Name']} -> {r['Next']}"
    # Beat 6 choices are offered by gameplay (the blocking-vans event), not by a line.
    for g, opts in groups.items():
        assert len(opts) >= 2, f"choice group {g} has one option"


def test_all_maa_lines_flagged_for_review():
    for r in rows():
        if r["Language"] == "Maa":
            assert r["NeedsReview"] == "true", r["Name"]
