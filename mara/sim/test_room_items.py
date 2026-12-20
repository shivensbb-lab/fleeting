"""Room items bought with your salary (doc 14 §2): prices balanced against DT_Career pay (doc 07 §8, doc 12 §4)."""
import csv
import os

import world_sim as w

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "data")
ITEMS = list(csv.DictReader(open(os.path.join(DATA, "DT_RoomItems.csv"))))
CAREER = {r["Name"]: r for r in csv.DictReader(open(os.path.join(DATA, "DT_Career.csv")))}
EFFECTS = {"None": 0.0, "StudySpeed": 0.25, "SleepRecovery": 0.10, "SpottingRange": 0.10, "PhotoQuality": 0.25}
BRANDS = ("canon", "nikon", "sony", "fuji", "leica", "zeiss", "swarovski", "bushnell", "jbl", "bose", "philips")


def kept_per_month(grade):
    return w.spending_money(int(CAREER[grade]["MonthlySalaryKES"]))[1]


def test_spending_money_splits_the_pay():
    home, kept = w.spending_money(25000)
    assert home + kept == 25000 - w.LIVING_COSTS_KES and home % 100 == 0
    assert w.spending_money(25000, family_share_pct=0) == (0, 22000)
    assert w.spending_money(25000, family_share_pct=100) == (22000, 0)
    assert w.spending_money(2000) == (0, 0)             # a month eaten by fines leaves nothing, never negative
    assert w.spending_money(40000)[1] > w.spending_money(25000)[1]


def test_prices_are_whole_hundreds_and_delivered_by_plane():
    for i in ITEMS:
        assert int(i["PriceKES"]) > 0 and int(i["PriceKES"]) % 100 == 0, i["Name"]
        assert 1 <= int(i["DeliveryDays"]) <= 14, i["Name"]    # ordered via the camp manager, no shop to walk to


def test_a_spotter_can_buy_something_in_the_first_month():
    first_month = kept_per_month("Spotter")
    assert sum(1 for i in ITEMS if int(i["PriceKES"]) <= first_month) >= 5


def test_nothing_is_out_of_reach_but_the_best_kit_takes_saving():
    spotter = kept_per_month("Spotter")
    months = {i["Name"]: int(i["PriceKES"]) / spotter for i in ITEMS}
    assert max(months.values()) <= 8, months          # a spotter who saves can buy anything within 8 months
    assert max(months.values()) >= 3, months          # but the camera is a goal, not a given


def test_a_fine_hurts():
    # 10,000 KES is most of a spotter's spare money for the month and more than any study item
    assert w.PARK_RULE_FINE_KES >= 0.5 * kept_per_month("Spotter")
    assert all(int(i["PriceKES"]) < w.PARK_RULE_FINE_KES for i in ITEMS if i["Category"] == "Study")


def test_the_whole_room_takes_about_a_year_as_a_junior_guide():
    total = sum(int(i["PriceKES"]) for i in ITEMS)
    assert 9 * kept_per_month("JuniorGuide") <= total <= 12 * kept_per_month("JuniorGuide")


def test_effects_are_small_and_never_money_or_vehicles():
    totals = {}
    for i in ITEMS:
        assert i["EffectType"] in EFFECTS, i["Name"]
        totals[i["EffectType"]] = totals.get(i["EffectType"], 0.0) + float(i["EffectValue"])
        if i["EffectType"] == "None":
            assert float(i["EffectValue"]) == 0
    for k, v in totals.items():
        assert v <= EFFECTS[k] + 1e-9, (k, v)


def test_requirements_point_at_real_items_and_names_have_no_brands():
    names = {i["Name"] for i in ITEMS}
    for i in ITEMS:
        assert not i["Requires"] or i["Requires"] in names, i["Name"]
        text = (i["DisplayName"] + " " + i["Notes"]).lower()
        assert not any(b in text for b in BRANDS), i["Name"]


def test_midday_nap_window_and_wake_time():
    assert w.can_nap(11 * 60, True) and w.can_nap(15 * 60, True)
    assert not w.can_nap(10 * 60 + 59, True) and not w.can_nap(15 * 60 + 1, True)
    assert not w.can_nap(13 * 60, False)                 # only in your own bed
    assert w.nap_minutes_until_tea(13 * 60) == 135        # 13:00 -> 15:15
    # the nap never ends the day: you wake before the afternoon drive with time to spare
    assert w.NAP_WAKE_MINUTE < 15 * 60 + 30


def test_doc_14_lists_every_item_at_its_price():
    doc = open(os.path.join(DATA, "..", "..", "docs", "mara-reboot", "14-ridge-camp-lodge.md")).read()
    for i in ITEMS:
        assert "| %s | %s |" % (i["DisplayName"], "{:,}".format(int(i["PriceKES"]))) in doc, i["Name"]
