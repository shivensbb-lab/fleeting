"""docs/mara-reboot/20-mocap-clip-prompts.md must match DT_AnimClipSets.csv, and every prompt must follow the rules."""
import csv
import subprocess
import sys
from pathlib import Path

from mara_mocap_prompts import EN, SKIP, ZH, build

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
CSV = ROOT / "mara/data/DT_AnimClipSets.csv"
DOC = ROOT / "docs/mara-reboot/20-mocap-clip-prompts.md"


def test_prompts_file_is_up_to_date(tmp_path):
    out = tmp_path / "p.md"
    subprocess.run([sys.executable, str(HERE / "mara_mocap_prompts.py"), "--csv", str(CSV), "--out", str(out)],
                   check=True, capture_output=True)
    assert out.read_text(encoding="utf-8") == DOC.read_text(encoding="utf-8"), \
        "re-run mara_mocap_prompts.py (see its docstring) after changing DT_AnimClipSets.csv"


def test_every_clip_is_prompted_or_deliberately_skipped():
    with open(CSV, newline="", encoding="utf-8") as f:
        clips = {c for r in csv.DictReader(f) for c in r["BaseClips"].split("|")}
    unknown = clips - set(EN) - SKIP
    assert not unknown, f"clips with no prompt and not in SKIP: {sorted(unknown)}"
    assert set(EN) == set(ZH), "every English stage needs its Chinese mirror"


def test_prompts_follow_the_mocap_and_sourcing_rules():
    with open(CSV, newline="", encoding="utf-8") as f:
        rows = [build(r["Name"], c) for r in csv.DictReader(f) for c in r["BaseClips"].split("|")
                if c in EN and c not in SKIP]
    assert len(rows) >= 100
    for r in rows:
        assert "locked off on a tripod" in r["prompt_en_mirror"] and "one continuous shot" in r["prompt_en_mirror"]
        assert r["settings"]["sound"] == "off" and r["settings"]["aspect_ratio"] == "16:9"
        assert "Open Generative" in r["settings"]["model"]          # local generation only (Shiv's rule)
        assert r["motion_budget"] <= 6
        assert "MoCapAnything V2" in r["mocap_route"]
    text = DOC.read_text(encoding="utf-8").lower()
    assert "kling" not in text and "muapi cloud route" in text
