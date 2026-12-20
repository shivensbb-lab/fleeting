"""How the guide's 4x4 deals with the ground: grip and drag per surface, what 4-low and the diff lock do, how likely
you are to bog down, river fords, and the speed-limit rule. The reference for MaraVehicle.h, checked on shared
vectors (make_vehicle_vectors.py). Chaos Vehicle does the physics; these numbers feed it (friction and drag
multipliers) and the fault roll (StuckMud / StuckSand in DT_VehicleFaults).

Numbers are game values to tune by feel on Shiv's PC; the speed limits are to check against the current park rules.
"""
import math

# Same order as EMaraSurface: (grip, rolling drag, sensible top speed km/h)
SURFACES = [
    ("Murram", 0.85, 1.0, 60.0),          # red gravel road
    ("BlackCottonDry", 0.80, 1.3, 40.0),  # hard and rutted
    ("BlackCottonWet", 0.35, 3.0, 15.0),  # the classic Mara trap
    ("SandLugga", 0.55, 2.2, 25.0),       # a dry sandy riverbed
    ("LongGrass", 0.70, 1.6, 30.0),       # hides holes and stumps
    ("RiverFord", 0.45, 4.0, 7.0),
]
LOOSE = {"BlackCottonWet", "SandLugga", "LongGrass", "RiverFord"}

# Drive modes, same order as EMaraDriveMode
TWO_HIGH, FOUR_HIGH, FOUR_LOW = range(3)
MODE_GRIP_ON_LOOSE = (0.70, 1.00, 1.10)   # 2H spins the rear wheels on loose ground
MODE_STUCK_MULT = (2.5, 1.0, 0.5)         # on loose ground: how much more (or less) likely you are to bog down
DIFF_LOCK_GRIP = 0.15                     # added grip on loose ground (both wheels on an axle turn together)
DIFF_LOCK_STUCK_MULT = 0.6
FOUR_LOW_TOP_KMH = 30.0                   # the low range runs out of gears
DIFF_LOCK_TURN_LIMIT = 0.5                # locked, the steering fights you: at most half lock

FORD_MAX_KMH = 7.0                        # faster than this, the bow wave swamps the air intake
# Reserve management plan visitor rules (as quoted by several park guides, 2026-12-20; the plan PDF itself not yet
# read): 50 km/h on graded roads, 30 km/h on all other roads. Off-road is banned in most of the reserve; in the
# conservancy it's allowed, and 25 km/h there is a game value (slower than any road).
SPEED_LIMIT_KMH = {"Road": 50.0, "Track": 30.0, "OffRoad": 25.0}
SPEED_TOLERANCE_KMH = 5.0
SPEEDING_GRACE_S = 10.0                   # a brief spike isn't a breach; ten seconds over the limit is


def surface(index):
    return SURFACES[index]


def grip(surface_index, mode, diff_lock):
    """Friction multiplier for the tyres (Chaos Vehicle wheel friction)."""
    name, g, _, _ = SURFACES[surface_index]
    if name in LOOSE:
        g *= MODE_GRIP_ON_LOOSE[mode]
        if diff_lock and mode != TWO_HIGH:
            g += DIFF_LOCK_GRIP
    return min(g, 1.0)


def top_speed_kmh(surface_index, mode, vehicle_top_kmh):
    """What the vehicle can sensibly do here (the AI guides and the cruise assist hold to this)."""
    t = min(SURFACES[surface_index][3], vehicle_top_kmh)
    return min(t, FOUR_LOW_TOP_KMH) if mode == FOUR_LOW else t


def stuck_mult(surface_index, mode, diff_lock, speed_kmh):
    """Multiplier on the StuckMud / StuckSand fault chance. Crawling and spinning digs you in; steady momentum
    carries you through; charging in at speed buries the nose."""
    name = SURFACES[surface_index][0]
    if name not in LOOSE:
        return 1.0
    m = MODE_STUCK_MULT[mode]
    if diff_lock and mode != TWO_HIGH:
        m *= DIFF_LOCK_STUCK_MULT
    if speed_kmh < 5.0:
        m *= 1.5
    elif speed_kmh > 25.0:
        m *= 1.0 + (speed_kmh - 25.0) / 25.0
    return m


FORD_OK, FORD_TOO_DEEP, FORD_TOO_FAST = range(3)


def ford_check(depth_mm, wading_depth_mm, speed_kmh):
    if depth_mm > wading_depth_mm:
        return FORD_TOO_DEEP
    if speed_kmh > FORD_MAX_KMH:
        return FORD_TOO_FAST
    return FORD_OK


def speeding_step(timer_s, speed_kmh, limit_kmh, dt):
    """Accumulates time over the limit. Returns (timer, breach): breach is True once, when the timer first passes
    the grace time; the timer resets when you slow down."""
    if speed_kmh <= limit_kmh + SPEED_TOLERANCE_KMH:
        return 0.0, False
    new = timer_s + dt
    return new, timer_s < SPEEDING_GRACE_S <= new


def max_steer(diff_lock):
    return DIFF_LOCK_TURN_LIMIT if diff_lock else 1.0
