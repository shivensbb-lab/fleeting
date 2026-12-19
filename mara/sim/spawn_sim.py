"""
MARA - turning resident groups into animals around the player (reference model for the spawner).

A group from territory_sim (centre, state, size) becomes members placed round the centre, deterministically from
(seed, group, day, member), so an animal is in the same spot every time you come back. Each member gets a level of
detail by distance: Full (skeletal actor) close up, Mid (instanced vertex-animated mesh) further out, None beyond.
Promotion and demotion have a 10% gap so animals don't flicker at the boundary, and Full has a budget: the nearest
members get it first.

The C++ port is unreal/Source/MaraCore/Public/MaraSpawn.h (vectors: make_spawn_vectors.py).
"""
import math

import territory_sim as t

SALT_MEMBER, SALT_HEADING = 30, 31
REST_SPREAD = 0.6      # resting groups lie closer together
KILL_SPREAD = 0.4      # ...and closer still round a carcass
FULL_M, MID_M = 300.0, 2000.0
HYSTERESIS = 0.1
FULL_BUDGET = 60
LOD_NONE, LOD_MID, LOD_FULL = 0, 1, 2


def group_spread_m(spacing_m, size, state):
    k = {"resting": REST_SPREAD, "on_kill": KILL_SPREAD}.get(state, 1.0)
    return spacing_m * math.sqrt(size) * k


def member_offsets(seed, gid, day, size, spacing_m, state):
    """[(dx_m, dy_m, heading_deg)] for each member; member 0 is the anchor near the centre."""
    spread = group_spread_m(spacing_m, size, state)
    out = []
    for i in range(size):
        r = spread * math.sqrt(t.hash01(seed, gid, day, SALT_MEMBER, 2 * i))
        a = 2.0 * math.pi * t.hash01(seed, gid, day, SALT_MEMBER, 2 * i + 1)
        h = 360.0 * t.hash01(seed, gid, day, SALT_HEADING, i)
        out.append((r * math.cos(a), r * math.sin(a), h))
    return out


def lod_for(dist_m, prev, full_m=FULL_M, mid_m=MID_M, hyst=HYSTERESIS):
    """Distance -> LOD with a gap: a member keeps its tier until it's 10% past the boundary."""
    full_out = full_m * (1 + hyst) if prev == LOD_FULL else full_m
    mid_out = mid_m * (1 + hyst) if prev >= LOD_MID else mid_m
    if dist_m < full_out:
        return LOD_FULL
    if dist_m < mid_out:
        return LOD_MID
    return LOD_NONE


def assign_lods(members, budget=FULL_BUDGET):
    """members: [(key, dist_m, prev_lod)] -> {key: lod}. Full goes to the nearest, up to the budget."""
    out = {}
    used = 0
    for key, dist, prev in sorted(members, key=lambda m: (m[1], m[0])):
        lod = lod_for(dist, prev)
        if lod == LOD_FULL:
            if used < budget:
                used += 1
            else:
                lod = LOD_MID
        out[key] = lod
    return out
