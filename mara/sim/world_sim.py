#!/usr/bin/env python3
"""MARA open-world rules: the reference model for unreal/Source/MaraCore/Public/MaraWorld.h.

Shiv's rules (doc 11/12): money only comes as a monthly salary; areas unlock over time; one vehicle; and the day only
ends when you sleep. Everything here is plain maths so the C++ port can be checked against it on shared vectors
(python mara/sim/make_world_vectors.py, then unreal/Tests/mara_world_test.cpp).

Time convention: a game "day" runs from waking to sleeping. Minutes are counted from 00:00 of the day you woke on,
so staying up past midnight gives minutes above 1440 (01:00 = 1500). The day index only advances when you sleep.
"""
import csv
import math
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

# ---- clock ---------------------------------------------------------------------------------------------------------
WAKE_MINUTE = 5 * 60 + 30          # alarm, 05:30: every day starts at dawn in your room (Shiv, 2026-12-20)
EARLIEST_BED_MINUTE = 20 * 60      # the tent bed is offered from 20:00; before that it's a nap
LATE_MINUTE = 23 * 60              # guide starts yawning; the HUD nags
COLLAPSE_MINUTE = 26 * 60          # 02:00: you fall asleep wherever you are
COLLAPSE_WAKE_MINUTE = 8 * 60      # ...and wake at 08:00, too late for the morning drive
# Shiv: 10 real minutes per game hour (6x real time), whatever you're doing. No fast travel.
DAY_LENGTH_REAL_MINUTES = 24 * 10.0                 # 240 real minutes per 24 h
TIME_SCALE_ALL = 1440.0 / DAY_LENGTH_REAL_MINUTES   # 6 game minutes per real minute
TIME_SCALE = {"drive": TIME_SCALE_ALL, "foot": TIME_SCALE_ALL, "camp": TIME_SCALE_ALL}

# ---- fatigue (0 rested .. 1 exhausted) -----------------------------------------------------------------------------
FATIGUE_PER_HOUR = {"drive": 0.06, "foot": 0.07, "camp": 0.035}
RECOVERY_PER_HOUR = 0.14           # 7 h of sleep clears ~0.98
COLLAPSE_FATIGUE = 1.0


def time_scale(activity, day_length_real_minutes=None):
    """Game minutes per real minute. The day length is a project setting (default 240 real minutes per 24 h)."""
    if day_length_real_minutes is not None:
        return 1440.0 / day_length_real_minutes
    return TIME_SCALE[activity]


def fatigue_after_awake(fatigue, minutes, activity):
    return min(1.0, fatigue + minutes / 60.0 * FATIGUE_PER_HOUR[activity])


def should_collapse(minute, fatigue):
    return minute >= COLLAPSE_MINUTE or fatigue >= COLLAPSE_FATIGUE


def can_go_to_bed(minute, in_bed_place):
    """The day-ending sleep needs a bed (tent, fly-camp) and the evening; earlier it's only a nap."""
    return in_bed_place and minute >= EARLIEST_BED_MINUTE


def sleep(bed_minute, fatigue, collapsed=False):
    """End the day. Returns (wake_minute_next_day, hours_slept, fatigue_after, missed_morning)."""
    wake = COLLAPSE_WAKE_MINUTE if collapsed else WAKE_MINUTE
    hours = max(0.0, (1440 + wake - bed_minute) / 60.0)
    after = max(0.0, fatigue - hours * RECOVERY_PER_HOUR)
    if hours < 5.0:                # short night: some tiredness carries over regardless
        after = max(after, 0.15 * (5.0 - hours))
    return wake, hours, after, collapsed


def nap(fatigue, minutes):
    """Midday rest in the tent: lowers fatigue and uses time, but never ends the day."""
    return max(0.0, fatigue - minutes / 60.0 * RECOVERY_PER_HOUR * 0.8)


# Doc 14 §3 (Shiv, 2026-12-20): midday stays fully playable, or nap in your room and wake for tea. Not a save.
NAP_EARLIEST_MINUTE = 11 * 60
NAP_LATEST_MINUTE = 15 * 60
NAP_WAKE_MINUTE = 15 * 60 + 15


def can_nap(minute, in_bed_place):
    """The midday nap: only in your own bed, 11:00-15:00."""
    return bool(in_bed_place) and NAP_EARLIEST_MINUTE <= minute <= NAP_LATEST_MINUTE


def nap_minutes_until_tea(minute):
    """How long the midday nap lasts: you wake at 15:15 for tea (a radio call or incident can wake you earlier)."""
    return max(0.0, NAP_WAKE_MINUTE - minute)


def spotting_mult(fatigue):
    """How far and how well you spot: tired guides miss things."""
    return 1.0 - 0.45 * fatigue * fatigue


# ---- calendar --------------------------------------------------------------------------------------------------------
DAYS_IN_MONTH = [31, 28, 31, 30, 31, 30, 31, 31, 30, 31, 30, 31]
START_DAY_OF_YEAR = 226            # day 1 of the game = Crossing Day = 14 August (no leap years in the game)


def date_from_day(day_index, start_doy=START_DAY_OF_YEAR):
    """day_index 1 = Crossing Day. Returns (year_offset, month 1..12, day_of_month, day_of_year 1..365)."""
    total = start_doy - 1 + (day_index - 1)
    year, doy0 = divmod(total, 365)
    m = 0
    while doy0 >= DAYS_IN_MONTH[m]:
        doy0 -= DAYS_IN_MONTH[m]
        m += 1
    doy = sum(DAYS_IN_MONTH[:m]) + doy0 + 1
    return year, m + 1, doy0 + 1, doy


def is_payday(day_index, start_doy=START_DAY_OF_YEAR):
    """Salary is paid when you go to sleep on the last day of the month."""
    _, month, dom, _ = date_from_day(day_index, start_doy)
    return dom == DAYS_IN_MONTH[month - 1]


# ---- salary (the only money) ---------------------------------------------------------------------------------------
PARK_RULE_FINE_KES = 10000         # Shiv: 10,000 KES per park-rule breach, taken off the next salary


def monthly_salary(base_kes, yearly_raise_pct, raise_steps, max_steps):
    steps = max(0, min(raise_steps, max_steps))
    # floor(x + 0.5), not round(): matches C++ and avoids Python's round-half-to-even
    return int(math.floor(base_kes * (1 + yearly_raise_pct / 100.0) ** steps / 100.0 + 0.5)) * 100


def payslip(salary_kes, fines_kes, carried_fines_kes=0):
    """Fines come off your pay. Returns (net_pay, fines_carried_to_next_month)."""
    owed = fines_kes + carried_fines_kes
    return max(0, salary_kes - owed), max(0, owed - salary_kes)


# What's left of a payslip (doc 14 §2): the lodge gives you board and lodging, so living costs are small; part of
# the pay goes home to your family (a life-sim thread; the share is your choice). The rest you save or spend.
LIVING_COSTS_KES = 3000            # airtime, toiletries, laundry soap, the odd soda
DEFAULT_FAMILY_SHARE_PCT = 25


def spending_money(net_pay_kes, family_share_pct=DEFAULT_FAMILY_SHARE_PCT, living_kes=LIVING_COSTS_KES):
    """Returns (sent_home_kes, kept_kes). Sent home is rounded down to whole hundreds."""
    after = max(0, int(net_pay_kes) - int(living_kes))
    share = max(0, min(100, int(family_share_pct)))
    home = after * share // 100 // 100 * 100
    return home, after - home


def raise_earned(avg_stars, serious_breaches):
    """At each work anniversary in a grade: a raise step if the year went well."""
    return avg_stars >= 3.5 and serious_breaches == 0


def can_sit_exam(days_in_grade, avg_stars, serious_breaches, req_days, req_stars, req_max_breaches):
    return days_in_grade >= req_days and avg_stars >= req_stars - 1e-9 and serious_breaches <= req_max_breaches


# ---- camp ----
# Ridge Camp sits on the river (Shiv), ~150 m from the channel on the east bank of the river through home cell (5,2),
# in the conservancy 1.6 km north of the reserve boundary (OSM). Moved 2026-12-20 (Shiv: "Move the camp"): the old
# spot was 9 km inside the national reserve, where night drives and off-road driving are banned. ~35.1505 E, 1.3171 S.
CAMP_LOCAL_CM = (3907968.0, 1927164.0)


# ---- areas ------------------------------------------------------------------------------------------------------------
GRID_N = 9
TILE_SIDE_CM = 779878.5            # = WORLD_TILE_SIDE_M * 100 in build_mara_terrain.py


def parse_cells(spec):
    """'4-5/2-3|0-0/1-1' -> set of (col, row)."""
    cells = set()
    for rect in filter(None, spec.split("|")):
        cs, rs = rect.split("/")
        c0, c1 = (int(v) for v in cs.split("-"))
        r0, r1 = (int(v) for v in rs.split("-"))
        cells |= {(c, r) for c in range(c0, c1 + 1) for r in range(r0, r1 + 1)}
    return cells


def cell_from_local_cm(x_cm, y_cm, side_cm=TILE_SIDE_CM, n=GRID_N):
    """Landscape-local position (X east, Y south, origin = top-left of tile x0_y0) -> (col, row), or None off-map."""
    c, r = math.floor(x_cm / side_cm), math.floor(y_cm / side_cm)
    return (c, r) if 0 <= c < n and 0 <= r < n else None


def area_open(rank, day_index, community_goodwill, unlock_rank, unlock_day, unlock_goodwill):
    return rank >= unlock_rank and day_index >= unlock_day and community_goodwill >= unlock_goodwill - 1e-9


def load_areas():
    with open(os.path.join(DATA_DIR, "DT_Areas.csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load_career():
    with open(os.path.join(DATA_DIR, "DT_Career.csv"), newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


# ---- wildlife over days -----------------------------------------------------------------------------------------------
HERO_ROW = 4
ARRIVAL_SHIFT_MONTHS_PER_ROW = 0.2  # herds come up from the south: southern rows see them earlier


def seasonal_weight(weights12, month_pos):
    """Cyclic linear interpolation of 12 monthly weights; month_pos 0..12 (0 = 1 Jan, month centres at i + 0.5)."""
    x = (month_pos - 0.5) % 12.0
    i = int(math.floor(x))
    t = x - i
    return weights12[i] * (1 - t) + weights12[(i + 1) % 12] * t


def migration_presence(day_of_year, row, weights12):
    month_pos = (day_of_year - 0.5) / 365.0 * 12.0
    return max(0.0, min(1.0, seasonal_weight(weights12, month_pos + (row - HERO_ROW) * ARRIVAL_SHIFT_MONTHS_PER_ROW)))


# ---- sun (drives the sky rig's directional light) ------------------------------------------------------------------
LAT_DEG, LON_DEG = -1.46, 35.045    # Crossing Day tile centre
UTC_OFFSET_H = 3.0                  # East Africa Time


def sun_position(day_of_year, clock_hour, lat=LAT_DEG, lon=LON_DEG, utc_offset=UTC_OFFSET_H):
    """Approximate solar (elevation, azimuth) in degrees; azimuth clockwise from north. Good to ~1 degree."""
    b = math.radians(360.0 / 365.0 * (day_of_year - 81))
    decl = math.radians(23.44) * math.sin(b)
    eot_min = 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)
    solar_hour = clock_hour + (4.0 * (lon - 15.0 * utc_offset) + eot_min) / 60.0
    h = math.radians(15.0 * (solar_hour - 12.0))
    phi = math.radians(lat)
    sin_el = math.sin(phi) * math.sin(decl) + math.cos(phi) * math.cos(decl) * math.cos(h)
    el = math.asin(max(-1.0, min(1.0, sin_el)))
    az = math.atan2(math.sin(h), math.cos(h) * math.sin(phi) - math.tan(decl) * math.cos(phi))
    return math.degrees(el), (math.degrees(az) + 180.0) % 360.0


def sun_light_rotation(elevation_deg, azimuth_deg):
    """Unreal DirectionalLight (pitch, yaw) for a Landscape with X east and Y south. The light points away from the
    sun: pitch = -elevation; yaw from the horizontal travel direction (-sin A, +cos A)."""
    a = math.radians(azimuth_deg)
    return -elevation_deg, math.degrees(math.atan2(math.cos(a), -math.sin(a)))
