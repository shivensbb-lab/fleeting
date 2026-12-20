"""Doc 18's plan covers every generated species and every signature clip, and the doc is up to date."""
import reference_plan as rp

BEH = rp.read("DT_SpeciesBehaviour.csv")


def test_every_generated_species_has_a_picture_brief():
    generated = [r["Name"] for r in BEH if r["Name"] not in rp.PRE_MADE]
    assert list(rp.MUST_SHOW) == generated  # same order as the table, none missing, none extra
    assert len(generated) == 34
    assert set(rp.VARIANTS) <= set(generated)
    assert set(rp.SCARCE_PICTURES) <= set(generated)


def test_every_family_has_views():
    for r in BEH:
        assert rp.body_plan(r["Family"]) in rp.VIEWS


def test_clip_classes_are_real_and_disjoint():
    clips = {c for r in BEH for c in r["SpecialClips"].split("|")}
    assert not rp.HARD & rp.ADDITIVE
    assert (rp.HARD | rp.ADDITIVE | rp.HERO) <= clips, (rp.HARD | rp.ADDITIVE | rp.HERO) - clips
    assert not rp.HERO & (rp.HARD | rp.ADDITIVE)


def test_doc_is_up_to_date():
    with open(rp.DOC) as f:
        assert f.read() == rp.render(), "run python3 mara/sim/reference_plan.py"
