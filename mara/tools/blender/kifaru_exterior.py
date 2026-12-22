"""Fine detail on the outside of the Kifaru LX: lamps, grille, bonnet, doors, tub, tail, canvas fittings and tyre
lettering. The body shape itself is in build_kifaru.py. Uses the panel helpers from kifaru_interior.py.

Panels are modelled flat (x = viewer's right, y = up, z = out) and placed with side(), nose() or i.frame() for the tail.
All names and badges are invented for the game.
"""
import math

import numpy as np
from mathutils import Matrix, Vector

k = i = None                                                                 # build_kifaru and kifaru_interior
HORN = [(-0.017, -0.012), (-0.004, -0.013), (0.010, -0.010), (0.014, 0.002), (0.012, 0.017), (0.006, 0.004), (-0.002, -0.002), (-0.006, 0.006), (-0.009, -0.002)]


def side(s, y, z, out=0.0):
    return (Matrix.Translation((s * (k.HALF_W + out), y, z)) @ Matrix.Rotation(math.radians(90 * s), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X"))


def nose(x, y, z, tilt=0.0):
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(90 - tilt), 4, "X")


def flat(x, y, z, slope=0.0, roll=0.0):
    """Lying on a panel that rises towards the back by `slope` radians."""
    return Matrix.Translation((x, y, z)) @ Matrix.Rotation(slope, 4, "X") @ Matrix.Rotation(roll, 4, "Y")


def lamp(r, depth, bulb="bulb", ring="alloy", flutes=True):
    """A real lamp: deep reflector bowl, bulb with its shield, domed fluted glass, clamped ring with screws."""
    bowl = [(r * math.sqrt(t), -depth + depth * t) for t in np.linspace(0.02, 1, 14)]
    i.turned("lamp_body", [(r * 0.45, -depth - 0.012), (r * 0.8, -depth * 0.7), (r * 1.10, -0.010), (r * 1.13, 0.002)], (0, 0, 0), "dark", 40)
    k.loft("bowl", [[Vector((math.cos(t) * q, math.sin(t) * q, z)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)] for q, z in bowl], "chrome", cap=False)
    i.turned("bulb", [(0.006, -depth), (0.009, -depth * 0.7), (0.009, -depth * 0.45), (0.0, -depth * 0.36)], (0, 0, 0), bulb, 18)
    i.turned("bulb_cap", [(0.012, -depth * 0.40), (0.012, -depth * 0.30), (0.0, -depth * 0.26)], (0, 0, 0), "chrome", 20)
    i.turned("lamp_glass", [(r, 0.001), (r * 0.8, 0.006), (r * 0.45, 0.0095), (0.0, 0.0105)], (0, 0, 0), "glass", 40)
    if flutes:
        n = 9
        for a in range(n):
            x = (a - (n - 1) / 2) * r * 0.2
            h = math.sqrt(max(r * r * 0.86 - x * x, 0))
            k.box("flute", (x, 0, 0.0045 - 0.004 * (x / r) ** 2 + 0.003), (r * 0.045, h * 1.8, 0.002), "glass", 0.0006, segments=1)
    i.turned("lamp_ring", [(r * 1.13, -0.004), (r * 1.14, 0.005), (r * 1.07, 0.0085), (r * 0.985, 0.0055), (r * 0.98, 0.0)], (0, 0, 0), ring, 56)
    i.screws([(math.cos(a) * r * 1.075, math.sin(a) * r * 1.075, 0.0078) for a in np.linspace(math.pi / 2, math.pi * 2.5, 4, endpoint=False)], 0.0030)


def signal(r, mat):
    """Small round signal lamp with a ribbed lens."""
    i.turned("sig_ring", [(r * 1.20, -0.006), (r * 1.20, 0.006), (r * 1.12, 0.009), (r * 1.0, 0.006)], (0, 0, 0), "dark", 40)
    prof = [(r * (1 - q), 0.006 + 0.006 * math.sqrt(q) + (0.0012 if j % 2 else 0)) for j, q in enumerate(np.linspace(0, 0.92, 17))]
    i.turned("sig_lens", prof + [(0.0, 0.0125)], (0, 0, 0), mat, 36)


def front():
    k.part("Body")
    N = -2.36
    for s, _ in k.SIDES:
        # Lamp band: recessed tray, two round headlamps, amber signal, all behind a bolted frame
        k.box("lamp_tray", (s * 0.695, N + 0.032, 0.955), (0.40, 0.008, 0.170), "dark", 0.002)
        ring = lambda w, h, z: [Vector((s * 0.695 + x * w, N + 0.004 - z, 0.955 + y * h)) for x, y in ((-.5, -.36), (-.46, -.5), (.46, -.5), (.5, -.36), (.5, .36), (.46, .5), (-.46, .5), (-.5, .36))]
        k.loft("lamp_frame", [ring(0.405, 0.172, -0.035), ring(0.405, 0.172, 0.010), ring(0.378, 0.146, 0.010), ring(0.374, 0.142, -0.030)], "dark", 0.0035, cap=False)
        for x in (0.578, 0.712):
            with i.placed(nose(s * x, N - 0.004, 0.957)):
                lamp(0.0535, 0.036)
        with i.placed(nose(s * 0.828, N - 0.004, 0.982)):
            signal(0.030, "amber")
        with i.placed(nose(s * 0.828, N - 0.004, 0.921)):
            signal(0.022, "white")
        with i.placed(nose(s * 0.695, N - 0.006, 0.955)):
            i.screws([(a * 0.193, b * 0.050, 0.0) for a in (1, -1) for b in (1, -1)], 0.0045)
        # spot lamps on the bar: bowl, glass and a stone guard
        with i.placed(nose(s * 0.20, -2.598, 1.15)):
            lamp(0.071, 0.050, ring="dark")
            i.boxes("stone_guard", [((0, d, 0.018), (2 * math.sqrt(0.074 ** 2 - d * d), 0.0028, 0.0028), 0) for d in (-0.045, -0.015, 0.015, 0.045)]
                    + [((d, 0, 0.0205), (0.0028, 2 * math.sqrt(0.074 ** 2 - d * d), 0.0028), 0) for d in (-0.03, 0.03)], "dark")
        k.tube("spot_yoke", [(s * 0.20 - 0.088, -2.56, 1.15), (s * 0.20 - 0.088, -2.56, 1.08), (s * 0.20 + 0.088, -2.56, 1.08), (s * 0.20 + 0.088, -2.56, 1.15)], 0.007, "dark", 12, corner=0.03)
        for d in (-0.088, 0.088):
            k.rod("yoke_nut", (s * 0.20 + d - 0.006, -2.56, 1.15), (s * 0.20 + d + 0.006, -2.56, 1.15), 0.012, "steel", 6, 0.001)
    # Grille: wire mesh behind the slats, horn badge in the middle
    with i.placed(nose(0, N + 0.040, 0.898)):
        i.boxes("mesh", [((x, 0, 0), (0.0022, 0.28, 0.0022), 0) for x in np.arange(-0.49, 0.495, 0.014)]
                + [((0, y, 0.002), (0.99, 0.0022, 0.0022), 0) for y in np.arange(-0.135, 0.14, 0.014)], "steel")
    with i.placed(nose(0, N - 0.024, 0.893)):
        i.turned("badge_base", [(0.050, -0.012), (0.050, 0.002), (0.046, 0.005), (0.043, 0.003)], (0, 0, 0), "alloy", 48)
        i.turned("badge_face", [(0.0435, 0.0), (0.0435, 0.0032)], (0, 0, 0), "dark", 40)
        k.loft("horn", [[Vector((x * 1.75, y * 1.75, z)) for x, y in HORN] for z in (0.002, 0.0075)], "alloy", 0.0008)
    # Bonnet: louvres each side of the spine, hinges, washer jets, rubber hold-downs
    slope = 0.105 / 1.42
    top = lambda y: 1.115 + 0.105 * (y + 2.35) / 1.40
    for s, _ in k.SIDES:
        roll = s * 0.022 / 0.34
        for n in range(9):
            y = -1.62 + n * 0.036
            with i.placed(flat(s * 0.47, y, top(y) + 0.0125, slope, roll)):
                k.box("louvre_slot", (0, 0.004, 0.0005), (0.170, 0.014, 0.002), "ink", 0.0005)
                k.box("louvre", (0, -0.006, 0.0045), (0.182, 0.024, 0.0035), "paint", 0.0015, (0.30, 0, 0))
        for y in (-2.12, -1.22):
            with i.placed(flat(s * 0.665, y, top(y) + 0.004, slope)):
                k.box("hold_base", (s * 0.028, 0, 0.014), (0.040, 0.050, 0.007), "alloy", 0.002)
                k.box("hold_hook", (-s * 0.034, 0, 0.006), (0.030, 0.040, 0.008), "alloy", 0.002)
                k.tube("hold_strap", [(s * 0.030, 0, 0.024), (0, 0, 0.026), (-s * 0.036, 0, 0.014)], 0.0085, "rubber", 14, corner=0.012)
                k.box("hold_tee", (-s * 0.040, 0, 0.017), (0.011, 0.052, 0.012), "rubber", 0.004)
                i.screws([(s * 0.036, d, 0.0175) for d in (-0.016, 0.016)], 0.0036)
        with i.placed(flat(s * 0.30, -1.04, top(-1.04) + 0.023, slope)):
            i.turned("jet", [(0.011, 0), (0.011, 0.004), (0.006, 0.010), (0.0, 0.011)], (0, 0, 0), "plastic", 20)
        with i.placed(flat(s * 0.46, -0.985, top(-0.985) + 0.010, slope)):
            k.box("hinge_leaf", (0, 0, 0.003), (0.075, 0.105, 0.006), "dark", 0.002)
            k.rod("hinge_pin", (-0.040, 0.050, 0.008), (0.040, 0.050, 0.008), 0.0075, "dark", 16, 0.001)
            k.bolts([(a * 0.022, b, 0.006) for a in (1, -1) for b in (-0.034, 0.012)], (0, 0, 1), 0.006)
        # chequer plate on the wing tops
        a = math.atan(0.07 / 1.34)
        with i.placed(flat(s * 0.785, -1.585, 1.1758, a)):
            k.box("tread_plate", (0, 0, 0.0012), (0.228, 1.24, 0.0032), "alloy", 0.001)
            i.boxes("diamonds", [((x, y, 0.0034), (0.019, 0.0042, 0.0014), math.radians(45 if (r + c) % 2 else -45))
                                 for r, y in enumerate(np.arange(-0.60, 0.605, 0.0205)) for c, x in enumerate(np.arange(-0.098, 0.1, 0.0205))], "alloy")
            k.bolts([(x, y, 0.0028) for x in (-0.103, 0.103) for y in np.linspace(-0.60, 0.60, 6)], (0, 0, 1), 0.0062)
    # VHF whip on the left wing: spring base and a thin rod
    base = Vector((0.875, -1.00, 1.207))
    i.turned("whip_base", [(0.020, 0), (0.020, 0.008), (0.013, 0.014), (0.010, 0.030)], base, "dark", 28)
    k.tube("whip_spring", [base + Vector((math.cos(t * 2 * math.pi) * 0.0085, math.sin(t * 2 * math.pi) * 0.0085, 0.030 + t * 0.0062)) for t in np.linspace(0, 9, 150)], 0.0024, "steel", 8)
    k.tube("whip", [base + Vector((0, 0, 0.084)), base + Vector((0.004, 0.03, 0.55)), base + Vector((0.012, 0.11, 1.20))], 0.0023, "ink", 8, corner=0.3)
    i.turned("whip_tip", [(0.0, 0), (0.005, 0.004), (0.005, 0.008), (0.0, 0.012)], base + Vector((0.012, 0.11, 1.195)), "ink", 12)
    k.part("Bumper")
    for s, _ in k.SIDES:
        with i.placed(nose(s * 0.40, -2.578, 0.93)):
            k.box("bar_clamp", (0, 0, 0), (0.066, 0.030, 0.010), "steel", 0.003)
        k.bolts([(s * x, -2.561, z) for x in (0.27, 0.66) for z in (0.60, 0.70)], (0, -1, 0), 0.011)
        with i.placed(nose(s * 0.196, -2.580, 0.555)):
            i.screws([(0, 0, 0.001)], 0.0055)


def letter(c, size, deep, mat):
    o = i.text(c, 0, 0, 0, size, mat)
    o.scale = (1, 1, deep / 0.0006)
    return o


def crest(size):
    """Printed door crest: horn in a ring over the camp's name."""
    q = size / 0.15
    ring = [[Vector((math.cos(t) * d * q, 0.022 * q + math.sin(t) * d * q, 0.0005)) for t in np.linspace(0, 2 * math.pi, 64, endpoint=False)] for d in (0.050, 0.0462)]
    k.loft("crest_ring", ring, "ink", cap=False)
    k.loft("crest_horn", [[Vector((x * 1.75 * q, 0.022 * q + y * 1.75 * q, z)) for x, y in HORN] for z in (0.0002, 0.0007)], "ink")
    i.text("RIDGE CAMP", 0, -0.045 * q, 0.0006, 0.026 * q, "ink")
    i.text("MAASAI MARA", 0, -0.067 * q, 0.0006, 0.0125 * q, "ink")


def body_side():
    for s, n in k.SIDES:
        k.part("Door_" + n)
        with i.placed(side(s, -0.44, 0.905, -0.0018)):
            crest(0.17)
        with i.placed(side(s, 0.185, 0.925, -0.002)):                         # paddle handle in a pressed cup, key lock
            f = -s                                                            # towards the front of the car
            k.box("cup_rim", (0, 0, 0.002), (0.186, 0.070, 0.005), "dark", 0.004, segments=3)
            k.box("cup", (0, 0, 0.0036), (0.166, 0.052, 0.003), "ink", 0.002)
            k.box("paddle", (f * 0.010, 0.006, 0.012), (0.120, 0.022, 0.011), "alloy", 0.005, segments=3)
            k.box("paddle_root", (f * 0.066, 0.006, 0.008), (0.020, 0.026, 0.012), "alloy", 0.003)
            i.turned("lock", [(0.0095, 0.003), (0.0095, 0.0075), (0.0080, 0.0085), (0.0, 0.0085)], (-f * 0.066, -0.008, 0), "steel", 26)
            k.box("keyway", (-f * 0.066, -0.008, 0.0087), (0.0016, 0.0085, 0.0008), "ink", 0)
        for z in (0.82, 1.06):                                                # strap hinges
            with i.placed(side(s, -0.852, z, -0.002)):
                k.box("strap", (0, 0, 0.004), (0.098, 0.034, 0.007), "dark", 0.0028)
                k.bolts([(a, 0, 0.007) for a in (-0.030, 0.0, 0.030)], (0, 0, 1), 0.0065)
        k.part("Body")
        with i.placed(side(s, -1.00, 1.095)):                                 # wing vent
            k.box("vent_frame", (0, 0, 0.002), (0.128, 0.094, 0.006), "dark", 0.004, segments=3)
            k.box("vent_deep", (0, 0, 0.0045), (0.108, 0.074, 0.002), "ink", 0.0008)
            for y in np.arange(-0.028, 0.03, 0.014):
                k.box("vent_fin", (0, y, 0.0075), (0.106, 0.0095, 0.0028), "dark", 0.001, (math.radians(35), 0, 0))
        with i.placed(side(s, -0.985, 1.005)):
            k.box("repeater_base", (0, 0, 0.002), (0.074, 0.030, 0.006), "dark", 0.004, segments=3)
            k.box("repeater", (0, 0, 0.007), (0.062, 0.020, 0.010), "amber", 0.0045, segments=3)
        # step hole up to the rows: a lined pocket with a tread bar
        with i.placed(side(s, 0.64, 0.865)):
            pts = lambda w, h, z: [Vector((math.copysign(abs(math.cos(t)) ** 0.35, math.cos(t)) * w, math.copysign(abs(math.sin(t)) ** 0.35, math.sin(t)) * h, z)) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)]
            k.loft("hole_rim", [pts(0.128, 0.070, 0.000), pts(0.128, 0.070, 0.006), pts(0.116, 0.058, 0.008), pts(0.112, 0.054, 0.0025)], "alloy", cap=False)
            k.loft("hole", [pts(0.114, 0.056, 0.0008), pts(0.114, 0.056, 0.0024)], "ink")
            k.box("tread_bar", (0, -0.040, 0.007), (0.196, 0.016, 0.010), "alloy", 0.003)
            i.boxes("tread_teeth", [((x, -0.040, 0.0128), (0.004, 0.014, 0.002), 0) for x in np.arange(-0.088, 0.09, 0.011)], "alloy")
        # rivet lines, side marker, entry handle on the post
        run = [(y, 1.335 + (y - 0.49) * 0.0273) for y in np.arange(0.56, 2.60, 0.075)] + [(y, 0.632) for y in np.arange(0.42, 1.02, 0.075)] + [(2.635, z) for z in np.arange(0.80, 1.36, 0.075)]
        dome = [(0.0058, 0.0), (0.0052, 0.0018), (0.0030, 0.0032), (0.0, 0.0036)]
        v, f, m = [], [], 10
        for y, z in run:
            b = len(v)
            for r, d in dome[:3]:
                v += [(s * (k.HALF_W + d), y + math.cos(t) * r, z + math.sin(t) * r) for t in np.linspace(0, 2 * math.pi, m, endpoint=False)]
            v.append((s * (k.HALF_W + dome[3][1]), y, z))
            f += [(b + a * m + j, b + a * m + (j + 1) % m, b + (a + 1) * m + (j + 1) % m, b + (a + 1) * m + j) for a in (0, 1) for j in range(m)]
            f += [(b + 2 * m + j, b + 2 * m + (j + 1) % m, b + 3 * m) for j in range(m)]
        k.finish(k.from_data("rivets", v, f), "paint")
        with i.placed(side(s, 2.50, 0.90)):
            k.box("marker_base", (0, 0, 0.002), (0.078, 0.032, 0.005), "dark", 0.004, segments=3)
            k.box("marker", (0, 0, 0.0055), (0.066, 0.021, 0.006), "red", 0.003, segments=3)
        k.tube("entry_handle", [(s * 0.866, 0.36, 1.50), (s * 0.912, 0.36, 1.52), (s * 0.905, 0.36, 1.80), (s * 0.856, 0.36, 1.82)], 0.0125, "leather", 16, corner=0.035)
    with i.placed(side(1, 2.49, 1.13)):                                       # fuel cap, left side, with the word diesel
        i.turned("fuel_rim", [(0.062, 0), (0.062, 0.005), (0.056, 0.008), (0.050, 0.003)], (0, 0, 0), "alloy", 48)
        i.turned("fuel_cap", [(0.050, 0.002), (0.049, 0.014), (0.043, 0.018), (0.0, 0.019)], (0, 0, 0), "dark", 44)
        k.box("fuel_grip", (0, 0, 0.023), (0.074, 0.018, 0.012), "dark", 0.005, segments=3)
        i.turned("fuel_lock", [(0.0075, 0.028), (0.0075, 0.031), (0.0, 0.031)], (0, 0, 0), "steel", 20)
        i.text("DIESEL", 0, -0.077, 0.0006, 0.018, "ink")


def tail():
    k.part("Body")
    R = k.REAR
    for s, _ in k.SIDES:
        k.box("tail_plate", (s * 0.83, R + 0.010, 1.055), (0.112, 0.022, 0.345), "dark", 0.008, segments=3)
        for z, m in ((1.165, "red"), (1.075, "amber"), (0.985, "red"), (0.915, "white")):
            with i.placed(i.frame((s * 0.83, R + 0.021, z))):
                signal(0.034 if m != "white" else 0.024, m)
        with i.placed(i.frame((s * 0.72, R, 1.345))):                         # over-centre tailgate latches
            k.box("gate_latch", (0, 0, 0.004), (0.046, 0.085, 0.008), "alloy", 0.003)
            k.box("gate_lever", (0, -0.006, 0.013), (0.024, 0.066, 0.008), "alloy", 0.003, (math.radians(5), 0, 0))
            i.screws([(a * 0.015, b, 0.008) for a in (1, -1) for b in (-0.035, 0.035)], 0.0036)
        with i.placed(i.frame((s * 0.62, R, 0.755))):
            k.box("gate_hinge", (0, 0, 0.004), (0.095, 0.045, 0.008), "dark", 0.003)
            k.bolts([(a, 0, 0.008) for a in (-0.032, 0.032)], (0, 0, 1), 0.007)
        with i.placed(i.frame((s * 0.70, R + 0.115, 0.62))):
            k.box("reflector", (0, 0, 0.002), (0.090, 0.034, 0.006), "red", 0.003)
        with i.placed(i.frame((s * 0.80, k.AXLE_R + 0.607, 0.40))):
            i.text("KIFARU", 0, 0, 0.001, 0.042, "white")
    with i.placed(i.frame((-0.64, R, 1.255))):
        letter("LX", 0.070, 0.005, "alloy")
    # spare wheel carrier: four arms to a hub plate with three nuts
    c = Vector((-0.12, R + 0.03, 1.12))
    for a in (45, 135, 225, 315):
        e = c + Vector((math.cos(math.radians(a)) * 0.40, -0.012, math.sin(math.radians(a)) * 0.29))
        k.tube("carrier", [c, c.lerp(e, 0.6), e], 0.015, "dark", 14)
        k.box("carrier_foot", e, (0.055, 0.012, 0.055), "dark", 0.003)
    # tow hitch and socket under the bumper
    k.box("hitch_box", (0.30, R + 0.08, 0.515), (0.075, 0.13, 0.065), "dark", 0.006)
    k.box("hitch_tongue", (0.30, R + 0.165, 0.515), (0.050, 0.09, 0.022), "steel", 0.004)
    i.turned("hitch_ball", [(0.013, 0), (0.013, 0.020), (0.021, 0.028), (0.0252, 0.043), (0.021, 0.058), (0.010, 0.066), (0.0, 0.067)], (0.30, R + 0.185, 0.526), "alloy", 32)
    with i.placed(i.frame((0.44, R + 0.116, 0.62))):
        i.turned("trailer_socket", [(0.030, 0), (0.030, 0.016), (0.025, 0.020), (0.0, 0.020)], (0, 0, 0), "plastic", 32)
        k.box("socket_flap", (0, 0.004, 0.022), (0.050, 0.044, 0.005), "plastic", 0.002)
    for x in (0.42, 0.63):                                                    # jerrycan spouts
        i.turned("can_cap", [(0.021, 0.225), (0.021, 0.246), (0.017, 0.252), (0.0, 0.252)], (x + 0.0, R + 0.172, 0.99), "dark", 28)
        k.box("can_clip", (x, R + 0.172, 0.99 + 0.257), (0.012, 0.050, 0.006), "steel", 0.002)


def canvas():
    """Brass eyelets round the roof's skirt with cord down to the rail."""
    k.part("RoofCanvas")
    for s, _ in k.SIDES:
        for y in np.arange(-0.52, 2.75, 0.163):
            x, z = 0.9135 + 0.0075 * math.sin(11 * y), k.ROOF - 0.128 + 0.006 * math.sin(8 * y)
            with i.placed(side(s, y, z, x - k.HALF_W + 0.0012)):
                i.turned("eyelet", [(0.0098, 0), (0.0085, 0.0022), (0.0056, 0.0016), (0.0050, 0.0002)], (0, 0, 0), "brass", 22)
                i.turned("eye", [(0.0050, 0.0), (0.0050, 0.0005)], (0, 0, 0), "ink", 14)
            k.tube("cord", [(s * (x + 0.004), y, z), (s * (x + 0.006), y + 0.010, z - 0.022), (s * (x - 0.02), y + 0.012, z - 0.034), (s * 0.862, y + 0.006, z + 0.045)], 0.0021, "rope", 8, corner=0.01)


def tyres():
    """Raised sidewall lettering, our own tyre name, on both arcs of every wheel."""
    wheels = [(k.PIVOTS["Wheel_" + n], sd, "Wheel_" + n) for n, sd in (("FL", 1), ("RL", 1), ("FR", -1), ("RR", -1))]
    turns = [(Matrix.Translation(c) @ Matrix.Rotation(0 if sd > 0 else math.pi, 4, "Z"), n) for c, sd, n in wheels]
    turns.append((Matrix.Translation((-0.12, k.REAR + 0.17, 1.12)) @ Matrix.Rotation(math.radians(90), 4, "Z"), "Body"))
    for m, name in turns:
        k.part(name)
        with i.placed(m @ Matrix.Translation((0.1425, 0, 0)) @ Matrix.Rotation(math.radians(90), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X")):
            for word, mid, size, gap in (("MURRAM M/T", 0.0, 0.036, 0.100), ("265/75 R16", math.pi, 0.026, 0.074)):
                for j, c in enumerate(word):
                    if c != " ":
                        a = mid + (j - (len(word) - 1) / 2) * gap
                        o = i.text(c, math.sin(a) * 0.309, math.cos(a) * 0.309, 0.0012, size, "rubber_mark", spin=-a)
                        o.scale = (1, 1, 5)


def build(module, interior):
    global k, i
    k, i = module, interior
    k.M.update(bulb=i.lit("Bulb", (1.0, 0.86, 0.66), 1.2), brass=k.plain("Brass", (0.52, 0.34, 0.12), 0.32, 1.0),
               rope=k.plain("Cord", (0.42, 0.36, 0.25), 0.9), rubber_mark=k.dusty("TyreMark", (0.055, 0.050, 0.044), 0.75, dust=0.25, dust_top=1.3))
    front(), body_side(), tail(), canvas(), tyres()
