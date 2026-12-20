import os
import re

import park_rules as p
import radio_lines as r

ROWS = r.load()
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..")


def test_rows_are_valid():
    names = [x["Name"] for x in ROWS]
    assert len(names) == len(set(names))
    for x in ROWS:
        assert x["Trigger"] in r.TRIGGERS, x
        assert x["Speaker"] in r.SPEAKERS, x
        assert x["Channel"] in r.CHANNELS, x
        assert x["Language"] in r.LANGUAGES, x
        assert float(x["Weight"]) > 0, x
        assert 0 < len(x["Line"]) <= 140, x["Name"]   # radio calls are short
        assert set(r.tokens_in(x["Line"])) <= set(r.TOKENS), x["Name"]
        if x["Language"] != "English":
            assert x["Notes"].startswith("EN:"), x["Name"]   # every non-English line carries its translation
        if x["Speaker"] == "Ranger":
            assert x["Channel"] in ("ReserveShared", "Emergency"), x["Name"]
        if x["Speaker"] in ("HeadGuide", "CampManager"):
            assert x["Channel"] in ("Camp", "Emergency"), x["Name"]


def test_every_trigger_has_a_line():
    for t in r.TRIGGERS:
        assert r.lines_for(ROWS, t), t


def test_every_breach_has_a_ranger_line():
    for b, t in r.BREACH_TRIGGER.items():
        if b == p.OK:
            assert t == -1
            continue
        assert any(x["Speaker"] == "Ranger" for x in r.lines_for(ROWS, r.TRIGGERS[t])), p.BREACHES[b]


def test_three_voices_shiv_asked_for():
    speakers = {x["Speaker"] for x in ROWS}
    assert {"Ranger", "RivalGuide", "CampManager"} <= speakers


def test_pick_and_fill():
    assert r.pick_index([], 0.5) == -1
    assert r.pick_index([1.0, 1.0], 0.0) == 0 and r.pick_index([1.0, 1.0], 0.99) == 1
    assert r.pick_index([0.0, 2.0], 0.1) == 1 and r.pick_index([1.0, 3.0], 1.0) == 1
    line = r.pick_line(ROWS, "TooCloseToCat", 0.0)
    assert line["Speaker"] == "Ranger"
    assert r.fill(line["Line"], {"Species": "leopard"}).startswith("You're too close to the leopard")
    assert r.fill("{Unknown} stays", {}) == "{Unknown} stays"


def test_only_taught_code_words_in_lines():
    # Code words are invented for the game (doc 08); lines use the {Code} token, never a hard-coded word.
    for x in ROWS:
        assert "Mfalme" not in x["Line"], x["Name"]


def test_enums_match_the_header():
    h = open(os.path.join(ROOT, "unreal", "Source", "MaraCore", "Public", "MaraDataRows.h")).read()
    for enum, names in (("EMaraRadioTrigger", r.TRIGGERS), ("EMaraRadioChannel", r.CHANNELS)):
        body = re.search(r"enum class %s : uint8\s*\{(.*?)\};" % enum, h, re.S).group(1)
        assert re.findall(r"^\s*(\w+)", body, re.M) == list(names), enum
