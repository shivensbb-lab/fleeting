"""The inside of the Kifaru LX: dash, instruments, steering wheel, tunnel, seats, doors, floors and guest fittings.

build_kifaru.py calls `build(k)` with itself as `k`, for its shape helpers and dimensions. Panels that face the driver
are modelled flat in their own frame (x = viewer's right, y = up the panel, z = out towards the viewer) and then put in
place with `placed`. Lettering is our own; no real maker's names, radio brands or symbols.
"""
import math

import bpy
import numpy as np
from mathutils import Matrix, Vector

k = None                                                                     # the build_kifaru module


def frame(centre, tilt=0.0, turn=0.0):
    """A panel facing backwards (+Y), leaned back by tilt degrees."""
    return (Matrix.Translation(centre) @ Matrix.Rotation(math.pi + math.radians(turn), 4, "Z")
            @ Matrix.Rotation(math.radians(90 - tilt), 4, "X"))


class placed:
    """Everything made inside the `with` moves by the matrix."""

    def __init__(self, matrix):
        self.m = matrix

    def __enter__(self):
        self.at = {n: len(v) for n, v in k.PARTS.items()}

    def __exit__(self, *_):
        for n, objs in k.PARTS.items():
            for o in objs[self.at.get(n, 0):]:
                o.matrix_basis = self.m @ o.matrix_basis


def text(body, x, y, z, size, mat="white", align="CENTER", spin=0.0):
    """Raised lettering lying flat in the panel."""
    cu = bpy.data.curves.new("t", "FONT")
    cu.body, cu.size, cu.align_x, cu.align_y, cu.extrude, cu.resolution_u = body, size, align, "CENTER", 0.0003, 2
    tmp = bpy.data.objects.new("t", cu)
    bpy.context.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp)
    bpy.data.objects.remove(tmp)
    o = bpy.data.objects.new("label", me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = (x, y, z), (0, 0, spin)
    return k.finish(o, mat, smooth=False)


def turned(name, profile, at, mat, sides=32, bevel=0.0):
    """Spin [(radius, z), ...] about the panel's outward axis."""
    a = Vector(at)
    secs = [[a + Vector((math.cos(t) * r, math.sin(t) * r, z)) for t in np.linspace(0, 2 * math.pi, sides, endpoint=False)]
            for r, z in profile]
    return k.loft(name, secs, mat, bevel)


def boxes(name, items, mat):
    """Many little plain boxes as one mesh: [(centre, size, spin about z), ...]."""
    v, f = [], []
    for c, s, a in items:
        n, ca, sa = len(v), math.cos(a), math.sin(a)
        for x in (-.5, .5):
            for y in (-.5, .5):
                for z in (-.5, .5):
                    px, py = x * s[0], y * s[1]
                    v.append((c[0] + px * ca - py * sa, c[1] + px * sa + py * ca, c[2] + z * s[2]))
        f += [tuple(n + i for i in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
    return k.finish(k.from_data(name, v, f), mat, smooth=False)


def stitches(points, mat="thread", step=0.0085, length=0.0055, r=0.0008):
    """A row of thread along a line: short raised dashes."""
    p = np.array([tuple(q) for q in points], float)
    d = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(p, axis=0), axis=1))])
    at = lambda s: np.array([np.interp(s, d, p[:, i]) for i in range(3)])
    v, f = [], []
    for s in np.arange(step / 2, d[-1] - length, step):
        a, b = at(s), at(s + length)
        t = (b - a) / max(np.linalg.norm(b - a), 1e-9)
        u = np.cross(t, (0.3, 0.2, 0.93))
        u /= np.linalg.norm(u)
        w = np.cross(t, u)
        n = len(v)
        for c, g in ((a, 0.5), ((a + b) / 2, 1.0), (b, 0.5)):
            v += [tuple(c + r * g * (math.cos(q) * u + math.sin(q) * w)) for q in (0.78, 2.36, 3.93, 5.5)]
        f += [(n + j * 4 + i, n + j * 4 + (i + 1) % 4, n + j * 4 + 4 + (i + 1) % 4, n + j * 4 + 4 + i) for j in (0, 1) for i in range(4)]
        f += [(n, n + 1, n + 2, n + 3), (n + 8, n + 9, n + 10, n + 11)]
    return k.finish(k.from_data("stitches", v, f), mat)


def ribbon(points, wide, thick, mat, across=(1, 0, 0)):
    """Flat webbing along a path."""
    pts, secs = [Vector(p) for p in points], []
    for i, p in enumerate(pts):
        t = (pts[min(i + 1, len(pts) - 1)] - pts[max(i - 1, 0)]).normalized()
        x = Vector(across)
        x = (x - t * x.dot(t)).normalized()
        n = t.cross(x) * thick / 2
        x = x * wide / 2
        secs.append([p - x - n, p + x - n, p + x + n, p - x + n])
    return k.loft("webbing", secs, mat)


def screws(points, r=0.0048):
    """Cross-head screws, facing out of the panel."""
    for x, y, z in points:
        turned("screw", [(r, 0), (r, 0.0008), (r * 0.7, 0.0017)], (x, y, z), "steel", 14)
        boxes("slot", [((x, y, z + 0.0016), (r * 1.1, r * 0.22, 0.0005), a) for a in (0.4, 0.4 + math.pi / 2)], "ink")


def surface(size, puff, u, w):
    """Height of a cushion's top (its side, without channels) at u, w in -1..1."""
    edge = (1 - abs(u) ** 6) * (1 - abs(w) ** 6)
    return size[2] / 2 * (0.25 + 0.75 * edge ** 0.4) + puff * edge * (1 - 0.45 * (u * u + w * w))


def padded(name, at, size, mat, puff, seams=(), **kw):
    """Upholstery with rows of stitching: seams are lines at u = constant ('u', value) or w = constant ('w', value)."""
    k.cushion(name, at, size, mat, puff, **kw)
    a = Vector(at)
    for axis, c in seams:
        line = []
        for t in np.linspace(-0.9, 0.9, 40):
            u, w = (c, t) if axis == "u" else (t, c)
            line.append(a + Vector((u * size[0] / 2, w * size[1] / 2, surface(size, puff, u, w) + 0.0006)))
        stitches(line)


# ----------------------------------------------------------------------------------------------------------- materials
def materials(M):
    M.update(
        leather=k.dusty("Leather", (0.105, 0.043, 0.018), 0.46, dust=0.12, bump=0.35, bump_scale=750),
        pad=k.dusty("DashPad", (0.034, 0.029, 0.024), 0.66, dust=0.28, bump=0.45, bump_scale=650),
        trim=k.dusty("Trim", (0.085, 0.077, 0.055), 0.6, dust=0.3, bump=0.25, bump_scale=900),
        thread=k.plain("Thread", (0.52, 0.42, 0.26), 0.8),
        web=k.dusty("Webbing", (0.045, 0.041, 0.033), 0.75, dust=0.3, bump=0.5, bump_scale=700, weave=True),
        alloy=k.plain("BrushedAlloy", (0.52, 0.51, 0.49), 0.42, 1.0),
        paper=k.plain("Paper", (0.62, 0.56, 0.44), 0.85),
        green=k.plain("KitGreen", (0.02, 0.17, 0.07), 0.45),
        cover=k.plain("BookCover", (0.03, 0.085, 0.075), 0.42, Coat_Weight=0.3),
        burl=burl(), shuka=shuka(), screen=lit("Screen", (1.0, 0.42, 0.08), 1.6), lamp=lit("LampWarm", (1.0, 0.72, 0.42), 2.2),
        tell=lit("TellTale", (0.1, 0.9, 0.25), 1.3))


def lit(name, colour, power):
    return k.plain(name, colour, 0.4, Emission_Color=(*colour, 1), Emission_Strength=power)


def burl():
    """Oiled wood: growth rings stretched along the dash, under a thin satin lacquer."""
    m, nt, b = k.new_mat("OiledWood")
    geo, scale = k.add(nt, "ShaderNodeNewGeometry"), k.add(nt, "ShaderNodeMapping")
    scale.inputs["Scale"].default_value = (1.4, 9, 17)
    nt.links.new(geo.outputs["Position"], scale.inputs["Vector"])
    n = k.add(nt, "ShaderNodeTexNoise")
    n.inputs["Scale"].default_value, n.inputs["Detail"].default_value, n.inputs["Distortion"].default_value = 2.2, 10, 1.3
    nt.links.new(scale.outputs[0], n.inputs["Vector"])
    grain = k.add(nt, "ShaderNodeValToRGB")
    e = grain.color_ramp.elements
    e[0].position, e[0].color, e[1].position, e[1].color = 0.36, (0.045, 0.016, 0.006, 1), 0.66, (0.22, 0.092, 0.034, 1)
    nt.links.new(n.outputs[0], grain.inputs[0]), nt.links.new(grain.outputs[0], b.inputs["Base Color"])
    bump = k.add(nt, "ShaderNodeBump")
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.25, 0.0006
    nt.links.new(n.outputs[0], bump.inputs["Height"]), nt.links.new(bump.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value, b.inputs["Coat Weight"].default_value, b.inputs["Coat Roughness"].default_value = 0.45, 0.35, 0.16
    return m


def shuka():
    """Woven red blanket with dark and blue checks."""
    m, nt, b = k.new_mat("Shuka")
    geo, xyz = k.add(nt, "ShaderNodeNewGeometry"), k.add(nt, "ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], xyz.inputs[0])
    col = k.add(nt, "ShaderNodeRGB")
    col.outputs[0].default_value = (0.27, 0.010, 0.008, 1)
    out = col.outputs[0]
    for axis, period, width, colour, fac in (("X", 0.075, 0.30, (0.018, 0.010, 0.014, 1), 0.62), ("Y", 0.075, 0.30, (0.018, 0.010, 0.014, 1), 0.62),
                                             ("X", 0.0375, 0.09, (0.03, 0.05, 0.26, 1), 0.8), ("Y", 0.0375, 0.09, (0.03, 0.05, 0.26, 1), 0.8)):
        t = k.add(nt, "ShaderNodeMath", operation="DIVIDE")
        t.inputs[1].default_value = period
        fr = k.add(nt, "ShaderNodeMath", operation="FRACT")
        lt = k.add(nt, "ShaderNodeMath", operation="LESS_THAN")
        lt.inputs[1].default_value = width
        s = k.add(nt, "ShaderNodeMath", operation="MULTIPLY")
        s.inputs[1].default_value = fac
        mx = k.add(nt, "ShaderNodeMix", data_type="RGBA")
        nt.links.new(xyz.outputs[axis], t.inputs[0]), nt.links.new(t.outputs[0], fr.inputs[0]), nt.links.new(fr.outputs[0], lt.inputs[0])
        nt.links.new(lt.outputs[0], s.inputs[0]), nt.links.new(s.outputs[0], mx.inputs[0])
        nt.links.new(out, mx.inputs[6])
        mx.inputs[7].default_value = colour
        out = mx.outputs[2]
    nt.links.new(out, b.inputs["Base Color"])
    fuzz, bump = k.add(nt, "ShaderNodeTexNoise"), k.add(nt, "ShaderNodeBump")
    fuzz.inputs["Scale"].default_value = 900
    bump.inputs["Strength"].default_value, bump.inputs["Distance"].default_value = 0.6, 0.0015
    nt.links.new(geo.outputs["Position"], fuzz.inputs["Vector"])
    nt.links.new(fuzz.outputs[0], bump.inputs["Height"]), nt.links.new(bump.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value, b.inputs["Sheen Weight"].default_value = 0.95, 0.08
    return m


# ---------------------------------------------------------------------------------------------------------------- dash
def gauge(x, y, r, top, step, small, unit, value, sweep=(222, -42), red=None, words=None):
    """A round instrument with a real scale: ticks, numbers, needle, domed glass and an alloy ring."""
    turned("well", [(r, -0.012), (r, 0.0004)], (x, y, 0), "dial", 48)
    turned("ring", [(r - 0.001, 0), (r - 0.001, 0.005), (r + 0.003, 0.0065), (r + 0.006, 0.004), (r + 0.007, -0.002)], (x, y, 0), "alloy", 56)
    ang = lambda v: math.radians(sweep[0] + (sweep[1] - sweep[0]) * v / top)
    ticks, hot = [], []
    for i in range(int(round(top / small)) + 1):
        v, a = i * small, ang(i * small)
        major = abs(v / step - round(v / step)) < 1e-6
        ln, wd = (r * 0.15, r * 0.026) if major else (r * 0.08, r * 0.014)
        c = r * 0.92 - ln / 2
        (hot if red is not None and v >= red else ticks).append(((x + math.cos(a) * c, y + math.sin(a) * c, 0.0006), (ln, wd, 0.0006), a))
        if major and words is None:
            text(f"{v:g}", x + math.cos(a) * r * 0.63, y + math.sin(a) * r * 0.63, 0.0007, r * 0.2)
    for i, t in enumerate(words or ()):
        a = ang(top * i / (len(words) - 1))
        text(t, x + math.cos(a) * r * 0.55, y + math.sin(a) * r * 0.55, 0.0007, r * 0.3)
    boxes("ticks", ticks, "white")
    if hot:
        boxes("ticks_red", hot, "red")
    text(unit, x, y - r * 0.42, 0.0007, r * 0.155)
    a = ang(value)
    boxes("needle", [((x + math.cos(a) * r * 0.32, y + math.sin(a) * r * 0.32, 0.0028), (r * 0.98, r * 0.035, 0.0009), a)], "needle")
    turned("needle_hub", [(r * 0.12, 0.0005), (r * 0.12, 0.004), (r * 0.08, 0.005)], (x, y, 0), "ink", 20)


def dash():
    k.part("Cab")
    # Shelf, padded top roll and lower bin, full width
    k.slab("dash_body", [(-0.86, 0.96), (-0.86, 1.215), (-0.66, 1.222), (-0.612, 1.20), (-0.612, 1.045), (-0.60, 1.035), (-0.60, 0.985), (-0.66, 0.94)],
           -0.868, 0.868, "trim", 0.008)
    k.slab("dash_pad", [(-0.85, 1.214), (-0.85, 1.231), (-0.66, 1.238), (-0.60, 1.230), (-0.578, 1.208), (-0.582, 1.184), (-0.612, 1.180), (-0.64, 1.21)],
           -0.862, 0.862, "pad", 0.010)
    for y, z in ((-0.655, 1.2390), (-0.637, 1.2376)):
        stitches([(x, y, z - 0.0005) for x in (-0.85, 0.85)])
    k.box("defrost", (0, -0.80, 1.2365), (1.2, 0.028, 0.004), "ink", 0.001)
    boxes("defrost_bars", [((x, -0.80, 1.2392), (0.004, 0.027, 0.002), 0) for x in np.arange(-0.59, 0.6, 0.016)], "plastic")

    with placed(frame((0, -0.612, 1.112))):
        k.box("wood", (0, 0.002, 0.004), (1.70, 0.118, 0.010), "burl", 0.003)
        for y in (-0.058, 0.062):
            k.box("inlay", (0, y, 0.006), (1.70, 0.003, 0.010), "alloy", 0.001)
        screws([(x, y, 0.009) for x in (-0.838, 0.838) for y in (-0.046, 0.050)])
        for x in (-0.765, -0.175, 0.80):                                      # air vents: louvres in an alloy ring
            turned("vent_ring", [(0.043, 0.008), (0.043, 0.016), (0.039, 0.018), (0.036, 0.014), (0.036, 0.002)], (x, 0, 0), "alloy", 40)
            turned("vent_back", [(0.036, 0.004), (0.036, 0.005)], (x, 0, 0), "ink", 28)
            for y in (-0.024, -0.012, 0, 0.012, 0.024):
                w = 2 * math.sqrt(0.035 ** 2 - y * y)
                k.box("louvre", (x, y, 0.011), (w, 0.0085, 0.0018), "plastic", 0.0006, (math.radians(-35), 0, 0))
            k.box("vent_tab", (x, 0, 0.017), (0.006, 0.012, 0.007), "alloy", 0.0015)
        # Glovebox, passenger side
        k.box("glove_gap", (-0.475, 0.0, 0.0085), (0.452, 0.102, 0.002), "ink", 0.0005)
        k.box("glove_door", (-0.475, 0.0, 0.0125), (0.444, 0.094, 0.008), "burl", 0.004)
        k.box("glove_latch", (-0.475, 0.030, 0.0185), (0.060, 0.017, 0.006), "alloy", 0.003)
        turned("glove_lock", [(0.0055, 0.018), (0.0055, 0.0225), (0.0045, 0.023)], (-0.475, 0.030, 0), "steel", 20)
        text("KIFARU LX", -0.475, -0.018, 0.0170, 0.020, "alloy")
        # VHF set: amber display, channel and volume knobs, keys
        k.box("vhf", (0.02, 0.012, 0.018), (0.232, 0.064, 0.030), "ink", 0.005, segments=3)
        k.box("vhf_screen", (0.012, 0.022, 0.0335), (0.104, 0.030, 0.002), "screen", 0.001)
        text("CH 04", -0.010, 0.025, 0.0346, 0.017, "ink")
        text("RIDGE CAMP", 0.012, 0.0125, 0.0346, 0.0065, "ink")
        for x, t in ((-0.074, "VOL"), (0.111, "CH")):
            turned("vhf_knob", [(0.0145, 0.032), (0.0145, 0.044), (0.012, 0.047), (0.0, 0.047)], (x, 0.018, 0), "plastic", 28, 0.0006)
            boxes("knurl", [((x + math.cos(a) * 0.0146, 0.018 + math.sin(a) * 0.0146, 0.038), (0.0012, 0.0014, 0.011), a)
                            for a in np.linspace(0, 2 * math.pi, 28, endpoint=False)], "plastic")
            k.box("knob_line", (x, 0.026, 0.0473), (0.0016, 0.009, 0.0008), "white", 0)
            text(t, x, -0.005, 0.0333, 0.0065)
        for i, t in enumerate(("SCAN", "1", "2", "3", "HI/LO")):
            k.box("vhf_key", (-0.040 + i * 0.026, -0.010, 0.0345), (0.021, 0.0105, 0.005), "plastic", 0.0018)
            text(t, -0.040 + i * 0.026, -0.010, 0.0372, 0.0058)
        # Rocker switches with lit symbols, and the ignition
        for i, (t, on) in enumerate((("SPOTS", 1), ("HATCH", 0), ("FRIDGE", 1), ("USB", 1), ("WIPE", 0))):
            x = 0.222 + i * 0.033
            k.box("rocker_frame", (x, 0.010, 0.010), (0.029, 0.046, 0.006), "ink", 0.003)
            k.box("rocker", (x, 0.010, 0.0135), (0.022, 0.037, 0.010), "plastic", 0.003, (math.radians(-9 if on else 9), 0, 0))
            k.box("rocker_lamp", (x, 0.022, 0.0195 if on else 0.0168), (0.010, 0.0028, 0.0015), "tell" if on else "ink", 0.0004)
            text(t, x, -0.022, 0.0095, 0.0058)
        turned("ignition", [(0.019, 0.008), (0.019, 0.013), (0.016, 0.016), (0.009, 0.016)], (0.700, 0.012, 0), "alloy", 32)
        k.box("key", (0.700, 0.012, 0.027), (0.003, 0.018, 0.024), "steel", 0.001)
        turned("key_ring", [(0.010, 0.0), (0.012, 0.0008), (0.010, 0.0016)], (0.700, -0.004, 0.036), "steel", 24)
        k.box("key_fob", (0.703, -0.034, 0.030), (0.022, 0.044, 0.005), "leather", 0.002, (math.radians(-8), 0, 0.12))
        text("START", 0.700, 0.038, 0.0095, 0.0065)
        text("OFF", 0.674, 0.014, 0.0095, 0.0065)
    # Passenger's grab handle, leather-wrapped, on alloy feet
    k.tube("grab", [(0.30, -0.60, 1.196), (0.30, -0.545, 1.205), (0.66, -0.545, 1.205), (0.66, -0.60, 1.196)], 0.0125, "leather", 20, corner=0.035)
    stitches([(x, -0.5332, 1.2085) for x in (0.345, 0.615)])
    for x in (0.30, 0.66):
        k.rod("grab_foot", (x, -0.606, 1.194), (x, -0.588, 1.198), 0.019, "alloy", 28, 0.002)

    # Instrument pod in front of the driver
    k.box("pod_foot", (-0.42, -0.665, 1.262), (0.33, 0.085, 0.075), "pad", 0.018, segments=3)
    with placed(frame((-0.42, -0.625, 1.335), 24)):
        k.box("pod", (0, 0.0, -0.034), (0.425, 0.150, 0.062), "pad", 0.026, segments=4)
        k.box("pod_face", (0, 0.0, -0.0015), (0.392, 0.124, 0.003), "ink", 0.012, segments=4)
        rim = [(math.copysign(min(abs(x), 1), x) * 0.207, math.copysign(min(abs(y), 1), y) * 0.070) for x, y in
               [(abs(math.cos(t)) ** 0.28 * (1 if math.cos(t) >= 0 else -1), abs(math.sin(t)) ** 0.42 * (1 if math.sin(t) >= 0 else -1))
                for t in np.linspace(0, 2 * math.pi, 72, endpoint=False)]]
        k.loft("pod_hood", [[Vector((x * a, y * b, z)) for x, y in rim] for a, b, z in
                            ((1.0, 1.0, -0.010), (1.01, 1.03, 0.020), (0.985, 0.97, 0.026), (0.955, 0.90, 0.022), (0.95, 0.89, -0.004))],
               "pad", cap=False)
        stitches([Vector((x * 0.985, y * 0.985, 0.0262)) for x, y in rim if y > 0.01])
        gauge(-0.078, 0.004, 0.052, 140, 20, 10, "km/h", 0)
        gauge(0.040, 0.004, 0.052, 5, 1, 0.25, "x1000 rpm", 0, red=4.25)
        gauge(0.137, 0.031, 0.0245, 4, 1, 1, "FUEL", 3.1, sweep=(200, -20), words=("E", "", "F"))
        gauge(0.137, -0.029, 0.0245, 4, 1, 1, "TEMP", 1.7, sweep=(200, -20), words=("C", "", "H"), red=4)
        k.box("odometer", (-0.078, -0.0305, 0.0006), (0.036, 0.0085, 0.001), "plastic", 0.0005)
        text("048 217", -0.078, -0.0305, 0.0013, 0.0072)
        for i, m in enumerate(("tell", "amber", "amber", "red", "red", "screen")):
            turned("telltale", [(0.0032, 0), (0.0032, 0.0012), (0.002, 0.002)], (-0.165, 0.040 - i * 0.0155, 0), m, 14)
        for i, t in enumerate(("4H", "LOCK", "GLOW", "OIL", "BATT", "LOW")):
            text(t, -0.158, 0.040 - i * 0.0155, 0.0005, 0.0048, align="LEFT")

    # Lower dash: sockets and the radio's hand microphone on its clip
    with placed(frame((0, -0.600, 1.010))):
        k.box("socket_plate", (0.02, 0.0, 0.002), (0.215, 0.040, 0.005), "plastic", 0.003)
        screws([(-0.078, 0.0, 0.0045), (0.118, 0.0, 0.0045)], 0.0035)
        for x in (-0.048, -0.008):
            k.box("usb_lip", (x, 0, 0.005), (0.026, 0.020, 0.003), "trim", 0.0012)
            for d in (-0.0042, 0.0042):
                k.box("usb", (x, d, 0.0066), (0.0115, 0.0045, 0.0012), "ink", 0.0005)
        for x in (0.040, 0.085):
            turned("dc_ring", [(0.0155, 0.004), (0.0155, 0.009), (0.0125, 0.010), (0.0115, 0.002)], (x, 0, 0), "alloy", 28)
            turned("dc_hole", [(0.0117, 0.0035), (0.0117, 0.0045)], (x, 0, 0), "ink", 20)
        k.box("mic_clip", (-0.155, 0.018, 0.006), (0.030, 0.024, 0.012), "steel", 0.002)
        k.box("mic", (-0.155, 0.004, 0.027), (0.054, 0.082, 0.028), "ink", 0.010, segments=4)
        boxes("mic_grille", [((-0.155, 0.028 - 0.0052 * i, 0.0412), (0.030 - 0.0022 * abs(i - 3), 0.0020, 0.001), 0) for i in range(7)], "plastic")
        k.box("mic_key", (-0.1265, 0.010, 0.027), (0.006, 0.036, 0.014), "plastic", 0.0025)
        text("RIDGE CAMP", -0.155, -0.024, 0.0413, 0.0062)
    turns = []
    for t in np.linspace(0, 1, 420):                                          # coiled cord, hanging in a loop
        c = Vector((0.155 - 0.12 * t, -0.573 - 0.02 * t, 0.972 - 0.14 * math.sin(math.pi * min(1, t * 1.02)) + 0.05 * t))
        turns.append(c + Vector((math.cos(t * 190) * 0.0062, math.sin(t * 190) * 0.0062, 0)))
    k.tube("cord", turns, 0.0016, "ink", 6)
    # On the shelf: rubber mat, field guide, folded map, binoculars
    k.box("shelf_mat", (0.50, -0.725, 1.2375), (0.56, 0.135, 0.005), "plastic", 0.002)
    boxes("mat_ribs", [((x, -0.725, 1.2408), (0.003, 0.125, 0.0016), 0) for x in np.arange(0.235, 0.77, 0.012)], "plastic")
    with placed(Matrix.Translation((0.62, -0.728, 1.2415)) @ Matrix.Rotation(math.radians(188), 4, "Z")):
        k.box("pages", (0, 0, 0.0095), (0.146, 0.098, 0.015), "paper", 0.001)
        for z in (0.001, 0.018):
            k.box("cover", (0.001, 0, z), (0.152, 0.104, 0.002), "cover", 0.0006)
        k.box("spine", (-0.0745, 0, 0.0095), (0.003, 0.104, 0.019), "cover", 0.0012)
        text("BIRDS OF THE MARA", 0.0, 0.026, 0.0193, 0.0115, "paper")
        text("a guide's field book", 0.0, 0.010, 0.0193, 0.0075, "paper")
        k.box("book_line", (0, -0.026, 0.0191), (0.09, 0.0012, 0.0004), "paper", 0)
    binoculars(Matrix.Translation((0.375, -0.725, 1.272)) @ Matrix.Rotation(math.radians(24), 4, "Z"))
    # Empty two-point rack: the ranger's rifle only (doc 07). Its own part, so it can be hidden.
    k.part("RifleRack")
    for x in (-0.10, 0.17):
        k.box("rack_foot", (x, -0.785, 1.2405), (0.05, 0.05, 0.005), "dark", 0.002)
        k.box("rack_post", (x, -0.785, 1.257), (0.016, 0.022, 0.034), "dark", 0.003)
        k.tube("rack_cradle", [(x, -0.818, 1.302), (x, -0.812, 1.276), (x, -0.785, 1.268), (x, -0.758, 1.276), (x, -0.752, 1.302)], 0.0065, "pad", 14, corner=0.014)
    k.part("Cab")
    # Mirror on the windscreen's centre bar
    k.rod("mirror_stem", (0, -0.655, 1.875), (0, -0.628, 1.862), 0.006, "dark", 12)
    with placed(frame((-0.01, -0.612, 1.845), -14, 14)):
        k.box("mirror_shell", (0, 0, -0.008), (0.235, 0.062, 0.022), "plastic", 0.010, segments=4)
        k.box("mirror_glass", (0, 0, 0.0035), (0.219, 0.048, 0.002), "mirror", 0.0008)


def binoculars(m):
    with placed(m):
        for s in (1, -1):
            c = Vector((s * 0.033, 0, 0))
            prof = [(-0.066, 0.0235), (-0.040, 0.0250), (-0.010, 0.0230), (0.010, 0.0215), (0.045, 0.0190), (0.050, 0.0165), (0.064, 0.0170), (0.066, 0.014)]
            k.loft("barrel", [[c + Vector((math.cos(t) * r, y, math.sin(t) * r)) for t in np.linspace(0, 2 * math.pi, 30, endpoint=False)] for y, r in prof], "pad")
            k.rod("front_glass", c + Vector((0, -0.0668, 0)), c + Vector((0, -0.0655, 0)), 0.0205, "reflect", 26)
            k.rod("eye_glass", c + Vector((0, 0.0655, 0)), c + Vector((0, 0.0668, 0)), 0.0105, "reflect", 20)
        k.rod("focus", (0, 0.008, 0.012), (0, 0.040, 0.012), 0.0095, "alloy", 24, 0.001)
        k.box("bridge", (0, 0.0, 0.004), (0.034, 0.055, 0.014), "pad", 0.004)
    strap = [m @ Vector(p) for p in ((0.056, 0.02, 0.005), (0.085, 0.03, -0.024), (0.09, -0.02, -0.027), (0.03, -0.085, -0.027), (-0.05, -0.078, -0.027),
                                     (-0.088, -0.02, -0.027), (-0.082, 0.03, -0.024), (-0.056, 0.02, 0.005))]
    k.tube("bino_strap", strap, 0.0028, "leather", 8, corner=0.03)


def steering():
    """Leather rim with stitching and thumb rests, drilled alloy spokes, our own badge on the horn pad."""
    k.part("SteeringWheel")
    R = 0.195
    with placed(frame(k.PIVOTS["SteeringWheel"], 28)):
        n, secs = 160, []
        for t in np.linspace(0, 2 * math.pi, n, endpoint=False):
            grip = 0.0142 + 0.0002 * math.cos(24 * t) + 0.0030 * sum(math.exp(-(math.remainder(t - math.radians(q), 2 * math.pi) / 0.11) ** 2) for q in (22, 158))
            secs.append([Vector((math.cos(t) * (R + math.cos(a) * grip), math.sin(t) * (R + math.cos(a) * grip), math.sin(a) * grip))
                         for a in np.linspace(0, 2 * math.pi, 16, endpoint=False)])
        k.loft("rim", secs + secs[:1], "leather", cap=False)
        stitches([(math.cos(t) * (R - 0.0148), math.sin(t) * (R - 0.0148), 0.002) for t in np.linspace(0, 2 * math.pi, 160)], step=0.0075)
        for deg in (0, 180, 270):
            a = math.radians(deg)
            d, s = Vector((math.cos(a), math.sin(a), 0)), Vector((-math.sin(a), math.cos(a), 0))
            k.loft("spoke", [[d * r + s * w + Vector((0, 0, z)), d * r - s * w + Vector((0, 0, z)), d * r - s * w + Vector((0, 0, z - 0.005)), d * r + s * w + Vector((0, 0, z - 0.005))]
                             for r, w, z in ((0.040, 0.026, -0.012), (0.085, 0.019, -0.009), (0.150, 0.015, -0.003), (0.186, 0.018, 0.001))], "alloy", 0.0012)
            for r, q in ((0.082, 0.0085), (0.110, 0.0075), (0.136, 0.0065)):
                z = -0.009 + (r - 0.085) * 0.0923
                turned("spoke_hole", [(q, z - 0.003), (q, z + 0.0014)], d * r, "ink", 24)
                turned("spoke_lip", [(q - 0.0002, z), (q + 0.0002, z + 0.0021), (q + 0.0016, z + 0.0017), (q + 0.0022, z - 0.001)], d * r, "alloy", 24)
        turned("boss", [(0.050, -0.030), (0.052, -0.012), (0.050, 0.002), (0.044, 0.008), (0.0, 0.011)], (0, 0, 0), "pad", 48)
        turned("horn_ring", [(0.0365, 0.008), (0.0365, 0.0105), (0.033, 0.0115), (0.031, 0.009)], (0, 0, 0), "alloy", 48)
        # Badge: a rhino horn (kifaru is Swahili for rhino)
        horn = [(-0.017, -0.012), (-0.004, -0.013), (0.010, -0.010), (0.014, 0.002), (0.012, 0.017), (0.006, 0.004), (-0.002, -0.002), (-0.006, 0.006), (-0.009, -0.002)]
        k.loft("badge", [[Vector((x, y, z)) for x, y in horn] for z in (0.0095, 0.0125)], "alloy")
        k.bolts([(math.cos(a) * 0.043, math.sin(a) * 0.043, 0.006) for a in np.linspace(0.5, 0.5 + 2 * math.pi, 6, endpoint=False)], (0, 0, 1), 0.003)
    k.part("Cab")
    hub = Vector(k.PIVOTS["SteeringWheel"])
    axis = (frame((0, 0, 0), 28) @ Vector((0, 0, 1))).normalized()
    k.loft("shroud", [[hub - axis * d + (frame((0, 0, 0), 28) @ Vector((math.cos(t) * a, math.sin(t) * b, 0))) for t in np.linspace(0, 2 * math.pi, 28, endpoint=False)]
                      for d, a, b in ((0.036, 0.033, 0.030), (0.05, 0.036, 0.034), (0.13, 0.038, 0.038), (0.23, 0.036, 0.036))], "plastic", 0.003)
    for s, tip in ((1, "alloy"), (-1, "alloy")):                              # indicator and wiper stalks
        with placed(frame(hub - axis * 0.075, 28)):
            k.tube("stalk", [(s * 0.04, 0.0, 0), (s * 0.10, 0.012, 0.006), (s * 0.155, 0.018, 0.010)], 0.0055, "plastic", 14, corner=0.03)
            k.rod("stalk_tip", (s * 0.150, 0.0174, 0.0097), (s * 0.182, 0.021, 0.0115), 0.0085, "plastic", 18, 0.002)
            k.rod("stalk_band", (s * 0.158, 0.0183, 0.0101), (s * 0.162, 0.0188, 0.0103), 0.0089, tip, 18)


def tunnel():
    """Between the front seats: levers in stitched boots, cup holders, padded arm box, extinguisher."""
    k.part("Cab")
    f = k.FLOORS["front"]
    k.slab("tunnel", [(-0.86, f - 0.01), (-0.84, f + 0.17), (-0.55, f + 0.145), (0.31, f + 0.145), (0.33, f - 0.01)], -0.142, 0.142, "trim", 0.022)
    z = f + 0.145
    k.box("lever_plate", (-0.02, -0.375, z + 0.002), (0.215, 0.20, 0.006), "alloy", 0.004)
    screws([(-0.02 + a * 0.098, -0.375 + b * 0.090, z + 0.0045) for a in (1, -1) for b in (1, -1)])
    for x, y, h, lean, r, marks in ((-0.055, -0.385, 0.235, 0.05, 0.0235, "gear"), (0.045, -0.365, 0.165, 0.02, 0.019, "range")):
        for i in range(5):                                                    # pleated boot
            q = 0.044 - i * 0.0072
            turned("boot", [(q, 0), (q + 0.0035, 0.0055), (q - 0.0055, 0.011)], (x, y + lean * i * 0.05, z + 0.004 + i * 0.0105), "leather", 28)
        top = Vector((x, y + lean, z + h))
        k.tube("lever", [(x, y, z + 0.03), (x, y + lean * 0.3, z + h * 0.6), top], 0.0058, "steel", 14, corner=0.06)
        turned("knob", [(0.009, -0.024), (0.014, -0.018), (r, -0.004), (r * 1.02, 0.006), (r * 0.86, 0.016), (r * 0.6, 0.0195), (0.0, 0.0200)], top, "burl", 32)
        turned("knob_collar", [(0.0095, -0.032), (0.0100, -0.023)], top, "alloy", 24)
        with placed(Matrix.Translation(top + Vector((0, 0, 0.0203))) @ Matrix.Rotation(math.pi, 4, "Z")):
            if marks == "gear":
                boxes("gate", [((a, 0, 0), (0.0009, 0.013, 0.0006), 0) for a in (-0.007, 0, 0.007)] + [((0, 0, 0), (0.0145, 0.0009, 0.0006), 0)], "white")
                for i, t in enumerate("135246"):
                    text(t, (-0.007, 0, 0.007)[i % 3], 0.0090 if i < 3 else -0.0090, -0.0008, 0.0050)
            else:
                text("H N L", 0, 0, 0.0001, 0.0066)
    text_on = placed(Matrix.Translation((-0.02, -0.288, z + 0.0053)) @ Matrix.Rotation(math.pi, 4, "Z"))
    with text_on:
        text("4H  -  N  -  4L", 0, 0, 0, 0.0085, "ink")
    turned("diff_knob", [(0.017, 0), (0.017, 0.012), (0.014, 0.0145), (0.0, 0.0145)], (0.085, -0.225, z), "plastic", 28, 0.001)
    k.box("diff_line", (0.085, -0.231, z + 0.0148), (0.002, 0.012, 0.0008), "white", 0)
    with placed(Matrix.Translation((0.085, -0.196, z + 0.0002)) @ Matrix.Rotation(math.pi, 4, "Z")):
        text("DIFF LOCK", 0, 0, 0, 0.0075)
    # handbrake
    k.box("brake_slot", (-0.085, -0.13, z + 0.001), (0.030, 0.17, 0.003), "ink", 0.001)
    a, b = Vector((-0.085, -0.07, z + 0.002)), Vector((-0.085, -0.235, z + 0.062))
    k.rod("brake_arm", a, a.lerp(b, 0.45), 0.0075, "steel", 14)
    k.rod("brake_grip", a.lerp(b, 0.40), b, 0.0135, "leather", 22, 0.004)
    k.rod("brake_button", b, b + (b - a).normalized() * 0.011, 0.0068, "alloy", 18, 0.0015)
    # two cup holders: a steel flask in one
    for i, y in enumerate((-0.125, -0.025)):
        turned("cup_ring", [(0.043, 0.000), (0.043, 0.004), (0.039, 0.005), (0.037, 0.001)], (0.045, y, z), "alloy", 40)
        turned("cup_hole", [(0.0372, 0.0004), (0.0372, 0.001)], (0.045, y, z), "ink", 32)
    turned("flask", [(0.033, 0.0), (0.0345, 0.004), (0.0345, 0.150), (0.031, 0.166), (0.024, 0.172), (0.024, 0.176)], (0.045, -0.025, z), "cover", 40)
    turned("flask_cap", [(0.0255, 0.175), (0.0265, 0.178), (0.0265, 0.203), (0.024, 0.207), (0.0, 0.207)], (0.045, -0.025, z), "alloy", 40)
    # padded arm box with a latch
    k.box("arm_box", (0, 0.165, z + 0.065), (0.262, 0.255, 0.13), "trim", 0.012, segments=3)
    padded("arm_lid", (0, 0.160, z + 0.148), (0.272, 0.272, 0.040), "leather", 0.010, (("u", 0.78), ("u", -0.78)))
    k.box("arm_latch", (0, 0.032, z + 0.118), (0.040, 0.008, 0.028), "alloy", 0.003)
    # extinguisher strapped behind the arm box
    x, y, z = 0.0, 0.352, k.FLOORS["row1"] + 0.003
    turned("extinguisher", [(0.046, 0), (0.050, 0.006), (0.050, 0.235), (0.040, 0.262), (0.018, 0.274), (0.016, 0.288)], (x, y, z), "red", 40)
    turned("ext_neck", [(0.017, 0.284), (0.017, 0.306)], (x, y, z), "steel", 24)
    for d in (0.312, 0.332):
        k.box("ext_lever", (x, y - 0.026, z + d), (0.018, 0.082, 0.004), "steel", 0.0015, (math.radians(6 if d > 0.32 else -4), 0, 0))
    k.tube("ext_hose", [(x + 0.012, y, z + 0.298), (x + 0.060, y, z + 0.290), (x + 0.066, y, z + 0.20), (x + 0.058, y, z + 0.10)], 0.0065, "ink", 12, corner=0.03)
    for d in (0.07, 0.19):
        turned("ext_strap", [(0.0512, d - 0.010), (0.0512, d + 0.010)], (x, y, z), "web", 36)
    k.box("ext_label", (x, y + 0.0503, z + 0.135), (0.046, 0.002, 0.060), "white", 0.001)


def pedals():
    k.part("Cab")
    f = k.FLOORS["front"]
    for x, w, h in ((-0.585, 0.062, 0.066), (-0.475, 0.070, 0.066), (-0.355, 0.050, 0.125)):
        with placed(frame((x, -0.70, f + 0.145 if h < 0.1 else f + 0.115), 34)):
            k.box("pedal_plate", (0, 0, -0.004), (w, h, 0.006), "steel", 0.002)
            k.box("pedal_pad", (0, 0, 0.003), (w, h, 0.009), "rubber", 0.004, segments=3)
            boxes("pedal_ribs", [((0, y, 0.0085), (w * 0.8, 0.0035, 0.003), 0) for y in np.arange(-h / 2 + 0.010, h / 2 - 0.006, 0.0095)], "rubber")
        k.tube("pedal_arm", [(x, -0.707, f + 0.14), (x, -0.76, f + 0.20), (x, -0.79, f + 0.32)], 0.0075, "steel", 12, corner=0.03)
    with placed(frame((-0.70, -0.74, f + 0.10), 38)):                         # rest for the left... clutch-side foot
        k.box("foot_rest", (0, 0, 0), (0.075, 0.17, 0.010), "alloy", 0.004)
        boxes("rest_ribs", [((0, y, 0.006), (0.060, 0.005, 0.003), 0) for y in np.arange(-0.07, 0.075, 0.016)], "rubber")


def floors():
    """Ribbed rubber mats with raised rims, alloy step nosings, ribbed kick plates."""
    k.part("Cab")
    spots = [(s * 0.505, -0.42, 0.62, 0.70, k.FLOORS["front"], 1) for s in (1, -1)]
    for a, b, n in ((0.40, 1.07, "row1"), (1.12, 1.82, "row2"), (1.87, 2.61, "row3")):
        spots.append((0.0, (a + b) / 2, 1.60, b - a, k.FLOORS[n], 0))
    for x, y, w, d, z, _ in spots:
        k.box("mat", (x, y, z + 0.003), (w, d, 0.006), "rubber", 0.002)
        boxes("mat_rib", [((q, y, z + 0.0072), (0.007, d - 0.06, 0.0030), 0) for q in np.arange(x - w / 2 + 0.03, x + w / 2 - 0.025, 0.020)], "rubber")
        k.tube("mat_rim", [(x - w / 2 + 0.01, y - d / 2 + 0.01, z + 0.006), (x + w / 2 - 0.01, y - d / 2 + 0.01, z + 0.006), (x + w / 2 - 0.01, y + d / 2 - 0.01, z + 0.006),
                            (x - w / 2 + 0.01, y + d / 2 - 0.01, z + 0.006)], 0.005, "rubber", 8, closed=True)
    for y, n in ((0.36, "row1"), (1.09, "row2"), (1.84, "row3")):
        z = k.FLOORS[n]
        k.slab("nosing", [(y - 0.014, z - 0.030), (y - 0.014, z + 0.004), (y + 0.030, z + 0.004), (y + 0.030, z), (y - 0.010, z), (y - 0.010, z - 0.030)], -0.86, 0.86, "alloy", 0.001)
        boxes("grip", [((0, y - 0.004 + i * 0.0075, z + 0.0046), (1.70, 0.0028, 0.0014), 0) for i in range(4)], "ink")
        for s in (1, -1):                                                     # courtesy lamps in the riser
            k.box("step_lamp", (s * 0.44, y - 0.012, z - 0.062), (0.070, 0.004, 0.012), "lamp", 0.0015)


# -------------------------------------------------------------------------------------------------------------- seating
def seat(row, x, y, w, n):
    """Channelled canvas between leather bolsters, on rails; the back carries a pocket, grab bar and hook."""
    k.part("Seats")
    fz = k.FLOORS[row]
    top = fz + k.SEAT_H[row]
    mid = w - 0.12
    size, puff = (mid, 0.42, 0.10), 0.022
    with placed(Matrix.Translation((x, y - 0.03, top - 0.055)) @ Matrix.Rotation(math.radians(4), 4, "X")):
        k.cushion("seat", (0, 0.022, 0), size, "seat", puff, sag=0.010, channels=5)
        for s in (1, -1):
            padded("bolster", (s * (w / 2 - 0.034), 0, 0.006), (0.074, 0.485, 0.112), "leather", 0.014, (("u", -0.55 * s), ("u", -0.30 * s)))
        padded("roll", (0, -0.212, 0.000), (mid + 0.006, 0.066, 0.108), "leather", 0.012, (("w", 0.45),))
        k.box("pan", (0, 0, -0.058), (w - 0.03, 0.46, 0.012), "plastic", 0.004)
        # lap belt: two webbing halves over the cushion to a buckle
        lie = lambda u, wv: surface(size, puff, u, wv) - 0.010 * (1 - abs(wv) ** 6) * math.exp(-(u * u + (wv - 0.1) ** 2) * 3)
        halves = {s: [Vector((u * mid / 2, 0.022 + (0.86 - 0.95 * (1 - abs(u))) * 0.21, lie(u, 0.86 - 0.95 * (1 - abs(u))) + 0.0030)) for u in np.linspace(s * 0.96, s * 0.10, 16)]
                  for s in (1, -1)}
        for s, p in halves.items():
            ribbon(p, 0.044, 0.0016, "web", (0, 1, 0))
        c = Vector((0, 0.022 - 0.09 * 0.21, lie(0, -0.09) + 0.009))
        k.box("buckle", c, (0.066, 0.048, 0.016), "ink", 0.005, segments=3)
        k.box("buckle_press", c + Vector((0.012, 0, 0.0075)), (0.026, 0.034, 0.004), "red", 0.002)
        k.box("buckle_tongue", c + Vector((-0.042, 0, -0.002)), (0.026, 0.038, 0.0030), "steel", 0.001)
    with placed(Matrix.Translation((x, y + 0.235, top + 0.24)) @ Matrix.Rotation(math.radians(79), 4, "X")):
        k.cushion("back", (0, -0.012, 0), (mid, 0.50, 0.085), "seat", 0.018, sag=0.008, channels=6)
        for s in (1, -1):
            padded("back_bolster", (s * (w / 2 - 0.034), -0.004, 0.012), (0.074, 0.545, 0.104), "leather", 0.014, (("u", -0.55 * s), ("u", -0.30 * s)))
        padded("yoke", (0, 0.250, 0.002), (mid + 0.006, 0.058, 0.090), "leather", 0.010, (("w", -0.45),))
        padded("head", (0, 0.385, 0.012), (w * 0.56, 0.165, 0.078), "leather", 0.014, (("w", 0.62), ("w", -0.62)))
        text("RIDGE CAMP", 0, 0.385, surface((w * 0.56, 0.165, 0.078), 0.014, 0, 0) + 0.0120, 0.021, "thread")
        for d in (-0.07, 0.07):
            k.rod("head_post", (d, 0.262, 0.004), (d, 0.33, 0.010), 0.006, "steel", 14)
            k.rod("head_bush", (d, 0.274, 0.005), (d, 0.284, 0.006), 0.011, "plastic", 16, 0.002)
        # rear face, what the row behind looks at
        k.box("shell", (0, 0, -0.050), (w - 0.022, 0.535, 0.016), "trim", 0.007, segments=3)
        with placed(Matrix.Translation((0, 0, -0.058)) @ Matrix.Rotation(math.pi, 4, "Y")):
            screws([(a * (w / 2 - 0.030), b, 0) for a in (1, -1) for b in (-0.245, 0.0, 0.245)])
            pw, secs = w - 0.13, []
            for v in np.linspace(0, 1, 9):                                    # pocket: bellied canvas, gathered mouth
                yy = -0.215 + 0.20 * v
                secs.append([Vector((q * pw / 2, yy + (-0.010 * (1 - q * q) if v == 1 else 0), 0.002 + (0.008 + 0.026 * math.sin(math.pi * (0.12 + 0.66 * v))) * (1 - abs(q) ** 3)
                                     + 0.0012 * math.sin(26 * q) * v)) for q in np.linspace(-1, 1, 25)])
            grid = [p for s in secs for p in s]
            quads = [(j * 25 + i, j * 25 + i + 1, j * 25 + 26 + i, j * 25 + 25 + i) for j in range(8) for i in range(24)]
            o = k.from_data("pocket", grid, quads)
            m = o.modifiers.new("t", "SOLIDIFY")
            m.thickness = 0.002
            k.finish(o, "canvas")
            k.tube("pocket_hem", secs[-1], 0.0034, "leather", 8)
            for q in (1, -1):
                k.box("pocket_edge", (q * pw / 2, -0.115, 0.0025), (0.013, 0.206, 0.003), "leather", 0.001)
                stitches([(q * pw / 2, b, 0.0046) for b in (-0.212, -0.018)])
            if n % 2:
                with placed(Matrix.Translation((0.045, -0.040, 0.014)) @ Matrix.Rotation(0.06, 4, "Z")):
                    k.box("card", (0, 0, 0), (0.105, 0.150, 0.0024), "paper", 0.0006)
                    text("TODAY'S DRIVE", 0, 0.058, 0.0013, 0.0100, "ink")
                    boxes("card_lines", [((0, 0.040 - 0.009 * i, 0.0014), (0.078 - 0.012 * (i % 3), 0.0014, 0.0003), 0) for i in range(3)], "ink")
            k.tube("grab_bar", [(-0.115, 0.150, 0.000), (-0.115, 0.150, 0.040), (0.115, 0.150, 0.040), (0.115, 0.150, 0.000)], 0.0095, "leather", 16, corner=0.022)
            for q in (1, -1):
                turned("bar_foot", [(0.019, 0.0), (0.019, 0.004), (0.014, 0.006)], (q * 0.115, 0.150, 0), "alloy", 24)
            k.tube("hook", [(0, 0.075, 0.0), (0, 0.075, 0.016), (0, 0.055, 0.020), (0, 0.048, 0.032), (0, 0.060, 0.036)], 0.0032, "alloy", 10, corner=0.008)
            turned("hook_plate", [(0.012, 0), (0.012, 0.002)], (0, 0.075, 0), "alloy", 20)
    for d in (-w / 2 + 0.055, w / 2 - 0.055):
        k.box("rail", (x + d, y - 0.02, fz + 0.016), (0.030, 0.50, 0.018), "steel", 0.003)
        k.tube("leg", [(x + d, y - 0.22, fz + 0.022), (x + d, y - 0.22, top - 0.120), (x + d, y + 0.18, top - 0.120), (x + d, y + 0.18, fz + 0.022)], 0.013, "dark", 14, corner=0.03)
        k.bolts([(x + d, y + e, fz + 0.024) for e in (-0.255, 0.215)], (0, 0, 1), 0.008)
    k.tube("slide_bar", [(x - 0.10, y - 0.20, top - 0.145), (x - 0.10, y - 0.285, top - 0.155), (x + 0.10, y - 0.285, top - 0.155), (x + 0.10, y - 0.20, top - 0.145)], 0.005, "steel", 10, corner=0.02)


def blanket(at, turn=0.0):
    """A folded shuka: four soft layers with a turned edge."""
    with placed(Matrix.Translation(at) @ Matrix.Rotation(turn, 4, "Z")):
        for i in range(4):
            v, f, nx, ny = [], [], 22, 16
            for side in (1, -1):
                for a in range(nx + 1):
                    for b in range(ny + 1):
                        u, w = 2 * a / nx - 1, 2 * b / ny - 1
                        e = (1 - u ** 10) * (1 - w ** 10)
                        v.append((u * (0.165 - 0.002 * i), w * (0.125 + 0.0015 * (i % 2)), 0.0085 + 0.0155 * i + side * 0.0078 * e ** 0.5
                                  + 0.0016 * math.sin(5 * u + i) * math.cos(4 * w + 2 * i)))
            row, half = ny + 1, (nx + 1) * (ny + 1)
            for a in range(nx):
                for b in range(ny):
                    q = a * row + b
                    f += [(q, q + row, q + row + 1, q + 1), (half + q, half + q + 1, half + q + row + 1, half + q + row)]
            o = k.from_data("shuka", v, f)
            k.finish(o, "shuka")
        boxes("fringe", [((0.166, y, 0.012 + 0.004 * math.sin(40 * y)), (0.022, 0.0022, 0.0022), 0.15 * math.sin(90 * y)) for y in np.arange(-0.115, 0.118, 0.0062)], "shuka")


def coolbox(row, y):
    """Fridge between the first row's seats: ribbed shell, gasket, latches, lit thermostat."""
    fz = k.FLOORS[row]
    k.box("fridge", (0, y, fz + 0.180), (0.296, 0.44, 0.335), "trim", 0.018, segments=3)
    for z in np.arange(0.075, 0.27, 0.030):
        k.box("fridge_rib", (0, y - 0.2215, fz + z), (0.235, 0.006, 0.013), "trim", 0.003)
    k.box("gasket", (0, y, fz + 0.352), (0.290, 0.434, 0.010), "ink", 0.003)
    padded("fridge_lid", (0, y, fz + 0.378), (0.302, 0.446, 0.036), "leather", 0.008, (("u", 0.80), ("u", -0.80)))
    for s in (1, -1):
        k.box("latch_base", (s * 0.075, y - 0.223, fz + 0.318), (0.034, 0.008, 0.032), "alloy", 0.002)
        k.box("latch", (s * 0.075, y - 0.229, fz + 0.345), (0.026, 0.006, 0.042), "alloy", 0.002)
    with placed(frame((0, y - 0.223, fz + 0.318)) @ Matrix.Rotation(math.pi, 4, "Y")):   # faces the front seats
        k.box("thermostat", (0, 0, 0.003), (0.062, 0.026, 0.006), "ink", 0.003)
        text("4 C", 0, 0, 0.0063, 0.015, "tell")


def console(row, y):
    """Charging box between the second row's seats: sockets, cup holders, camera tray, first aid on the front."""
    fz = k.FLOORS[row]
    top = fz + 0.375
    k.box("console", (0, y, fz + 0.190), (0.296, 0.44, 0.355), "trim", 0.018, segments=3)
    k.box("console_top", (0, y, top - 0.006), (0.300, 0.444, 0.018), "burl", 0.007, segments=3)
    k.box("tray", (0, y + 0.115, top + 0.004), (0.235, 0.165, 0.004), "pad", 0.002)
    k.tube("tray_rim", [(-0.118, y + 0.032, top + 0.006), (0.118, y + 0.032, top + 0.006), (0.118, y + 0.198, top + 0.006), (-0.118, y + 0.198, top + 0.006)], 0.0045, "alloy", 10, closed=True)
    for s in (1, -1):
        turned("cup_ring", [(0.043, 0.0), (0.043, 0.004), (0.039, 0.005), (0.037, 0.001)], (s * 0.066, y - 0.045, top + 0.003), "alloy", 40)
        turned("cup_hole", [(0.0372, 0.0005), (0.0372, 0.0012)], (s * 0.066, y - 0.045, top + 0.003), "ink", 32)
    for i in range(4):
        x = -0.084 + 0.056 * i
        k.box("usb_lip", (x, y - 0.150, top + 0.0045), (0.034, 0.026, 0.004), "trim", 0.0015)
        for d in (-0.006, 0.006):
            k.box("usb", (x, y - 0.150 + d, top + 0.0066), (0.0115, 0.0045, 0.0012), "ink", 0.0004)
        turned("usb_lamp", [(0.0016, 0), (0.0016, 0.001)], (x, y - 0.129, top + 0.003), "tell", 10)
    k.box("aid_kit", (0, y - 0.252, fz + 0.215), (0.245, 0.062, 0.165), "green", 0.014, segments=3)
    with placed(frame((0, y - 0.283, fz + 0.215)) @ Matrix.Rotation(math.pi, 4, "Y")):
        boxes("cross", [((0, 0.018, 0.0008), (0.058, 0.018, 0.0016), 0), ((0, 0.018, 0.0008), (0.018, 0.058, 0.0016), 0)], "white")
        text("FIRST AID", 0, -0.046, 0.0004, 0.022)


def seating():
    n = 0
    for row, xs in k.SEATS.items():
        for x in xs:
            n += 1
            seat(row, x, k.SEAT_Y[row], 0.50 if len(xs) == 2 else 0.47, n)
    coolbox("row1", k.SEAT_Y["row1"] + 0.02)
    console("row2", k.SEAT_Y["row2"] + 0.02)
    blanket((0.44, k.SEAT_Y["row1"] + 0.045, k.FLOORS["row1"] + k.SEAT_H["row1"] + 0.022), 0.05)
    blanket((0.0, k.SEAT_Y["row3"] + 0.045, k.FLOORS["row3"] + k.SEAT_H["row3"] + 0.022), -0.07)


# --------------------------------------------------------------------------------------------------- doors and side walls
def wall(s, y0, y1, z0, z1, x, name="card", pocket=True, speaker=None):
    """A trimmed inner panel on side s. Panel frame: x along the car, y up, z into the cabin."""
    w, h = y1 - y0, z1 - z0
    m = (Matrix.Translation((s * x, (y0 + y1) / 2, (z0 + z1) / 2)) @ Matrix.Rotation(math.radians(-90 * s), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X"))
    with placed(m):
        k.box(name, (0, 0, 0.006), (w, h, 0.012), "trim", 0.004)
        screws([(a * (w / 2 - 0.022), b * (h / 2 - 0.020), 0.012) for a in (1, -1) for b in (1, -1)])
        if pocket:
            cx, pw, ph = (-0.09 if speaker else 0), w - (0.34 if speaker else 0.14), h * 0.56
            grid = [Vector((cx + q * pw / 2, -h / 2 + 0.018 + ph * v, 0.013 + (0.004 + 0.022 * v) * (1 - q ** 6))) for v in np.linspace(0, 1, 7) for q in np.linspace(-1, 1, 21)]
            o = k.from_data("wall_pocket", grid, [(j * 21 + i, j * 21 + i + 1, j * 21 + 22 + i, j * 21 + 21 + i) for j in range(6) for i in range(20)])
            t = o.modifiers.new("t", "SOLIDIFY")
            t.thickness = 0.003
            k.finish(o, "leather")
            k.tube("pocket_lip", grid[-21:], 0.0040, "leather", 8)
            stitches([p + Vector((0, -0.009, 0.0008)) for p in grid[-21:]])
        if speaker:
            c = (w / 2 - 0.10, -h / 2 + 0.085, 0)
            turned("speaker_ring", [(0.060, 0.012), (0.060, 0.017), (0.056, 0.019), (0.053, 0.016)], c, "alloy", 44)
            turned("speaker_back", [(0.053, 0.012), (0.053, 0.0150)], c, "plastic", 36)
            holes = [(c[0] + r * math.cos(a), c[1] + r * math.sin(a)) for r, q in ((0.0, 1), (0.011, 6), (0.022, 12), (0.033, 18), (0.044, 24))
                     for a in np.linspace(0, 2 * math.pi, q, endpoint=False)]
            boxes("speaker_holes", [((a, b, 0.0152), (0.0042, 0.0042, 0.0006), math.pi / 4) for a, b in holes], "ink")
    return m


def walls():
    for s, n in k.SIDES:
        k.part("Door_" + n)
        m = wall(s, -0.86, 0.29, 0.765, 0.975, k.HALF_W - 0.040, speaker=True)
        with placed(m):
            k.box("handle_cup", (0.28 * s, 0.070, 0.0125), (0.105, 0.040, 0.003), "ink", 0.0012)
            k.box("inner_handle", (0.28 * s, 0.070, 0.022), (0.082, 0.016, 0.008), "alloy", 0.003)
            for e in (-0.075, 0.075):
                k.box("pull_foot", (e, 0.078, 0.016), (0.026, 0.020, 0.008), "alloy", 0.003)
            ribbon([(-0.075, 0.078, 0.021), (-0.040, 0.078, 0.034), (0.0, 0.078, 0.038), (0.040, 0.078, 0.034), (0.075, 0.078, 0.021)], 0.022, 0.004, "leather", (0, 1, 0))
        k.part("Cab")
        wall(s, 0.42, 1.07, k.FLOORS["row1"] + 0.02, 1.29, k.HALF_W - 0.046, "tub_card", speaker=True)
        wall(s, 1.11, 1.82, k.FLOORS["row2"] + 0.02, 1.34, k.HALF_W - 0.046, "tub_card")
        wall(s, 1.86, 2.60, k.FLOORS["row3"] + 0.02, 1.36, k.HALF_W - 0.046, "tub_card", pocket=False)


def overhead():
    """Under the roof rails: a warm light strip, reading lamps and hand straps."""
    k.part("Cab")
    z = k.ROOF - 0.07
    for s, _ in k.SIDES:
        k.box("light_rail", (s * 0.800, 1.10, z - 0.012), (0.020, 2.95, 0.014), "alloy", 0.003)
        k.box("light_strip", (s * 0.800, 1.10, z - 0.0195), (0.011, 2.90, 0.004), "lamp", 0.001)
        for y in (0.44, 1.17, 1.92):
            k.box("lamp_base", (s * 0.745, y, z + 0.022), (0.036, 0.036, 0.020), "plastic", 0.005)
            a = Vector((s * 0.745, y, z + 0.012))
            k.tube("lamp_stem", [a, a + Vector((-s * 0.02, 0.0, -0.05)), a + Vector((-s * 0.055, 0.02, -0.075))], 0.004, "alloy", 10, corner=0.02)
            turned("lamp_head", [(0.007, 0.018), (0.012, 0.010), (0.017, -0.012), (0.0155, -0.013)], a + Vector((-s * 0.055, 0.02, -0.085)), "alloy", 24)
            turned("lamp_lens", [(0.0150, -0.0115), (0.0150, -0.0105)], a + Vector((-s * 0.055, 0.02, -0.085)), "lamp", 20)


def cowl():
    """Closes the slot between the bonnet's back edge and the windscreen, with an air grille in it."""
    k.part("Body")
    top = [(-0.65, 0), (-0.31, 0.022), (-0.26, 0.052), (0, 0.062), (0.26, 0.052), (0.31, 0.022), (0.65, 0)]
    ring = [(x, 1.219 + dz - 0.006) for x, dz in top] + [(0.65, 1.185), (-0.65, 1.185)]
    k.loft("cowl", [[Vector((x, y, z)) for x, z in ring] for y in (-0.962, -0.905)], "dark", 0.004)


def build(module):
    global k
    k = module
    materials(k.M)
    k.M["dial"] = k.plain("DialFace", (0.010, 0.010, 0.011), 0.75)
    k.M["needle"] = k.plain("Needle", (0.85, 0.16, 0.02), 0.4)
    k.M["mirror"] = k.plain("Mirror", (0.85, 0.85, 0.85), 0.03, 1.0)
    k.M["reflect"] = k.plain("CoatedLens", (0.05, 0.02, 0.09), 0.04, 0.3, Coat_Weight=1.0)
    dash(), steering(), tunnel(), pedals(), floors(), seating(), walls(), overhead(), cowl()
