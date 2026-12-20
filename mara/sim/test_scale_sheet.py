"""The animal scale sheet (doc 17) covers every species once and is up to date with DT_SpeciesBehaviour."""
import behaviour_sheets as bs
import scale_sheet as ss


def test_every_species_is_drawn_once():
    names = [n for _, row in ss.ROWS for n in row]
    assert sorted(names) == sorted(r["Name"] for r in bs.load()[0])


def test_svg_is_up_to_date():
    with open(ss.OUT) as f:
        assert f.read() == ss.render(), "run python3 mara/sim/scale_sheet.py"
