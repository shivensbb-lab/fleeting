"""Behaviour checks for the open-world rules (world_sim.py)."""
import math

import world_sim as w
import drive_sim as d


def test_a_normal_day_ends_rested_after_sleep():
    f = 0.0
    f = w.fatigue_after_awake(f, 4 * 60, "drive")       # morning drive
    f = w.fatigue_after_awake(f, 5 * 60, "camp")        # midday
    f = w.fatigue_after_awake(f, 3 * 60, "drive")       # afternoon drive
    f = w.fatigue_after_awake(f, 4 * 60, "camp")        # evening to ~22:00
    assert 0.6 < f < 0.9
    assert not w.should_collapse(22 * 60, f)
    wake, hours, after, missed = w.sleep(22 * 60, f)
    assert wake == w.WAKE_MINUTE and math.isclose(hours, 7.5) and after == 0.0 and not missed


def test_staying_up_too_late_collapses_and_misses_the_morning():
    assert w.should_collapse(w.COLLAPSE_MINUTE, 0.5)
    wake, hours, after, missed = w.sleep(w.COLLAPSE_MINUTE, 0.95, collapsed=True)
    assert wake == w.COLLAPSE_WAKE_MINUTE and missed and hours == 6.0


def test_short_night_carries_tiredness():
    _, hours, after, _ = w.sleep(25 * 60, 0.3)          # bed at 01:00, alarm 05:30
    assert hours == 4.5 and after >= 0.07


def test_bed_only_ends_the_day_in_the_evening():
    assert not w.can_go_to_bed(14 * 60, True)
    assert not w.can_go_to_bed(21 * 60, False)
    assert w.can_go_to_bed(21 * 60, True)
    assert w.nap(0.5, 60) < 0.5


def test_a_game_hour_lasts_twenty_real_minutes():
    for act in ("drive", "foot", "camp"):
        assert math.isclose(60 / w.time_scale(act), 20.0)   # Shiv: 20 real minutes per game hour (3x)
    assert math.isclose(w.time_scale("drive", 10.0), 144.0)  # the setting still allows any day length


def test_camp_is_on_the_river_in_the_home_area():
    cell = w.cell_from_local_cm(*w.CAMP_LOCAL_CM)
    home = next(a for a in w.load_areas() if a["Name"] == "HomeConservancy")
    assert cell == (5, 3) and cell in w.parse_cells(home["Cells"])


def test_calendar_and_payday():
    assert w.date_from_day(1)[1:3] == (8, 14)           # Crossing Day, 14 August
    assert w.date_from_day(18)[1:3] == (8, 31) and w.is_payday(18)
    assert w.date_from_day(19)[1:3] == (9, 1) and not w.is_payday(19)
    y, m, dom, doy = w.date_from_day(1 + 365)
    assert (y, m, dom) == (1, 8, 14) and doy == 226


def test_salary_is_the_only_money_and_fines_come_off_it():
    career = {r["Name"]: r for r in w.load_career()}
    jr = career["JuniorGuide"]
    s0 = w.monthly_salary(float(jr["MonthlySalaryKES"]), float(jr["YearlyRaisePct"]), 0, int(jr["MaxRaiseSteps"]))
    s2 = w.monthly_salary(float(jr["MonthlySalaryKES"]), float(jr["YearlyRaisePct"]), 2, int(jr["MaxRaiseSteps"]))
    assert s0 == 40000 and s2 == 44100
    assert w.payslip(40000, 5000) == (35000, 0)
    assert w.payslip(40000, 30000, 15000) == (0, 5000)
    ranks = [int(r["Rank"]) for r in w.load_career()]
    pays = [int(r["MonthlySalaryKES"]) for r in w.load_career()]
    assert ranks == sorted(ranks) and pays == sorted(pays)


def test_park_rule_fine_is_ten_thousand_and_comes_off_pay():
    assert w.PARK_RULE_FINE_KES == 10000
    assert w.payslip(40000, 2 * w.PARK_RULE_FINE_KES) == (20000, 0)   # junior guide, two fines in a month
    assert w.payslip(25000, 3 * w.PARK_RULE_FINE_KES) == (0, 5000)    # spotter: the rest carries over


def test_exam_and_raise_rules():
    assert w.can_sit_exam(30, 3.2, 2, 30, 3.2, 2)
    assert not w.can_sit_exam(29, 4.0, 0, 30, 3.2, 2)
    assert not w.can_sit_exam(40, 4.0, 3, 30, 3.2, 2)
    assert w.raise_earned(3.6, 0) and not w.raise_earned(3.6, 1)


def test_areas_cover_the_grid_exactly_once_and_home_is_open_on_day_one():
    seen = {}
    for a in w.load_areas():
        for cell in w.parse_cells(a["Cells"]):
            assert cell not in seen, f"{cell} in {a['Name']} and {seen.get(cell)}"
            seen[cell] = a["Name"]
    assert len(seen) == 81
    assert seen[(3, 4)] == "TalekCentral"                # the Crossing Day tile
    home = next(a for a in w.load_areas() if a["Name"] == "HomeConservancy")
    assert w.area_open(0, 1, 0.0, int(home["UnlockRank"]), int(home["UnlockDay"]),
                       float(home["UnlockCommunityGoodwill"]))
    border = next(a for a in w.load_areas() if a["Name"] == "BorderCountry")
    assert not w.area_open(2, 400, 1.0, int(border["UnlockRank"]), int(border["UnlockDay"]),
                           float(border["UnlockCommunityGoodwill"]))


def test_cell_lookup():
    s = w.TILE_SIDE_CM
    assert w.cell_from_local_cm(3.5 * s, 4.2 * s) == (3, 4)
    assert w.cell_from_local_cm(-1, 10) is None and w.cell_from_local_cm(9 * s, 0) is None


def test_migration_follows_the_season_and_arrives_from_the_south():
    data = d.load_data()
    mig = data["season"]["Migration"]
    weights = [float(mig[m]) for m in d.MONTHS]
    aug, apr = 228, 105
    assert w.migration_presence(aug, 4, weights) > 0.9
    assert w.migration_presence(apr, 4, weights) < 0.1
    early_july = 185
    assert w.migration_presence(early_july, 7, weights) > w.migration_presence(early_july, 1, weights)


def test_sun_is_plausible_for_the_mara():
    # Near the equator: sunrise/sunset roughly 06:30 / 18:40 EAT in August. Mid-August declination is ~+14 deg, so
    # at 1.46 S the noon sun peaks at ~74.5 deg (90 - 14 - 1.5), in the north.
    el_rise, az_rise = w.sun_position(226, 6.6)
    el_noon, _ = w.sun_position(226, 12.6)
    el_set, az_set = w.sun_position(226, 18.75)
    assert -3 < el_rise < 3 and 60 < az_rise < 90
    assert 72 < el_noon < 77
    assert -4 < el_set < 3 and 270 < az_set < 300
    pitch, yaw = w.sun_light_rotation(0.0, 90.0)        # sun due east: light travels west (-X)
    assert pitch == 0.0 and math.isclose(abs(yaw), 180.0)
