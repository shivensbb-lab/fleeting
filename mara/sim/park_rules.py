"""Reserve rules the guide can break: the evening curfew, off-road driving by zone, and busy sightings.

Sources (read 2026-12-20):
- Maasai Mara National Reserve Management Plan 2023-32 (Narok County, Feb 2023), ch. 4 "Zonation and visitor use":
  * High Use Zone: "Off-road driving prohibited under all circumstances".
  * Low Use Zone: "Off-road driving prohibited except to approach big cats. Maximum 5 vehicles at sighting at one
    time. When vehicles are waiting, maximum 15 minutes at sighting permitted. Minimum viewing distance to big cats:
    25 metres."
  * Mara River Ecological Zone: "a 1.5 km strip either side of the Mara River"; "All off-road driving prohibited".
  * Reserve-wide: "No night game drives".
- maasaimara.ke/entry-fees-rules: tickets run 06:00-18:00; no one may enter after 18:30; everyone must be out, or
  back at their camp inside, by 19:00 (the Mara Triangle has the same rule).
- maratriangle.org/visit/park-rules: with more than five vehicles waiting, viewing is limited to 10 minutes and the
  others wait 100 m back.
Game choices (not in the sources): the 5-vehicle cap, the waiting time and the 25 m cat distance apply in every
reserve zone, not only the Low Use Zone; the conservancy keeps its own rules (doc 07 §7).
"""

# Zones, same order as EMaraReserveZone
NONE, HIGH_USE, LOW_USE = range(3)
ZONES = ("None", "HighUse", "LowUse")

OPEN_MIN = 6 * 60                  # reserve tickets start
LAST_ENTRY_MIN = 18 * 60 + 30      # no one may enter after this
CURFEW_MIN = 19 * 60               # out of the reserve, or back in camp, by this
MARA_RIVER_ZONE_M = 1500.0         # half-width of the Mara River Ecological Zone
BIG_CATS = ("Lion", "Leopard", "Cheetah")
MAX_AT_SIGHTING = 5
WAIT_BACK_M = 100.0                # waiting vehicles stay this far back; closer counts as at the sighting
VIEW_LIMIT_MIN = 15.0              # Narok side (plan)
VIEW_LIMIT_TRIANGLE_MIN = 10.0     # Mara Triangle
MIN_BIG_CAT_M = 25.0

# Breaches, same order as EMaraParkBreach
OK, AFTER_CURFEW, OFF_ROAD, TOO_CLOSE_TO_CAT, SIGHTING_FULL, OVERSTAYED = range(6)
BREACHES = ("None", "AfterCurfew", "OffRoad", "TooCloseToCat", "SightingFull", "Overstayed")


def may_enter_reserve(minute):
    """Gate check: tickets from 06:00, no entry after 18:30."""
    return OPEN_MIN <= minute % 1440 <= LAST_ENTRY_MIN


def after_curfew(minute, in_reserve):
    """Still in the reserve at 19:00 or later (or before 06:00): a breach, and night driving there is banned."""
    m = minute % 1440
    return in_reserve and (m >= CURFEW_MIN or m < OPEN_MIN)


def off_road_allowed(in_reserve, zone, dist_to_mara_river_m, approaching_big_cat):
    """May the vehicle leave the track here? The conservancy and partner land allow it (with their own rules)."""
    if not in_reserve:
        return True
    if dist_to_mara_river_m < MARA_RIVER_ZONE_M:
        return False                   # Mara River Ecological Zone: never
    if zone == LOW_USE:
        return approaching_big_cat     # only to approach lion, leopard or cheetah, then straight back
    return False                       # High Use Zone (and anything unzoned in the reserve)


def sighting_breach(others_at_sighting, others_waiting, minutes_here, dist_to_animal_m, big_cat, in_triangle):
    """Rule check for a vehicle at a reserve sighting. others_at_sighting: other vehicles within WAIT_BACK_M of the
    animal when you are there too. Returns the worst breach (closest first), or OK."""
    if big_cat and dist_to_animal_m < MIN_BIG_CAT_M:
        return TOO_CLOSE_TO_CAT
    if dist_to_animal_m >= WAIT_BACK_M:
        return OK                      # waiting back is always fine
    if others_at_sighting >= MAX_AT_SIGHTING:
        return SIGHTING_FULL           # you made it six: wait 100 m back for a turn
    limit = VIEW_LIMIT_TRIANGLE_MIN if in_triangle else VIEW_LIMIT_MIN
    if others_waiting > 0 and minutes_here > limit:
        return OVERSTAYED
    return OK
