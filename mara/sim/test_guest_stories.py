"""Guest requests and lodge incidents (doc 16) checked against the guest types, the species and the behaviour sheets."""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.path.join(HERE, "..", "data")
DOC = os.path.join(HERE, "..", "..", "docs", "mara-reboot", "16-guest-stories.md")


def rows(name):
    return list(csv.DictReader(open(os.path.join(DATA, name))))


REQUESTS = rows("DT_GuestRequests.csv")
INCIDENTS = rows("DT_LodgeIncidents.csv")
GUESTS = {r["Name"]: r for r in rows("DT_GuestArchetypes.csv")}
FAUNA = {r["Name"]: r for r in rows("DT_Fauna.csv")}
BEHAVIOUR = {r["Name"]: r for r in rows("DT_SpeciesBehaviour.csv")}
PLACES = {"Path", "Boardwalk", "HoneymoonTent", "Tent", "MainArea", "Kitchen", "ViewingDeck", "Anywhere"}
SAFE = {"StopAndWait", "Detour", "WaitAtMainArea", "BackToMainArea", "KeepOffSteps", "LetAskariHandle", "GuardFood",
        "StopAndListen", "KeepTogether", "ShooAway"}
UNSAFE = {"WalkPast", "Hurry", "Scatter", "Feed", "Chase", "Approach"}


def pipe(s):
    return [x for x in s.split("|") if x]


def test_requests_name_real_guests_and_species():
    for r in REQUESTS:
        assert pipe(r["AskedBy"]) and set(pipe(r["AskedBy"])) <= set(GUESTS), r["Name"]
        assert set(pipe(r["TargetSpecies"])) <= set(FAUNA), r["Name"]
        assert set(pipe(r["AskedAt"])) <= {"Dinner", "Briefing", "Drive", "Midday"}, r["Name"]
        assert r["Kind"] in ("Sighting", "Experience", "Comfort"), r["Name"]
        if r["Kind"] == "Sighting":
            assert r["TargetSpecies"], r["Name"]


def test_every_guest_type_asks_for_things():
    for g in GUESTS:
        assert sum(g in pipe(r["AskedBy"]) for r in REQUESTS) >= 2, g


def test_breaking_a_promise_costs_more_than_refusing():
    # doc 07 §4: accepting is a promise; breaking it costs more than refusing would have
    for r in REQUESTS:
        kept, refused, broken = (float(r[k]) for k in ("TrustKept", "TrustRefused", "TrustBroken"))
        assert broken < refused <= 0 < kept, r["Name"]


def test_night_drives_are_conservancy_only_and_go_after_night_animals():
    for r in REQUESTS:
        assert (r["ConservancyOnly"] == "true") == (r["Name"] == "NightDrive"), r["Name"]
    night = next(r for r in REQUESTS if r["Name"] == "NightDrive")
    for s in pipe(night["TargetSpecies"]):
        assert FAUNA[s]["Activity"] in ("Nocturnal", "Crepuscular"), s


def test_incidents_are_well_formed():
    for i in INCIDENTS:
        assert i["Species"] in FAUNA and i["Place"] in PLACES, i["Name"]
        lo, hi = int(i["StartHourMin"]), int(i["StartHourMax"])
        assert 0 <= lo <= hi <= 23, i["Name"]
        assert 0 < float(i["BaseChancePerNight"]) <= 1 and float(i["Distance_m"]) > 0, i["Name"]
        assert i["RightResponse"] in SAFE and i["WrongResponse"] in UNSAFE, i["Name"]
        assert 0 <= float(i["Fear"]) <= 1 and 0 <= float(i["Thrill"]) <= 1, i["Name"]


def test_most_incidents_fall_in_the_askari_walk():
    # doc 14 §3: guests are walked to their tents 21:30-22:30, where most incidents happen
    walk = [i for i in INCIDENTS if int(i["StartHourMin"]) <= 22 and int(i["StartHourMax"]) >= 21]
    assert len(walk) >= len(INCIDENTS) // 2


def test_dangerous_animals_close_up_mean_backing_off():
    for i in INCIDENTS:
        b = BEHAVIOUR[i["Species"]]
        close = float(i["Distance_m"]) < float(FAUNA[i["Species"]]["AlertDistanceOnFoot_m"])
        if close and b["FootReaction"] in ("Charge", "MockCharge"):
            assert i["RightResponse"] not in ("StopAndListen", "ShooAway"), i["Name"]
            assert float(i["Fear"]) >= 0.2, i["Name"]


def test_feeding_wildlife_is_always_the_wrong_answer():
    for i in INCIDENTS:
        assert i["RightResponse"] != "Feed"


def test_doc_16_covers_every_request_and_incident():
    doc = open(DOC).read()
    for r in REQUESTS:
        assert r["Line"] in doc, r["Name"]
    for i in INCIDENTS:
        assert i["DisplayName"] in doc, i["Name"]
    for g in GUESTS.values():
        assert g["DisplayName"] in doc, g["Name"]
