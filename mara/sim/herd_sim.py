"""Herd behaviour for close-up (Full LOD) animals: how each animal steers with its group and reacts to the vehicle and
to people on foot. The reference for MaraHerd.h (checked on shared vectors by make_herd_vectors.py).

Per species it reads DT_SpeciesBehaviour (speeds, reactions; doc 15), DT_Fauna (alert distances) and
DT_SpeciesVisuals (spacing). Everything is a pure function of its inputs, in metres, seconds and degrees, on the
ground plane (x, y); yaw is measured from +x toward +y, as Unreal's yaw is in its X/Y plane. The animation blueprint reads the state and speed to pick gaits and clips.
"""
import csv
import math
import os

DATA_DIR = os.path.join(os.path.dirname(__file__), "..", "data")

# Same order as EMaraAnimalReaction and behaviour_sheets.REACTIONS: later = more severe.
CALM, WATCH, MOVE_OFF, FLEE, MOCK_CHARGE, CHARGE = range(6)
REACTION_INDEX = {"Ignore": CALM, "Watch": WATCH, "MoveOff": MOVE_OFF, "Flee": FLEE, "MockCharge": MOCK_CHARGE,
                  "Charge": CHARGE}

FAST_APPROACH_MPS = 8.0     # a vehicle closing at this speed or more startles animals at 1.5x the distance
WARN_FRACTION = 0.5         # chargers warn (stare, ears out) between half and all of the alert distance
BLUFF_END_FRACTION = 0.25   # a mock charge stops this close, then the animal backs off
ESCALATE_FRACTION = 0.35    # closer than this, watchers move off and movers flee
ARRIVE_M = 0.5              # within this of its spot, a calm animal stops (grazes, rests)
SEPARATION_WEIGHT = 1.5
COHESION_WEIGHT = 0.5


def reaction_state(reaction, dist_m, alert_m, closing_mps=0.0):
    """What an animal does about one threat. reaction: index from REACTION_INDEX (the species' vehicle or foot
    reaction); alert_m: DT_Fauna FlightDistanceVehicle_m or AlertDistanceOnFoot_m; closing_mps > 0 when approaching."""
    eff = alert_m * (1.0 + 0.5 * min(1.0, max(0.0, closing_mps) / FAST_APPROACH_MPS))
    if reaction == CALM or dist_m >= eff:
        return CALM
    if reaction in (MOCK_CHARGE, CHARGE):
        if dist_m >= WARN_FRACTION * eff:
            return WATCH                       # the warning: real animals show it before they charge
        if reaction == MOCK_CHARGE and dist_m < BLUFF_END_FRACTION * eff:
            return MOVE_OFF                    # the bluff is over: it turns away
        return reaction
    if dist_m < ESCALATE_FRACTION * eff and reaction in (WATCH, MOVE_OFF):
        return reaction + 1
    return reaction


def combine(*states):
    return max(states)


def state_speed(state, walk, trot, run, sprint):
    """Target speed (m/s) for a state. Calm speed is the walk; the caller stops calm animals at their spot."""
    if state == WATCH:
        return 0.0
    if state == MOVE_OFF:
        return min(trot, walk * 1.3)
    if state in (FLEE, MOCK_CHARGE):
        return run
    if state == CHARGE:
        return sprint
    return walk


def _norm(x, y):
    d = math.hypot(x, y)
    return (x / d, y / d) if d > 1e-9 else (0.0, 0.0)


def step(px, py, vx, vy, yaw_deg, goal_x, goal_y, neighbours, threat_x, threat_y, state, speeds, spacing_m, dt):
    """One steering step. neighbours: [(x, y), ...] of the rest of the group. Returns (px, py, vx, vy, yaw_deg).
    speeds: (walk, trot, run, sprint). The threat point is the one that set the state (ignored when calm)."""
    walk, trot, run, sprint = speeds
    speed = state_speed(state, walk, trot, run, sprint)
    dx = dy = 0.0
    if state == CALM:
        gx, gy = goal_x - px, goal_y - py
        dist = math.hypot(gx, gy)
        if dist > ARRIVE_M:
            dx, dy = _norm(gx, gy)
            speed = min(speed, dist)           # slow down as it arrives
        else:
            speed = 0.0
    elif state in (MOVE_OFF, FLEE):
        ax, ay = _norm(px - threat_x, py - threat_y)
        if neighbours:
            cx = sum(n[0] for n in neighbours) / len(neighbours)
            cy = sum(n[1] for n in neighbours) / len(neighbours)
            kx, ky = _norm(cx - px, cy - py)
            ax, ay = ax + COHESION_WEIGHT * kx, ay + COHESION_WEIGHT * ky
        dx, dy = _norm(ax, ay)
    elif state in (MOCK_CHARGE, CHARGE):
        dx, dy = _norm(threat_x - px, threat_y - py)
    # Separation: keep the species' spacing from the others (not while charging)
    sx = sy = 0.0
    if state not in (MOCK_CHARGE, CHARGE):
        for nx, ny in neighbours:
            ox, oy = px - nx, py - ny
            d = math.hypot(ox, oy)
            if 1e-6 < d < spacing_m:
                k = (spacing_m - d) / spacing_m
                sx += ox / d * k
                sy += oy / d * k
    want_x = dx * speed + SEPARATION_WEIGHT * sx * max(walk, 0.5)
    want_y = dy * speed + SEPARATION_WEIGHT * sy * max(walk, 0.5)
    # Limited acceleration: bigger for escapes and charges
    a_max = (6.0 if state >= FLEE else 2.0) * dt
    ex, ey = want_x - vx, want_y - vy
    e = math.hypot(ex, ey)
    if e > a_max:
        ex, ey = ex / e * a_max, ey / e * a_max
    vx, vy = vx + ex, vy + ey
    top = max(speed, max(walk, 0.5) * SEPARATION_WEIGHT)
    v = math.hypot(vx, vy)
    if v > top:
        vx, vy = vx / v * top, vy / v * top
    px, py = px + vx * dt, py + vy * dt
    # Facing: where it's going; a watching animal turns to face the threat
    if state == WATCH:
        yaw_deg = math.degrees(math.atan2(threat_y - py, threat_x - px))
    elif math.hypot(vx, vy) > 0.05:
        yaw_deg = math.degrees(math.atan2(vy, vx))
    return px, py, vx, vy, yaw_deg


def gait(speed_mps, walk, trot, run):
    """Which gait the animation blends toward: 0 idle, 1 walk, 2 trot, 3 run/gallop, 4 sprint."""
    if speed_mps < 0.1:
        return 0
    if speed_mps <= (walk + trot) / 2:
        return 1
    if speed_mps <= (trot + run) / 2:
        return 2
    if speed_mps <= run * 1.05:
        return 3
    return 4


def _rows(name):
    with open(os.path.join(DATA_DIR, name), newline="") as f:
        return {r["Name"]: r for r in csv.DictReader(f)}


def species_params(name):
    """Everything the herd code needs for one species, from the data tables."""
    b, fa, v = _rows("DT_SpeciesBehaviour.csv")[name], _rows("DT_Fauna.csv")[name], _rows("DT_SpeciesVisuals.csv")[name]
    return {
        "speeds": (float(b["WalkMps"]), float(b["TrotMps"]), float(b["RunMps"]), float(b["SprintMps"])),
        "vehicle_reaction": REACTION_INDEX[b["VehicleReaction"]],
        "foot_reaction": REACTION_INDEX[b["FootReaction"]],
        "vehicle_alert_m": float(fa["FlightDistanceVehicle_m"]),
        "foot_alert_m": float(fa["AlertDistanceOnFoot_m"]),
        "spacing_m": float(v["SpacingM"]),
        # Perching birds (eagle, roller) don't walk: the herd code leaves them to the flight code, which flies them
        # off when their state is MoveOff or worse
        "walks": float(b["WalkMps"]) > 0,
        "fly_mps": float(b["FlyMps"]),
    }
