"""Builds the Kifaru LX, MARA's own open-sided safari 4x4, by code (doc 13 section 0 and 3; layout from doc 07).

An invented vehicle: no real maker's grille, badges or body shape. Faces -Y, stands on z = 0, metres, right-hand drive
(Kenya), so the driver sits at -X. Two seats in front, then three rows, each 15 cm higher than the one before, for 7
guests. Moving parts are separate objects with their pivots where they turn: four wheels, steering wheel, front doors,
roof hatch, and the side canvas (rolled up; hide it or swap it for the closed one in rain).

  blender -b -P mara/tools/blender/build_kifaru.py -- --out Built/Kifaru [--render] [--samples 48] [--views hero,...]

Writes KifaruLX.blend, SM_KifaruLX.fbx (parts kept separate) and kifaru_report.json with pass/fail gates.
"""
import argparse
import json
import math
import os
import random
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

# ------------------------------------------------------------------------------------------------- the design, in metres
AXLE_F, AXLE_R = -1.70, 1.70
HUB_X, WHEEL_R, WHEEL_W = 0.80, 0.42, 0.27
HALF_W = 0.93                      # body side
SILL = 0.60
FLOORS = {"front": 0.74, "row1": 0.88, "row2": 1.03, "row3": 1.18}
SEAT_Y = {"front": -0.12, "row1": 0.72, "row2": 1.47, "row3": 2.22}     # where a sitter's hips are
SEATS = {"front": (-0.42, 0.42), "row1": (-0.44, 0.44), "row2": (-0.44, 0.44), "row3": (-0.58, 0.0, 0.58)}
SEAT_H = 0.40                      # cushion top above its floor
ROOF = 2.62
REAR = 2.68
CLEARANCE = 0.23                   # DT_Vehicles GroundClearanceMm
rng = random.Random(7)

PARTS = {}                         # part name -> objects
_part = ["Body"]


# ------------------------------------------------------------------------------------------------------------ materials
def new_mat(name):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    return m, m.node_tree, m.node_tree.nodes["Principled BSDF"]


def add(nt, kind, **values):
    n = nt.nodes.new(kind)
    for k, v in values.items():
        setattr(n, k, v)
    return n


def dusty(name, colour, rough, dust_top=1.05, dust=0.75, bump=0.0, bump_scale=300.0, metallic=0.0, coat=0.0, wear=False,
          weave=False):
    """A base colour with uneven roughness, red Mara dust thick at the sills and fading out at dust_top (m), a little
    dust on every upward face, and optionally chipped edges or a cloth weave."""
    m, nt, b = new_mat(name)
    link = nt.links.new
    geo, pos = add(nt, "ShaderNodeNewGeometry"), add(nt, "ShaderNodeSeparateXYZ")
    link(geo.outputs["Position"], pos.inputs[0])
    big = add(nt, "ShaderNodeTexNoise")
    big.inputs["Scale"].default_value, big.inputs["Detail"].default_value = 3.0, 8
    link(geo.outputs["Position"], big.inputs["Vector"])
    fine = add(nt, "ShaderNodeTexNoise")
    fine.inputs["Scale"].default_value, fine.inputs["Detail"].default_value = 45.0, 6
    link(geo.outputs["Position"], fine.inputs["Vector"])

    def math_node(op, a, c):
        n = add(nt, "ShaderNodeMath", operation=op, use_clamp=False)
        for i, v in enumerate((a, c)):
            if isinstance(v, (int, float)):
                n.inputs[i].default_value = v
            else:
                link(v, n.inputs[i])
        return n.outputs[0]

    height = add(nt, "ShaderNodeMapRange")
    height.inputs["From Min"].default_value, height.inputs["From Max"].default_value = 0.45, dust_top
    height.inputs["To Min"].default_value, height.inputs["To Max"].default_value = 1.0, 0.0
    wobble = math_node("ADD", pos.outputs["Z"], math_node("MULTIPLY", math_node("SUBTRACT", big.outputs[0], 0.5), 0.9))
    link(wobble, height.inputs["Value"])
    up = add(nt, "ShaderNodeSeparateXYZ")
    link(geo.outputs["Normal"], up.inputs[0])
    settled = math_node("MULTIPLY", math_node("MAXIMUM", up.outputs["Z"], 0.0), 0.35)
    amount = math_node("MULTIPLY", math_node("ADD", height.outputs[0], settled),
                       math_node("ADD", math_node("MULTIPLY", fine.outputs[0], 0.9), 0.35))
    amount = math_node("MINIMUM", math_node("MULTIPLY", amount, dust), 0.92)

    base = add(nt, "ShaderNodeRGB")
    base.outputs[0].default_value = (*colour, 1)
    col = base.outputs[0]

    def mix(fac, a, c):
        n = add(nt, "ShaderNodeMix", data_type="RGBA")
        link(fac, n.inputs[0]) if not isinstance(fac, (int, float)) else setattr(n.inputs[0], "default_value", fac)
        for i, v in ((6, a), (7, c)):
            if isinstance(v, tuple):
                n.inputs[i].default_value = (*v, 1)
            else:
                link(v, n.inputs[i])
        return n.outputs[2]

    fade = math_node("MULTIPLY", big.outputs[0], 0.35)                      # sun-faded patches
    col = mix(fade, col, tuple(min(1, c * 1.35 + 0.02) for c in colour))
    metal = metallic
    if wear:
        bev = add(nt, "ShaderNodeBevel", samples=4)
        bev.inputs["Radius"].default_value = 0.006
        dot = add(nt, "ShaderNodeVectorMath", operation="DOT_PRODUCT")
        link(bev.outputs[0], dot.inputs[0]), link(geo.outputs["Normal"], dot.inputs[1])
        edge = math_node("MULTIPLY", math_node("SUBTRACT", 1.0, dot.outputs["Value"]), 9.0)
        chips = math_node("GREATER_THAN", math_node("MULTIPLY", edge, fine.outputs[0]), 0.62)
        col = mix(chips, col, (0.13, 0.12, 0.11))
    col = mix(amount, col, (0.30, 0.135, 0.065))
    link(col, b.inputs["Base Color"])
    r = math_node("ADD", rough - 0.08, math_node("MULTIPLY", fine.outputs[0], 0.16))
    r = math_node("ADD", r, math_node("MULTIPLY", amount, 0.92 - rough))
    link(math_node("MINIMUM", r, 0.97), b.inputs["Roughness"])
    b.inputs["Metallic"].default_value = metal
    b.inputs["Base Color"].default_value = (*colour, 1)                      # what the FBX carries: no shader nodes there
    b.inputs["Roughness"].default_value = rough
    if coat:
        link(math_node("MULTIPLY", math_node("SUBTRACT", 1.0, amount), coat), b.inputs["Coat Weight"])
        b.inputs["Coat Roughness"].default_value = 0.13
    if bump:
        bn = add(nt, "ShaderNodeBump")
        bn.inputs["Strength"].default_value, bn.inputs["Distance"].default_value = bump, 0.0015
        if weave:
            waves = []
            for axis in ("X", "Y"):
                wv = add(nt, "ShaderNodeTexWave", bands_direction=axis)
                wv.inputs["Scale"].default_value = bump_scale
                link(geo.outputs["Position"], wv.inputs["Vector"])
                waves.append(wv.outputs[1])
            link(math_node("MULTIPLY", waves[0], waves[1]), bn.inputs["Height"])
        else:
            gr = add(nt, "ShaderNodeTexNoise")
            gr.inputs["Scale"].default_value = bump_scale
            link(geo.outputs["Position"], gr.inputs["Vector"])
            link(gr.outputs[0], bn.inputs["Height"])
        link(bn.outputs[0], b.inputs["Normal"])
    return m


def plain(name, colour, rough, metallic=0.0, **extra):
    m, nt, b = new_mat(name)
    b.inputs["Base Color"].default_value = (*colour, 1)
    b.inputs["Roughness"].default_value, b.inputs["Metallic"].default_value = rough, metallic
    for k, v in extra.items():
        b.inputs[k.replace("_", " ")].default_value = v
    return m


def glass():
    """Thin tinted sheet: see-through face on, darker and more reflective at a glancing angle."""
    m, nt, b = new_mat("Glass")
    out = nt.nodes["Material Output"]
    clear, shine = add(nt, "ShaderNodeBsdfTransparent"), add(nt, "ShaderNodeBsdfGlossy")
    clear.inputs[0].default_value = (0.86, 0.9, 0.87, 1)
    shine.inputs["Roughness"].default_value = 0.03
    # Not a Fresnel node: on the pane's inner faces it turns into total reflection and blacks out the view.
    face, mx = add(nt, "ShaderNodeLayerWeight"), add(nt, "ShaderNodeMixShader")
    curve = add(nt, "ShaderNodeMath", operation="POWER")
    curve.inputs[1].default_value = 4.0
    keep = add(nt, "ShaderNodeMath", operation="MULTIPLY_ADD")
    keep.inputs[1].default_value, keep.inputs[2].default_value = 0.6, 0.03
    nt.links.new(face.outputs["Facing"], curve.inputs[0]), nt.links.new(curve.outputs[0], keep.inputs[0])
    nt.links.new(keep.outputs[0], mx.inputs[0])
    nt.links.new(clear.outputs[0], mx.inputs[1]), nt.links.new(shine.outputs[0], mx.inputs[2])
    nt.links.new(mx.outputs[0], out.inputs[0])
    return m


M = {}


def materials():
    M.update(
        paint=dusty("Paint", (0.235, 0.205, 0.125), 0.42, coat=0.35, wear=True, bump=0.05, bump_scale=900),
        dark=dusty("DarkMetal", (0.022, 0.022, 0.021), 0.5, dust=0.5, wear=True, bump=0.12, bump_scale=700),
        chassis=dusty("Chassis", (0.018, 0.017, 0.016), 0.72, dust=0.8, dust_top=1.3, bump=0.3, bump_scale=250),
        steel=plain("Steel", (0.42, 0.41, 0.39), 0.36, 1.0),
        rubber=dusty("Tyre", (0.017, 0.016, 0.015), 0.82, dust=0.40, dust_top=1.3, bump=0.25, bump_scale=420),
        plastic=dusty("Plastic", (0.028, 0.028, 0.028), 0.62, dust=0.42, bump=0.2, bump_scale=1100),
        canvas=dusty("Canvas", (0.36, 0.30, 0.19), 0.9, dust=0.35, bump=0.55, bump_scale=260, weave=True),
        seat=dusty("SeatCanvas", (0.115, 0.098, 0.062), 0.86, dust=0.35, bump=0.5, bump_scale=300, weave=True),
        piping=plain("Piping", (0.055, 0.032, 0.018), 0.6),
        mat=dusty("FloorMat", (0.02, 0.019, 0.018), 0.85, dust=1.0, dust_top=2.2, bump=0.4, bump_scale=120),
        wood=plain("Wood", (0.16, 0.075, 0.03), 0.5),
        glass=glass(),
        lens=plain("Lens", (0.86, 0.87, 0.85), 0.08, 0.0, Coat_Weight=1.0),
        chrome=plain("Reflector", (0.8, 0.8, 0.79), 0.28, 1.0),
        red=plain("LampRed", (0.35, 0.012, 0.008), 0.18, Coat_Weight=0.6),
        amber=plain("LampAmber", (0.6, 0.17, 0.01), 0.18, Coat_Weight=0.6),
        white=plain("White", (0.62, 0.61, 0.58), 0.5),
        ink=plain("Ink", (0.02, 0.02, 0.02), 0.6))


# ---------------------------------------------------------------------------------------------------------- modelling
def part(name):
    _part[0] = name


def finish(o, material, bevel=0.0, segments=2, smooth=True):
    o.data.materials.clear()
    o.data.materials.append(M[material])
    if smooth:
        for p in o.data.polygons:
            p.use_smooth = True
    if bevel:
        b = o.modifiers.new("bevel", "BEVEL")
        b.width, b.segments, b.limit_method, b.angle_limit = bevel, segments, "ANGLE", math.radians(28)
        b.harden_normals = True
    elif smooth:
        o.data.set_sharp_from_angle(angle=math.radians(32))
    PARTS.setdefault(_part[0], []).append(o)
    return o


def from_data(name, verts, faces):
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in verts], [], faces)
    bm = bmesh.new()
    bm.from_mesh(me)
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return o


def box(name, centre, size, material, bevel=0.006, rot=(0, 0, 0), segments=2):
    x, y, z = (s / 2 for s in size)
    v = [(a, b, c) for a in (-x, x) for b in (-y, y) for c in (-z, z)]
    o = from_data(name, v, [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    o.location, o.rotation_euler = centre, rot
    return finish(o, material, bevel, segments)


def slab(name, outline, x0, x1, material, bevel=0.006):
    """A flat side-profile [(y, z), ...] pushed from x0 to x1."""
    n = len(outline)
    v = [(x, y, z) for x in (x0, x1) for y, z in outline]
    f = [tuple(range(n)), tuple(range(n, 2 * n))] + [(i, (i + 1) % n, n + (i + 1) % n, n + i) for i in range(n)]
    return finish(from_data(name, v, f), material, bevel)


def loft(name, sections, material, bevel=0.0, cap=True):
    """Join cross-sections with the same number of points."""
    n = len(sections[0])
    v = [p for s in sections for p in s]
    f = [(k * n + i, k * n + (i + 1) % n, (k + 1) * n + (i + 1) % n, (k + 1) * n + i)
         for k in range(len(sections) - 1) for i in range(n)]
    if cap:
        f += [tuple(range(n)), tuple(range((len(sections) - 1) * n, len(sections) * n))]
    return finish(from_data(name, v, f), material, bevel)


def tube(name, points, radius, material, sides=12, closed=False, corner=0.0):
    """Bent pipe through the points, corners rounded by `corner` metres."""
    cu = bpy.data.curves.new(name, "CURVE")
    cu.dimensions, cu.bevel_depth, cu.bevel_resolution, cu.use_fill_caps = "3D", radius, max(1, sides // 3), True
    pts = [Vector(p) for p in points]
    if corner and not closed:
        out = [pts[0]]
        for a, b, c in zip(pts, pts[1:], pts[2:]):
            r = min(corner, (a - b).length * 0.45, (c - b).length * 0.45)
            p0, p1 = b + (a - b).normalized() * r, b + (c - b).normalized() * r
            out += [p0.lerp(b, t).lerp(b.lerp(p1, t), t) for t in np.linspace(0, 1, 7)]
        pts = out + [pts[-1]]
    sp = cu.splines.new("POLY")
    sp.points.add(len(pts) - 1)
    for q, p in zip(sp.points, pts):
        q.co = (*p, 1)
    sp.use_cyclic_u = closed
    tmp = bpy.data.objects.new(name, cu)
    bpy.context.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    return finish(o, material)


def rod(name, a, b, r, material, sides=20, bevel=0.0):
    a, b = Vector(a), Vector(b)
    q = (b - a).to_track_quat("Z", "Y").to_matrix()
    ring = [Vector((math.cos(t) * r, math.sin(t) * r, 0)) for t in np.linspace(0, 2 * math.pi, sides, endpoint=False)]
    return loft(name, [[a + q @ p for p in ring], [b + q @ p for p in ring]], material, bevel)


def lathe(name, profile, centre, material, sides=64, bevel=0.0):
    """Spin [(radius, x), ...] about the X axis."""
    c = Vector(centre)
    secs = [[c + Vector((x, math.cos(t) * r, math.sin(t) * r)) for r, x in profile]
            for t in np.linspace(0, 2 * math.pi, sides, endpoint=False)]
    n, k = len(profile), sides
    v = [p for s in secs for p in s]
    f = [(i * n + j, i * n + j + 1, ((i + 1) % k) * n + j + 1, ((i + 1) % k) * n + j)
         for i in range(k) for j in range(n - 1)]
    return finish(from_data(name, v, f), material, bevel)


def cushion(name, centre, size, material, puff=0.03, rot=(0, 0, 0), sag=0.0, channels=0):
    """Upholstery: a rounded box that bulges, with stitched channels across it."""
    x, y, z = size
    nx, ny = 24, 24
    v, f = [], []
    for side in (1, -1):
        for i in range(nx + 1):
            for j in range(ny + 1):
                u, w = 2 * i / nx - 1, 2 * j / ny - 1
                edge = (1 - abs(u) ** 6) * (1 - abs(w) ** 6)
                h = z / 2 * (0.62 + 0.38 * edge ** 0.4) + puff * edge * (1 - 0.45 * (u * u + w * w))
                if channels and side == 1:
                    h -= 0.011 * math.exp(-((abs(((w * channels + 1) % 2) - 1)) / 0.10) ** 2) * edge
                    h -= sag * edge * math.exp(-(u * u + (w - 0.1) ** 2) * 3)
                v.append((u * x / 2, w * y / 2, side * h))
    row, half = ny + 1, (nx + 1) * (ny + 1)
    for i in range(nx):
        for j in range(ny):
            a = i * row + j
            f += [(a, a + row, a + row + 1, a + 1), (half + a, half + a + 1, half + a + row + 1, half + a + row)]
    rim = ([(i, 0) for i in range(nx)] + [(nx, j) for j in range(ny)] + [(i, ny) for i in range(nx, 0, -1)]
           + [(0, j) for j in range(ny, 0, -1)])
    ids = [i * row + j for i, j in rim]
    f += [(a, b, half + b, half + a) for a, b in zip(ids, ids[1:] + ids[:1])]
    o = from_data(name, v, f)
    o.location, o.rotation_euler = centre, rot
    finish(o, material)
    ring = [Vector((v[i][0], v[i][1], (v[i][2] + v[half + i][2]) / 2)) * 1.0 for i in ids]
    mw = Matrix.LocRotScale(Vector(centre), o.rotation_euler.to_quaternion(), None)
    tube(name + "_piping", [mw @ p for p in ring], 0.005, "piping", 8, closed=True)
    return o


def bolts(points, axis, r=0.009, material="steel"):
    d = Vector(axis).normalized()
    for i, p in enumerate(points):
        rod(f"bolt{i}", Vector(p) - d * 0.002, Vector(p) + d * 0.006, r, material, 6, 0.0015)


SIDES = ((1, "L"), (-1, "R"))


# ------------------------------------------------------------------------------------------------------------ assembly
def arch(y, wide=0.60, top=1.00, low=SILL):
    """Wheel opening: straight cut corners, front to back."""
    return [(y - wide, low), (y - wide + 0.10, top - 0.13), (y - wide + 0.27, top), (y + wide - 0.27, top),
            (y + wide - 0.10, top - 0.13), (y + wide, low)]


def chassis():
    part("Chassis")
    for s, _ in SIDES:
        slab("rail", [(-2.42, 0.56), (-2.42, 0.66), (2.6, 0.66), (2.6, 0.56)], s * 0.42, s * 0.50, "chassis", 0.008)
        for y in (AXLE_F, AXLE_R):                                     # leaf springs and their shackles
            for k in range(5):
                half = 0.52 - 0.085 * k
                pts = [(s * 0.55, y + t * half, 0.475 + 0.075 * t * t * (half / 0.52) ** 2 - 0.011 * k)
                       for t in np.linspace(-1, 1, 11)]
                loft("leaf", [[Vector(p) + Vector((dx, 0, dz)) for dx, dz in ((-.03, 0), (.03, 0), (.03, .009), (-.03, .009))]
                              for p in pts], "chassis")
            for e in (-0.52, 0.52):
                rod("shackle", (s * 0.51, y + e, 0.56), (s * 0.59, y + e, 0.56), 0.022, "chassis", 14, 0.003)
            box("ubolt", (s * 0.55, y, 0.44), (0.085, 0.1, 0.085), "chassis", 0.008)
            rod("damper_low", (s * 0.44, y + 0.10, 0.44), (s * 0.40, y + 0.22, 0.60), 0.028, "chassis", 16, 0.004)
            rod("damper_rod", (s * 0.40, y + 0.22, 0.60), (s * 0.37, y + 0.31, 0.74), 0.014, "steel", 12)
    for y in (-2.2, -0.9, 0.3, 1.15, 2.45):
        box("cross", (0, y, 0.61), (0.86, 0.09, 0.075), "chassis", 0.008)
    for y, dx in ((AXLE_F, -0.18), (AXLE_R, 0.0)):
        rod("axle", (-0.66, y, WHEEL_R), (0.66, y, WHEEL_R), 0.045, "chassis", 20)
        lathe("diff", [(0.03, -0.13), (0.11, -0.10), (0.165, -0.04), (0.18, 0), (0.165, 0.04), (0.11, 0.10), (0.03, 0.13)],
              (dx, y, WHEEL_R), "chassis", 28)
        rod("prop", (dx, y + (0.16 if y < 0 else -0.16), 0.44), (-0.1, -0.35 if y < 0 else 0.25, 0.55), 0.035, "chassis", 16)
    box("gearbox", (-0.06, -0.55, 0.60), (0.34, 1.1, 0.24), "chassis", 0.04, segments=3)
    box("transfer", (-0.1, -0.05, 0.56), (0.42, 0.34, 0.26), "chassis", 0.035, segments=3)
    box("tank", (0.66, 0.42, 0.55), (0.26, 0.9, 0.26), "chassis", 0.03, segments=3)          # 130 L with the one below
    box("tank2", (-0.66, 0.42, 0.55), (0.26, 0.9, 0.26), "chassis", 0.03, segments=3)
    tube("exhaust", [(0.2, -1.0, 0.58), (0.3, 0.0, 0.50), (0.34, 1.05, 0.52), (0.34, 1.42, 0.70), (0.34, 2.0, 0.70),
                     (0.34, 2.3, 0.52), (0.6, 2.62, 0.52)], 0.028, "chassis", 16, corner=0.12)
    rod("silencer", (0.3, 0.15, 0.50), (0.335, 0.95, 0.52), 0.075, "chassis", 24, 0.015)
    tube("track_rod", [(-0.6, AXLE_F - 0.13, 0.42), (0.6, AXLE_F - 0.13, 0.42)], 0.017, "chassis")


def front_end():
    part("Body")
    nose, screen = -2.36, -0.92
    for s, _ in SIDES:
        a = arch(AXLE_F, 0.63, 1.06)
        slab("wing", [(nose, 0.70), (nose, 1.10), (nose + 0.10, 1.14), (screen, 1.21), (screen, SILL)] + a[::-1],
             s * (HALF_W - 0.045), s * HALF_W, "paint", 0.012)
        slab("wing_top", [(nose, 1.085), (nose + 0.10, 1.125), (screen, 1.195), (screen, 1.21), (nose + 0.10, 1.14), (nose, 1.10)],
             s * 0.655, s * (HALF_W - 0.02), "paint", 0.004)
        # inner wheel box, so you never look through into nothing
        slab("wheel_box", [(AXLE_F - 0.61, 0.66), (AXLE_F - 0.55, 1.055), (AXLE_F + 0.55, 1.075), (AXLE_F + 0.61, 0.66),
                           (AXLE_F + 0.58, 0.66), (AXLE_F + 0.52, 1.045), (AXLE_F - 0.52, 1.025), (AXLE_F - 0.58, 0.66)],
             s * 0.45, s * (HALF_W - 0.045), "chassis", 0.004)
        slab("bay_wall", [(nose + 0.02, 0.66), (nose + 0.02, 1.08), (screen, 1.17), (screen, 0.66)], s * 0.43, s * 0.45, "chassis", 0.002)
        out = [(y, z) for y, z in arch(AXLE_F, 0.65, 1.08, SILL - 0.01)]
        inn = [(y, z) for y, z in arch(AXLE_F, 0.595, 1.025, SILL - 0.01)]
        flare(out, inn, s)
        bolts([(s * (HALF_W + 0.055), y, z) for y, z in midline(out, inn)], (s, 0, 0), 0.007, "dark")
        slab("under_lamp", [(nose, 0.74), (nose, 0.885), (nose + 0.03, 0.885), (nose + 0.03, 0.74)], s * 0.53, s * 0.90, "paint", 0.006)
        slab("beside_lamp", [(nose + 0.02, 0.88), (nose + 0.02, 1.06), (nose + 0.04, 1.06), (nose + 0.04, 0.88)], s * 0.50, s * 0.92, "dark", 0.002)
        # lamps in the dark band
        box("lamp_case", (s * 0.70, nose - 0.015, 0.955), (0.34, 0.06, 0.15), "dark", 0.012)
        for k, w in ((0, 0.62), (1, 0.765)):
            box("reflector", (s * w, nose - 0.032, 0.965), (0.125, 0.04, 0.095), "chrome", 0.012)
            box("lens", (s * w, nose - 0.048, 0.965), (0.128, 0.012, 0.098), "glass", 0.004)
            rod("bulb", (s * w, nose - 0.050, 0.965), (s * w, nose - 0.02, 0.965), 0.022, "lens", 16, 0.004)
        box("indicator", (s * 0.873, nose - 0.02, 0.955), (0.05, 0.07, 0.11), "amber", 0.008)
        box("hinge", (s * 0.45, screen - 0.02, 1.235), (0.09, 0.07, 0.012), "dark", 0.004)
        tube("latch", [(s * 0.62, -2.18, 1.128), (s * 0.63, -2.18, 1.165), (s * 0.63, -2.08, 1.17), (s * 0.62, -2.08, 1.133)],
             0.006, "dark", 8, corner=0.012)
    # Bonnet: two planes meeting in a raised spine that widens to the windscreen, our own signature.
    secs = []
    for t in np.linspace(0, 1, 9):
        y = nose + 0.01 + t * (screen - nose - 0.03)
        z = 1.115 + 0.105 * t + (0 if t else -0.02)
        spine = 0.16 + 0.10 * t
        top = [(-0.65, 0), (-spine - 0.05, 0.022), (-spine, 0.052), (0, 0.062), (spine, 0.052), (spine + 0.05, 0.022), (0.65, 0)]
        secs.append([Vector((x, y, z + dz)) for x, dz in top] + [Vector((x, y, z + dz - 0.022)) for x, dz in reversed(top)])
    loft("bonnet", secs, "paint", 0.005)
    box("grille_back", (0, nose + 0.06, 0.90), (1.08, 0.03, 0.40), "chassis", 0.004)
    slab("nose_low", [(nose, 0.66), (nose, 0.76), (nose + 0.05, 0.76), (nose + 0.05, 0.66)], -0.90, 0.90, "paint", 0.008)
    slab("nose_top", [(nose - 0.004, 1.045), (nose + 0.02, 1.105), (nose + 0.07, 1.10), (nose + 0.05, 1.045)], -0.90, 0.90, "paint", 0.008)
    for i in range(4):                                                        # horizontal, stepped slats
        z = 0.80 + 0.062 * i
        box("slat", (0, nose + 0.012 - 0.004 * i, z), (0.98, 0.045, 0.026), "dark", 0.006, (math.radians(-22), 0, 0))
    for s, _ in SIDES:
        box("grille_end", (s * 0.51, nose + 0.01, 0.90), (0.045, 0.06, 0.29), "paint", 0.01)
    # Bumper, winch, bull bar, spot lamps
    part("Bumper")
    pr = [(-0.86, -2.40), (-0.70, -2.56), (0.70, -2.56), (0.86, -2.40)]
    loft("bumper", [[Vector((x, y, z)) for y, z in ((y0, 0.56), (y0, 0.74), (y0 + 0.10, 0.745), (y0 + 0.10, 0.57))] for x, y0 in pr],
         "dark", 0.012)
    box("winch_plate", (0, -2.565, 0.655), (0.30, 0.02, 0.10), "steel", 0.006)
    rod("winch_rope", (0, -2.575, 0.655), (0, -2.60, 0.655), 0.012, "steel", 12)
    tube("winch_hook", [(0, -2.60, 0.665), (0.0, -2.625, 0.645), (0.022, -2.63, 0.62), (0, -2.63, 0.60), (-0.02, -2.63, 0.615)],
         0.008, "red", 10, corner=0.015)
    for s, _ in SIDES:
        tube("bar", [(s * 0.40, -2.50, 0.73), (s * 0.40, -2.55, 1.06), (0, -2.55, 1.06)], 0.026, "dark", 16, corner=0.10)
        tube("shackle_eye", [(s * 0.55, -2.555, 0.61), (s * 0.55, -2.60, 0.61), (s * 0.55, -2.60, 0.57), (s * 0.55, -2.555, 0.57)],
             0.011, "steel", 10, corner=0.015)
        c = Vector((s * 0.20, -2.56, 1.15))
        o = lathe("spot", [(0.0, 0.05), (0.05, 0.045), (0.078, 0.0), (0.082, -0.035), (0.076, -0.04)], (0, 0, 0), "dark", 32)
        o.rotation_euler, o.location = (0, 0, math.radians(90)), c
        o = lathe("spot_glass", [(0.0, -0.040), (0.05, -0.037), (0.076, -0.030)], (0, 0, 0), "lens", 32)
        o.rotation_euler, o.location = (0, 0, math.radians(90)), c
        rod("spot_stem", c - Vector((0, 0, 0.09)), c - Vector((0, 0, 0.07)), 0.012, "steel", 10)
    plate("front", (0, -2.575, 0.52), 0)


def flare(out, inn, s):
    """Wheel-arch trim: a rubber strip standing 5 cm proud of the body."""
    a, b = HALF_W - 0.01, HALF_W + 0.055
    secs = [[Vector((s * a, *p)), Vector((s * b, p[0] * 0.75 + q[0] * 0.25, p[1] * 0.75 + q[1] * 0.25)), Vector((s * b, *q)), Vector((s * a, *q))]
            for p, q in zip(out, inn)]
    loft("flare", secs, "plastic", 0.006)


def midline(out, inn):
    m = [((a[0] + b[0]) / 2, (a[1] + b[1]) / 2) for a, b in zip(out, inn)]
    return [((a[0] * (1 - t) + b[0] * t), (a[1] * (1 - t) + b[1] * t)) for a, b in zip(m, m[1:]) for t in (0.3, 0.7)]


def plate(name, centre, flip):
    box("plate_" + name, centre, (0.42, 0.006, 0.11), "white", 0.003)
    text("MARA 01", Vector(centre) + Vector((0, -0.005 if not flip else 0.005, -0.028)), 0.085, "ink", flip)


def text(body, at, size, material, flip=0, depth=0.0015):
    cu = bpy.data.curves.new("text", "FONT")
    cu.body, cu.size, cu.align_x, cu.extrude = body, size, "CENTER", depth
    tmp = bpy.data.objects.new("text", cu)
    bpy.context.collection.objects.link(tmp)
    me = bpy.data.meshes.new_from_object(tmp.evaluated_get(bpy.context.evaluated_depsgraph_get()))
    bpy.data.objects.remove(tmp)
    o = bpy.data.objects.new("text_" + body.replace(" ", "_"), me)
    bpy.context.collection.objects.link(o)
    o.location, o.rotation_euler = at, (math.radians(90), 0, math.radians(180 if flip else 0))
    return finish(o, material, smooth=False)


def tub():
    part("Body")
    s0, step = -0.92, 0.36
    for s, _ in SIDES:
        a = arch(AXLE_R, 0.60)
        # rocker under the front door, then the guest tub with a stepped waistline
        slab("rocker", [(s0, SILL), (s0, 0.72), (step, 0.72), (step, SILL)], s * (HALF_W - 0.045), s * HALF_W, "paint", 0.008)
        slab("side", [(step, SILL), (step, 1.22), (step + 0.13, 1.36), (REAR, 1.42), (REAR, 0.72), (REAR - 0.08, SILL)] + a[::-1],
             s * (HALF_W - 0.045), s * HALF_W, "paint", 0.012)
        slab("press_line", [(step + 0.10, 1.13), (step + 0.12, 1.155), (REAR - 0.08, 1.185), (REAR - 0.08, 1.16)],
             s * (HALF_W - 0.004), s * (HALF_W + 0.007), "paint", 0.004)
        flare(arch(AXLE_R, 0.62, 1.02, SILL - 0.01), arch(AXLE_R, 0.565, 0.965, SILL - 0.01), s)
        bolts([(s * (HALF_W + 0.055), y, z) for y, z in midline(arch(AXLE_R, 0.62, 1.02), arch(AXLE_R, 0.565, 0.965))],
              (s, 0, 0), 0.007, "dark")
        slab("wheel_box", [(AXLE_R - 0.56, 0.66), (AXLE_R - 0.50, 0.985), (AXLE_R + 0.5, 0.985), (AXLE_R + 0.56, 0.66),
                           (AXLE_R + 0.53, 0.66), (AXLE_R + 0.47, 0.965), (AXLE_R - 0.47, 0.965), (AXLE_R - 0.53, 0.66)],
             s * 0.52, s * (HALF_W - 0.045), "chassis", 0.004)
        slab("wheel_wall", [(AXLE_R - 0.56, 0.62), (AXLE_R - 0.5, 0.98), (AXLE_R + 0.5, 0.98), (AXLE_R + 0.56, 0.62)], s * 0.50, s * 0.52, "chassis", 0.002)
        # padded armrest along the waistline: where guests rest a lens
        tube("arm_pad", [(s * (HALF_W - 0.02), step + 0.16, 1.385), (s * (HALF_W - 0.02), REAR - 0.05, 1.445)], 0.036, "seat", 16)
        for y in (0.6, 1.1, 1.6, 2.1, 2.5):
            rod("strap", (s * (HALF_W - 0.02), y, 1.40 + (y - 0.6) * 0.026 - 0.012), (s * (HALF_W - 0.02), y + 0.022, 1.40 + (y - 0.6) * 0.026 - 0.011),
                0.038, "piping", 16)
        # steps up to the rows
        for y, z in ((0.62, 0.42), (-0.30, 0.42)):
            tube("step", [(s * 0.80, y - 0.24, 0.60), (s * 1.0, y - 0.24, z), (s * 1.0, y + 0.24, z), (s * 0.80, y + 0.24, 0.60)], 0.016,
                 "dark", 12, corner=0.05)
            box("tread", (s * 0.965, y, z + 0.014), (0.13, 0.46, 0.012), "dark", 0.003)
        slab("foot_hole", [(0.52, 0.80), (0.52, 0.93), (0.76, 0.93), (0.76, 0.80)], s * (HALF_W - 0.002), s * (HALF_W + 0.003), "chassis", 0.001)
        tube("foot_rim", [(s * HALF_W, 0.52, 0.80), (s * HALF_W, 0.52, 0.93), (s * HALF_W, 0.76, 0.93), (s * HALF_W, 0.76, 0.80)],
             0.008, "dark", 8, closed=True)
        bolts([(s * HALF_W, y, z) for y, z in ((0.42, 0.68), (0.42, 1.18), (0.98, 0.68), (2.52, 0.78), (2.60, 1.34), (1.5, 1.36), (0.6, 1.31))],
              (s, 0, 0), 0.008, "dark")
        text("KIFARU LX", (0, 0, 0), 0.10, "ink").matrix_world = (
            Matrix.Translation((s * (HALF_W + 0.001), 0.92 if s > 0 else 0.92, 1.235))
            @ Matrix.Rotation(math.radians(90 * s), 4, "Z") @ Matrix.Rotation(math.radians(90), 4, "X"))
    # floors stepping up, with risers
    levels = [("front", -0.92, 0.36), ("row1", 0.36, 1.09), ("row2", 1.09, 1.84), ("row3", 1.84, REAR - 0.02)]
    for n, y0, y1 in levels:
        z = FLOORS[n]
        box("floor_" + n, (0, (y0 + y1) / 2, z - 0.015), (2 * HALF_W - 0.10, y1 - y0, 0.03), "mat", 0.003)
    for (n0, _, y), (n1, _, _) in zip(levels, levels[1:]):
        z0, z1 = FLOORS[n0], FLOORS[n1]
        box("riser", (0, y, (z0 + z1) / 2), (2 * HALF_W - 0.10, 0.02, z1 - z0 + 0.02), "paint", 0.003)
    box("under", (0, 1.0, 0.70), (1.0, 3.3, 0.02), "chassis", 0.003)
    # scuttle and rear wall
    slab("scuttle", [(-0.95, 0.66), (-0.95, 1.20), (-0.90, 1.225), (-0.80, 1.225), (-0.80, 1.17), (-0.90, 1.16), (-0.90, 0.66)],
         -(HALF_W - 0.02), HALF_W - 0.02, "paint", 0.006)
    slab("tailgate", [(REAR - 0.045, 0.72), (REAR - 0.045, 1.42), (REAR, 1.42), (REAR, 0.72)], -(HALF_W - 0.05), HALF_W - 0.05, "paint", 0.01)
    box("rear_bumper", (0, REAR + 0.05, 0.62), (1.72, 0.13, 0.15), "dark", 0.015)
    plate("rear", (0, REAR + 0.119, 0.575), 1)
    for s, _ in SIDES:
        box("tail_case", (s * 0.83, REAR + 0.015, 1.06), (0.10, 0.04, 0.32), "dark", 0.01)
        for z, m in ((1.15, "red"), (1.05, "amber"), (0.96, "lens")):
            box("tail_lamp", (s * 0.83, REAR + 0.036, z), (0.075, 0.018, 0.08), m, 0.008)
        box("mudflap_r", (s * 0.80, AXLE_R + 0.60, 0.46), (0.28, 0.012, 0.34), "plastic", 0.003)
        box("mudflap_f", (s * 0.80, AXLE_F + 0.66, 0.48), (0.26, 0.012, 0.30), "plastic", 0.003)
    # jerrycans and the spare on the back
    for i, x in enumerate((0.42, 0.63)):
        c = Vector((x, REAR + 0.11, 0.99))
        box("jerrycan", c, (0.17, 0.17, 0.46), "paint", 0.03, segments=3)
        for d in (-0.05, 0, 0.05):
            tube("can_handle", [c + Vector((d, -0.05, 0.22)), c + Vector((d, -0.05, 0.27)), c + Vector((d, 0.05, 0.27)), c + Vector((d, 0.05, 0.22))],
                 0.007, "paint", 8, corner=0.02)
        slab("can_press", [(REAR + 0.193, 0.85), (REAR + 0.193, 1.13), (REAR + 0.199, 1.13), (REAR + 0.199, 0.85)], x - 0.045, x + 0.045, "paint", 0.003)
    box("can_rack", (0.525, REAR + 0.11, 0.755), (0.44, 0.21, 0.02), "dark", 0.004)
    tube("can_strap", [(0.31, REAR + 0.01, 1.05), (0.31, REAR + 0.21, 1.05), (0.74, REAR + 0.21, 1.05), (0.74, REAR + 0.01, 1.05)], 0.009, "dark", 8, corner=0.03)
    wheel_at(Vector((-0.12, REAR + 0.17, 1.12)), spare=True)
    # snorkel on the driver's side
    part("Snorkel")
    tube("snorkel", [(-(HALF_W + 0.03), -1.25, 1.10), (-(HALF_W + 0.045), -1.05, 1.16), (-(HALF_W + 0.02), -0.93, 1.30), (-(HALF_W - 0.02), -0.74, 2.12)],
         0.036, "plastic", 20, corner=0.08)
    box("snorkel_head", (-(HALF_W - 0.02), -0.77, 2.19), (0.10, 0.16, 0.15), "plastic", 0.02, segments=3)
    for k in range(5):
        box("snorkel_slot", (-(HALF_W - 0.02), -0.853, 2.14 + 0.024 * k), (0.07, 0.006, 0.01), "ink", 0)


def wheel_at(hub, side=1, spare=False):
    """One wheel. hub = centre; side = +1 when its face looks to +X. Tread blocks are real geometry."""
    if not spare:
        part(f"Wheel_{'F' if hub.y < 0 else 'R'}{'L' if side > 0 else 'R'}")
    first = len(PARTS.get(_part[0], []))
    R, W = WHEEL_R - 0.013, WHEEL_W
    prof = [(0.215, -0.40), (0.225, -0.47), (0.25, -0.50), (0.32, -0.53), (0.365, -0.51), (R - 0.02, -0.46), (R - 0.004, -0.40),
            (R, -0.2), (R, 0.2), (R - 0.004, 0.40), (R - 0.02, 0.46), (0.365, 0.51), (0.32, 0.53), (0.25, 0.50), (0.225, 0.47), (0.215, 0.40)]
    lathe("tyre", [(r, x * W) for r, x in prof], (0, 0, 0), "rubber", 72)
    v, f = [], []

    def lug(a, x, da, dx, r0, r1, skew=0.0):
        k = len(v)
        for r, g in ((r0, 1.0), (r1, 0.88)):
            for sa, sx in ((-1, -1), (1, -1), (1, 1), (-1, 1)):
                t, xx = a + sa * da * g + skew * sx, x + sx * dx * g
                v.append((xx, math.cos(t) * r, math.sin(t) * r))
        f.extend([(k + 4, k + 5, k + 6, k + 7)] + [(k + i, k + (i + 1) % 4, k + 4 + (i + 1) % 4, k + 4 + i) for i in range(4)])

    n = 34
    for i in range(n):
        a = 2 * math.pi * i / n
        half = math.pi / n
        for s in (1, -1):
            lug(a + (half if s > 0 else 0), s * 0.030, half * 0.62, 0.022, R - 0.012, R + 0.013, 0.05 * s)
            lug(a + (0 if s > 0 else half), s * 0.080, half * 0.60, 0.019, R - 0.012, R + 0.013, -0.04 * s)
            lug(a + (half if s > 0 else 0), s * 0.118, half * (0.72 if i % 2 else 0.58), 0.016, R - 0.022, R + 0.011)
            lug(a + (half if s > 0 else 0), s * 0.1345, half * (0.72 if i % 2 else 0.5), 0.006, 0.375, R - 0.006)
    o = from_data("tread", v, f)
    finish(o, "rubber", smooth=False)
    for s in (1, -1):
        for r in (0.27, 0.345):
            lathe("side_ring", [(r - 0.004, s * 0.139), (r, s * 0.1445), (r + 0.004, s * 0.139)], (0, 0, 0), "rubber", 72)
    lathe("rim", [(0.222, -0.125), (0.205, -0.118), (0.195, -0.06), (0.19, 0.04), (0.195, 0.085), (0.208, 0.118), (0.224, 0.126), (0.222, 0.112),
                  (0.203, 0.098), (0.186, 0.062), (0.165, 0.052), (0.12, 0.072), (0.095, 0.070), (0.085, 0.045), (0.0, 0.045)], (0, 0, 0), "paint", 64)
    for i in range(8):                                                       # ventilation holes
        a = 2 * math.pi * i / 8
        o = rod("vent", (0.045, math.cos(a) * 0.155, math.sin(a) * 0.155), (0.0615, math.cos(a) * 0.150, math.sin(a) * 0.150), 0.018, "ink", 16)
    for i in range(6):
        a = 2 * math.pi * (i + 0.5) / 6
        rod("nut", (0.06, math.cos(a) * 0.105, math.sin(a) * 0.105), (0.088, math.cos(a) * 0.105, math.sin(a) * 0.105), 0.013, "steel", 6, 0.002)
    lathe("hub", [(0.060, 0.03), (0.060, 0.092), (0.052, 0.104), (0.03, 0.110), (0.0, 0.110)], (0, 0, 0), "dark", 28)
    lathe("drum", [(0.0, -0.10), (0.15, -0.10), (0.155, -0.02), (0.15, 0.0)], (0, 0, 0), "chassis", 32)
    rod("valve", (0.09, 0.0, 0.196), (0.125, 0.0, 0.19), 0.004, "ink", 8)
    turn = (Matrix.Rotation(math.radians(90), 4, "Z") if spare else Matrix.Rotation(0 if side > 0 else math.pi, 4, "Z"))
    for o in PARTS[_part[0]][first:]:
        o.matrix_world = Matrix.Translation(hub) @ turn @ o.matrix_world


def frame_and_roof():
    part("Frame")
    z = ROOF - 0.07
    for s, _ in SIDES:
        tube("a_post", [(s * 0.86, -0.86, 1.20), (s * 0.84, -0.60, 2.06), (s * 0.83, -0.42, z)], 0.024, "dark", 16, corner=0.2)
        for y, base in ((0.36, 1.18), (1.09, 1.36), (1.84, 1.38), (REAR - 0.04, 1.38)):
            rod("post", (s * 0.875, y, base), (s * 0.84, y, z), 0.021, "dark", 16)
            box("post_foot", (s * 0.878, y, base + 0.02), (0.05, 0.09, 0.012), "dark", 0.003)
        tube("rail", [(s * 0.83, -0.46, z), (s * 0.84, REAR - 0.02, z)], 0.021, "dark", 16)
        for g in (0.52, 1.25, 2.0):
            tube("grab", [(s * 0.835, g, z), (s * 0.80, g, z - 0.13), (s * 0.80, g + 0.34, z - 0.13), (s * 0.835, g + 0.34, z)], 0.010, "dark", 12, corner=0.04)
    for y in (-0.46, 0.36, 1.09, 1.84, REAR - 0.02):
        tube("hoop", [(-0.835, y, z), (-0.45, y, z + 0.045), (0, y, z + 0.06), (0.45, y, z + 0.045), (0.835, y, z)], 0.018, "dark", 12)
    for n in ("row1", "row2", "row3"):                                       # grab rail in front of each row
        y, fz = SEAT_Y[n] - 0.43, FLOORS[n]
        tube("row_rail", [(-0.72, y, fz + 0.02), (-0.72, y, fz + 0.80), (0.72, y, fz + 0.80), (0.72, y, fz + 0.02)], 0.017, "dark", 14, corner=0.07)
        tube("row_grip", [(-0.5, y, fz + 0.80), (0.5, y, fz + 0.80)], 0.023, "seat", 14)
    part("RoofCanvas")
    y0, y1 = -0.60, REAR + 0.10
    hoops = [-0.46, 0.36, 1.09, 1.84, REAR - 0.02]
    hatch = (1.16, 1.77, 0.40)                                               # y0, y1, half width: opening over row 2
    nx, ny = 40, 90
    v, f, idx = [], [], {}
    for j in range(ny + 1):
        y = y0 + (y1 - y0) * j / ny
        k = min(range(len(hoops)), key=lambda i: abs(hoops[i] - y))
        sag = 0.016 * min(1.0, (abs(hoops[k] - y) / 0.36)) ** 1.5
        for i in range(nx + 1):
            u = 2 * i / nx - 1
            zz = ROOF + 0.012 - 0.062 * abs(u) ** 2.4 - sag * (1 - u * u) + 0.0025 * math.sin(9 * y + 5 * u) * (1 - abs(u))
            idx[i, j] = len(v)
            v.append((u * 0.905, y, zz))
    for j in range(ny):
        for i in range(nx):
            cx, cy = (2 * (i + 0.5) / nx - 1) * 0.905, y0 + (y1 - y0) * (j + 0.5) / ny
            if not (hatch[0] < cy < hatch[1] and abs(cx) < hatch[2]):
                f.append((idx[i, j], idx[i + 1, j], idx[i + 1, j + 1], idx[i, j + 1]))
    o = from_data("roof", v, f)
    m = o.modifiers.new("t", "SOLIDIFY")
    m.thickness, m.offset = 0.004, -1
    finish(o, "canvas")
    for s, _ in SIDES:                                                       # valance with a wavy hem
        secs = [[Vector((s * (0.905 + 0.004 * math.sin(14 * y)), y, ROOF - 0.045)), Vector((s * (0.915 + 0.010 * math.sin(11 * y)), y, ROOF - 0.155 + 0.006 * math.sin(8 * y))),
                 Vector((s * (0.911 + 0.010 * math.sin(11 * y)), y, ROOF - 0.155 + 0.006 * math.sin(8 * y))), Vector((s * (0.901 + 0.004 * math.sin(14 * y)), y, ROOF - 0.045))]
                for y in np.linspace(y0, y1, 90)]
        loft("valance", secs, "canvas")
        tube("hem", [(s * (0.914 + 0.010 * math.sin(11 * y)), y, ROOF - 0.153 + 0.006 * math.sin(8 * y)) for y in np.linspace(y0, y1, 90)], 0.0045, "piping", 8)
    for y, yy in ((y0, -1), (y1, 1)):
        secs = [[Vector((x, y, ROOF + 0.012 - 0.062 * abs(x / 0.905) ** 2.4)), Vector((x, y + yy * (0.014 + 0.006 * math.sin(13 * x)), ROOF - 0.125 - 0.02 * abs(x))),
                 Vector((x, y + yy * (0.010 + 0.006 * math.sin(13 * x)), ROOF - 0.125 - 0.02 * abs(x))), Vector((x, y - yy * 0.004, ROOF + 0.008 - 0.062 * abs(x / 0.905) ** 2.4))]
                for x in np.linspace(-0.905, 0.905, 48)]
        loft("valance_end", secs, "canvas")
    for y in hoops[1:-1]:                                                    # double seams over the hoops
        for d in (-0.012, 0.012):
            tube("seam", [(u * 0.90, y + d, ROOF + 0.0135 - 0.062 * abs(u) ** 2.4) for u in np.linspace(-1, 1, 30)], 0.0018, "piping", 6)
    for s, _ in SIDES:
        tube("hatch_side", [(s * hatch[2], hatch[0], ROOF + 0.006), (s * hatch[2], hatch[1], ROOF + 0.006)], 0.014, "dark", 10)
    for y in hatch[:2]:
        tube("hatch_end", [(-hatch[2], y, ROOF + 0.006), (0, y, ROOF + 0.014), (hatch[2], y, ROOF + 0.006)], 0.014, "dark", 10)
    part("RoofHatch")
    secs = [[Vector((x, y, ROOF + 0.030 - 0.012 * (x / hatch[2]) ** 2 + d)) for y, d in ((hatch[0] - 0.02, 0), (hatch[1] + 0.02, 0), (hatch[1] + 0.02, -0.012), (hatch[0] - 0.02, -0.012))]
            for x in np.linspace(-hatch[2] - 0.02, hatch[2] + 0.02, 16)]
    loft("hatch", secs, "canvas", 0.004)
    tube("hatch_rim", [(-0.41, hatch[0] - 0.012, ROOF + 0.02), (0.41, hatch[0] - 0.012, ROOF + 0.02), (0.41, hatch[1] + 0.012, ROOF + 0.02), (-0.41, hatch[1] + 0.012, ROOF + 0.02)],
         0.010, "dark", 10, closed=True)
    for s, n in SIDES:                                                       # side canvas, rolled and strapped
        part("SideCanvasRolled_" + n)
        turns = []
        for y in np.linspace(-0.30, REAR - 0.08, 70):
            squeeze = 1 - 0.20 * max(math.exp(-((y - q) / 0.05) ** 2) for q in (0.0, 0.72, 1.46, 2.2, 2.52))
            ring = []
            for t in np.linspace(0, 2 * math.pi, 26, endpoint=False):
                r = squeeze * (0.052 + 0.004 * math.sin(3 * t + 5 * y) + 0.003 * math.sin(17 * y + t) + (0.008 if t < 0.24 else 0))
                ring.append(Vector((s * (0.865 + math.cos(t) * r), y, ROOF - 0.165 + math.sin(t) * r)))
            turns.append(ring)
        loft("roll", turns, "canvas")
        for q in (0.0, 0.72, 1.46, 2.2):
            c = Vector((s * 0.865, q, ROOF - 0.165))
            loft("roll_strap", [[c + Vector((math.cos(t) * 0.050, d, math.sin(t) * 0.050)) for t in np.linspace(0, 2 * math.pi, 20, endpoint=False)] for d in (-0.014, 0.014)],
                 "piping")
            box("buckle", c + Vector((s * 0.052, 0, -0.005)), (0.008, 0.036, 0.03), "steel", 0.003)


def screen_and_cab():
    part("Windscreen")
    lo, hi = Vector((0, -0.875, 1.235)), Vector((0, -0.655, 1.90))
    up = (hi - lo).normalized()
    for s, _ in SIDES:
        tube("frame", [lo + Vector((s * 0.80, 0, 0)), hi + Vector((s * 0.79, 0, 0)), hi], 0.017, "dark", 12, corner=0.05)
        rod("wiper_pivot", lo + Vector((s * 0.38, -0.035, -0.01)), lo + Vector((s * 0.38, 0.0, 0.0)), 0.012, "dark", 12)
        a = lo + Vector((s * 0.38, -0.03, 0.0))
        b = lo + Vector((s * 0.38 - 0.30, -0.022, 0)) + up * 0.10
        rod("wiper_arm", a, b, 0.006, "dark", 8)
        rod("wiper_blade", b + Vector((-0.17, 0.004, 0)) - up * 0.045, b + Vector((0.17, 0.004, 0)) + up * 0.05, 0.006, "ink", 8)
    tube("frame_low", [lo + Vector((-0.80, 0, 0)), lo + Vector((0.80, 0, 0))], 0.017, "dark", 12)
    tube("frame_mid", [lo, hi], 0.012, "dark", 10)
    n = up.cross(Vector((1, 0, 0))).normalized() * 0.003
    c = [lo + Vector((-0.79, 0, 0)), lo + Vector((0.79, 0, 0)), hi + Vector((0.78, 0, 0)), hi + Vector((-0.78, 0, 0))]
    loft("glass", [[p - n for p in c], [p + n for p in c]], "glass")
    part("Mirrors")
    for s, _ in SIDES:
        tube("mirror_arm", [(s * 0.86, -0.84, 1.26), (s * 1.06, -0.90, 1.34), (s * 1.06, -0.90, 1.52)], 0.010, "dark", 10, corner=0.04)
        box("mirror", (s * 1.06, -0.89, 1.50), (0.15, 0.045, 0.25), "plastic", 0.016, segments=3)
        box("mirror_glass", (s * 1.06, -0.866, 1.50), (0.128, 0.003, 0.225), "chrome", 0.001)
    part("Cab")
    slab("dash", [(-0.80, 0.98), (-0.80, 1.215), (-0.62, 1.20), (-0.565, 1.15), (-0.59, 0.99)], -0.86, 0.86, "plastic", 0.018)
    tube("dash_grab", [(0.18, -0.60, 1.19), (0.18, -0.545, 1.215), (0.72, -0.545, 1.215), (0.72, -0.60, 1.19)], 0.012, "dark", 10, corner=0.03)
    tilt = (math.radians(-20), 0, 0)
    box("cluster", (-0.42, -0.60, 1.205), (0.38, 0.07, 0.13), "plastic", 0.02, tilt, 3)
    for x, r in ((-0.51, 0.044), (-0.40, 0.044), (-0.315, 0.026)):
        c = Vector((x, -0.560, 1.213))
        d = Vector((0, 0.94, 0.34))
        rod("gauge_rim", c, c + d * 0.008, r + 0.004, "steel", 28)
        rod("gauge", c, c + d * 0.0095, r, "ink", 28)
        rod("needle", c + d * 0.011, c + d * 0.011 + Vector((-r * 0.6, -0.1 * r, r * 0.35)), 0.0015, "red", 6)
    box("radio", (0.02, -0.565, 1.085), (0.19, 0.05, 0.065), "ink", 0.006)
    box("radio_face", (0.05, -0.538, 1.09), (0.07, 0.004, 0.028), "lens", 0.001)
    for x in (-0.055, -0.03):
        rod("knob", (x, -0.542, 1.085), (x, -0.525, 1.085), 0.009, "steel", 14, 0.002)
    box("handset", (0.155, -0.548, 1.08), (0.05, 0.03, 0.085), "ink", 0.01)
    coil = [(0.155 - 0.10 * t + 0.008 * math.cos(70 * t), -0.545 + 0.008 * math.sin(70 * t), 1.035 - 0.12 * math.sin(math.pi * t) + 0.02 * t) for t in np.linspace(0, 1, 130)]
    tube("cord", coil, 0.0022, "ink", 6)
    for x in (0.32, 0.45):
        rod("vent", (x, -0.575, 1.10), (x, -0.555, 1.10), 0.036, "ink", 24, 0.004)
    box("usb", (0.60, -0.575, 1.10), (0.09, 0.02, 0.04), "ink", 0.004)
    for x, y, h, tl in ((-0.10, -0.42, 0.42, 0.06), (0.0, -0.36, 0.33, 0.03)):  # main lever and the low-range lever
        tube("lever", [(x, y, FLOORS["front"]), (x, y + 0.01, FLOORS["front"] + h * 0.5), (x, y + tl, FLOORS["front"] + h)], 0.008, "steel", 10, corner=0.05)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=0.024, segments=20, ring_count=12, location=(x, y + tl, FLOORS["front"] + h + 0.01))
        finish(bpy.context.active_object, "wood")
        lathe_boot = [[Vector((x + math.cos(t) * r, y + math.sin(t) * r, FLOORS["front"] + zz)) for t in np.linspace(0, 2 * math.pi, 16, endpoint=False)]
                      for r, zz in ((0.055, 0), (0.05, 0.02), (0.036, 0.035), (0.034, 0.05), (0.02, 0.07), (0.012, 0.09))]
        loft("boot", lathe_boot, "plastic")
    for x in (-0.56, -0.44, -0.31):
        box("pedal", (x, -0.70, FLOORS["front"] + 0.14), (0.055, 0.015, 0.075), "plastic", 0.005, (math.radians(-30), 0, 0))
        rod("pedal_arm", (x, -0.71, FLOORS["front"] + 0.15), (x, -0.80, FLOORS["front"] + 0.28), 0.007, "steel", 8)
    part("SteeringWheel")
    hub, tiltm = Vector((-0.42, -0.42, 1.24)), Matrix.Rotation(math.radians(-62), 4, "X")   # leans towards the driver
    first = len(PARTS.get("SteeringWheel", []))
    tube("rim", [(math.cos(t) * 0.195, math.sin(t) * 0.195, 0) for t in np.linspace(0, 2 * math.pi, 48, endpoint=False)], 0.0135, "plastic", 12, closed=True)
    for a in (90 + 120, 90 - 120, 90 + 180):
        t = math.radians(a)
        rod("spoke", (0, 0, -0.012), (math.cos(t) * 0.19, math.sin(t) * 0.19, 0), 0.011, "plastic", 10)
    rod("boss", (0, 0, -0.03), (0, 0, 0.012), 0.045, "plastic", 28, 0.008)
    for o in PARTS["SteeringWheel"][first:]:
        o.matrix_world = Matrix.Translation(hub) @ Matrix.Rotation(math.pi, 4, "Z") @ tiltm.inverted() @ o.matrix_world
    part("Cab")
    rod("column", hub + Vector((0, -0.02, -0.01)), (-0.42, -0.66, 1.10), 0.026, "plastic", 16)


def doors():
    for s, n in SIDES:
        part("Door_" + n)
        y0, y1 = -0.90, 0.335
        slab("skin", [(y0, 0.735), (y0, 1.195), (-0.62, 1.10), (-0.10, 0.99), (0.20, 1.02), (y1, 1.19), (y1, 0.735)], s * (HALF_W - 0.04), s * (HALF_W - 0.002), "paint", 0.010)
        tube("door_pad", [(s * (HALF_W - 0.02), -0.60, 1.105), (s * (HALF_W - 0.02), -0.10, 1.0), (s * (HALF_W - 0.02), 0.18, 1.03)], 0.022, "seat", 12, corner=0.1)
        box("handle", (s * (HALF_W + 0.012), 0.20, 0.93), (0.022, 0.13, 0.024), "dark", 0.007)
        box("handle_cup", (s * HALF_W, 0.20, 0.925), (0.006, 0.16, 0.055), "ink", 0.002)
        for z in (0.82, 1.08):
            rod("hinge", (s * (HALF_W + 0.004), y0 - 0.004, z - 0.035), (s * (HALF_W + 0.004), y0 - 0.004, z + 0.035), 0.012, "dark", 12, 0.002)


def seats():
    part("Seats")
    n = 0
    for row, xs in SEATS.items():
        y, fz = SEAT_Y[row], FLOORS[row]
        w = 0.50 if len(xs) == 2 else 0.47
        for x in xs:
            n += 1
            top = fz + SEAT_H
            cushion(f"seat_{row}_{n}", (x, y - 0.03, top - 0.055), (w, 0.48, 0.10), "seat", 0.022, (math.radians(4), 0, 0), 0.014, 4)
            back = cushion(f"back_{row}_{n}", (x, y + 0.235, top + 0.24), (w, 0.56, 0.085), "seat", 0.018, (math.radians(79), 0, 0), 0.010, 4)
            cushion(f"head_{row}_{n}", (x, y + 0.305, top + 0.625), (w * 0.55, 0.16, 0.075), "seat", 0.012, (math.radians(79), 0, 0))
            for d in (-0.07, 0.07):
                rod("head_post", (x + d, y + 0.285, top + 0.49), (x + d, y + 0.30, top + 0.60), 0.006, "steel", 8)
            for d in (-w / 2 + 0.05, w / 2 - 0.05):
                tube("seat_leg", [(x + d, y - 0.22, fz), (x + d, y - 0.22, top - 0.115), (x + d, y + 0.20, top - 0.115), (x + d, y + 0.20, fz)], 0.013, "dark", 10, corner=0.03)
            tube("belt", [(x + w / 2 - 0.03, y + 0.17, top - 0.02), (x + w / 2 - 0.06, y + 0.05, top + 0.012), (x, y - 0.02, top + 0.010)], 0.008, "ink", 8, corner=0.05)
            box("belt_buckle", (x, y - 0.03, top + 0.012), (0.045, 0.06, 0.014), "steel", 0.004)
        if len(xs) == 2 and row != "front":                                   # cool box or charging console between the pair
            box("console_" + row, (0, y + 0.02, fz + 0.19), (0.30, 0.44, 0.36), "white" if row == "row1" else "plastic", 0.022, segments=3)
            box("lid_" + row, (0, y + 0.02, fz + 0.385), (0.31, 0.45, 0.045), "plastic", 0.014, segments=3)
            box("usb_" + row, (0, y - 0.205, fz + 0.27), (0.12, 0.01, 0.04), "ink", 0.003)
    # beanbags on the waistline for long lenses
    for x, y, z, tint in ((0.90, 1.32, 1.475, 1), (-0.90, 0.86, 1.465, 2)):
        v, f = [], []
        nu, nv = 28, 18
        for j in range(nv + 1):
            for i in range(nu):
                a, b = 2 * math.pi * i / nu, math.pi * j / nv - math.pi / 2
                sq = lambda t, p: math.copysign(abs(t) ** p, t)
                px, py, pz = sq(math.cos(b), 0.6) * sq(math.cos(a), 0.7), sq(math.cos(b), 0.6) * sq(math.sin(a), 0.7), sq(math.sin(b), 0.8)
                dent = 0.018 * math.exp(-(px * px) * 6) * max(pz, 0)
                droop = 0.055 * px * px
                v.append((x + px * 0.13, y + py * 0.17, z + 0.045 + pz * 0.052 - dent - droop + 0.003 * math.sin(9 * a + 4 * b)))
        for j in range(nv):
            f += [(j * nu + i, j * nu + (i + 1) % nu, (j + 1) * nu + (i + 1) % nu, (j + 1) * nu + i) for i in range(nu)]
        finish(from_data("beanbag", v, f), "canvas")


def bonnet_tools():
    """Shovel and high-lift jack on the wings: every guide's kit."""
    part("Tools")
    x = 0.79
    rod("shovel_shaft", (x, -1.98, 1.185), (x, -1.12, 1.235), 0.015, "wood", 14)
    tube("shovel_grip", [(x - 0.05, -1.02, 1.245), (x + 0.05, -1.02, 1.245), (x, -1.12, 1.237)], 0.010, "wood", 10, closed=True)
    slab("blade", [(-2.24, 1.168), (-1.98, 1.183), (-1.98, 1.189), (-2.24, 1.174)], x - 0.09, x + 0.09, "steel", 0.002)
    x = -0.79
    box("jack_bar", (x, -1.62, 1.215), (0.035, 1.12, 0.02), "red", 0.003, (math.radians(3), 0, 0))
    box("jack_head", (x, -1.98, 1.22), (0.08, 0.13, 0.07), "dark", 0.012, (math.radians(3), 0, 0))
    rod("jack_handle", (x + 0.035, -1.92, 1.225), (x + 0.035, -1.16, 1.262), 0.011, "steel", 12)
    for sx in (0.79, -0.79):
        for y in (-1.80, -1.28):
            zz = 1.21 + 0.049 * (y + 1.8) / 0.6
            box("clamp", (sx, y, zz), (0.075, 0.03, 0.045), "dark", 0.006)


# --------------------------------------------------------------------------------------------------------- put together
PIVOTS = {
    "Wheel_FL": (HUB_X, AXLE_F, WHEEL_R), "Wheel_FR": (-HUB_X, AXLE_F, WHEEL_R),
    "Wheel_RL": (HUB_X, AXLE_R, WHEEL_R), "Wheel_RR": (-HUB_X, AXLE_R, WHEEL_R),
    "SteeringWheel": (-0.42, -0.42, 1.24), "Door_L": (HALF_W, -0.904, 0.95), "Door_R": (-HALF_W, -0.904, 0.95),
    "RoofHatch": (0, 1.79, ROOF + 0.02), "Windscreen": (0, -0.875, 1.235),
}


def build():
    PARTS.clear()
    materials()
    chassis(), front_end(), tub(), frame_and_roof(), screen_and_cab(), doors(), seats(), bonnet_tools()
    for s, _ in SIDES:
        for y in (AXLE_F, AXLE_R):
            wheel_at(Vector((s * HUB_X, y, WHEEL_R)), s)
    out = {}
    root = bpy.data.objects.new("KifaruLX", None)
    bpy.context.collection.objects.link(root)
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    for name, objs in PARTS.items():
        dg.update()
        bm = bmesh.new()
        mats = []
        for o in objs:
            me = bpy.data.meshes.new_from_object(o.evaluated_get(dg))
            me.transform(o.matrix_world)
            if o.matrix_world.determinant() < 0:
                me.flip_normals()
            mat = o.data.materials[0]
            if mat not in mats:
                mats.append(mat)
            k = mats.index(mat)
            start = len(bm.faces)
            bm.from_mesh(me)
            bm.faces.ensure_lookup_table()
            for fc in bm.faces[start:]:
                fc.material_index = k
            bpy.data.meshes.remove(me)
        me = bpy.data.meshes.new(name)
        pivot = Vector(PIVOTS.get(name, (0, 0, 0)))
        bmesh.ops.translate(bm, verts=bm.verts, vec=-pivot)
        bm.to_mesh(me)
        bm.free()
        for m in mats:
            me.materials.append(m)
        for o in objs:
            bpy.data.objects.remove(o)
        ob = bpy.data.objects.new(name, me)
        ob.location, ob.parent = pivot, root
        bpy.context.collection.objects.link(ob)
        out[name] = ob
    bpy.context.view_layer.update()
    return root, out


def world_points(o):
    return np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])


def tree(o, matrix=None):
    mw = matrix or o.matrix_world
    return BVHTree.FromPolygons([mw @ v.co for v in o.data.vertices], [p.vertices[:] for p in o.data.polygons])


def check(parts):
    """Gates: the numbers the game relies on, and whether the moving parts can really move."""
    pts = {n: world_points(o) for n, o in parts.items()}
    everything = np.concatenate(list(pts.values()))
    wheels = [n for n in parts if n.startswith("Wheel_")]
    under = np.concatenate([p for n, p in pts.items() if n not in wheels])
    low = under[(np.abs(under[:, 1]) < 2.2)][:, 2].min()
    solid = {n: tree(parts[n]) for n in ("Body", "Chassis", "Bumper")}
    rubbing = []
    for n in ("Wheel_FL", "Wheel_FR", "Wheel_RL", "Wheel_RR"):
        o = parts[n]
        for steer in ((-28, 0, 28) if "_F" in n else (0,)):
            for lift in (0.0, 0.07):                                        # suspension pushed up 7 cm
                mw = Matrix.Translation(o.location + Vector((0, 0, lift))) @ Matrix.Rotation(math.radians(steer), 4, "Z")
                t = tree(o, mw)
                for b in ("Body", "Bumper"):
                    if t.overlap(solid[b]):
                        rubbing.append(f"{n} {steer} deg, lift {lift} m: {b}")
    seat_names = sum(len(x) for x in SEATS.values())
    head = {r: ROOF - 0.05 - (FLOORS[r] + SEAT_H) for r in SEATS}
    views = [FLOORS[b] - FLOORS[a] for a, b in zip(("front", "row1", "row2"), ("row1", "row2", "row3"))]
    dims = np.ptp(everything, axis=0)
    tris = {n: sum(len(p.vertices) - 2 for p in o.data.polygons) for n, o in parts.items()}
    gates = {
        "wheels_on_ground": all(abs(pts[w][:, 2].min()) < 0.004 for w in wheels) and everything[:, 2].min() > -0.004,
        "ground_clearance": bool(low >= CLEARANCE - 0.001),
        "nine_seats": seat_names == 9 and len(SEATS["front"]) == 2,
        "headroom_1m": min(head.values()) >= 0.99,
        "each_row_sees_over_the_last": min(views) >= 0.12,
        "wheels_steer_and_bounce_freely": not rubbing,
        "sane_size": bool(5.0 < dims[1] < 5.8 and 1.8 < dims[0] < 2.3 and 2.4 < dims[2] < 2.8),
        "pivots_at_hubs": all(np.allclose((pts[w].min(0) + pts[w].max(0))[1:] / 2, PIVOTS[w][1:], atol=0.01) for w in wheels),
        "symmetric_wheels": bool(abs(pts["Wheel_FL"][:, 0].max() + pts["Wheel_FR"][:, 0].min()) < 0.002),
    }
    return {"dims_m": [round(float(d), 3) for d in dims], "clearance_m": round(float(low), 3), "seats": seat_names,
            "headroom_m": {k: round(v, 2) for k, v in head.items()}, "rubbing": rubbing, "tris": tris,
            "tris_total": sum(tris.values()), "gates": {k: bool(v) for k, v in gates.items()}, "passed": bool(all(gates.values()))}


# ------------------------------------------------------------------------------------------------------------- pictures
VIEWS = {  # camera, target, lens
    "hero": ((5.2, -6.6, 1.75), (0, -0.1, 1.22), 48), "side": ((9.5, 0.1, 1.6), (0, 0.1, 1.25), 52),
    "rear": ((-4.9, 6.9, 2.1), (0, 0.2, 1.2), 48), "cab": ((0.02, 0.22, 1.80), (-0.16, -0.75, 1.13), 20),
    "wheel": ((2.5, -3.35, 0.85), (0.72, -1.75, 0.72), 50), "rows": ((2.9, -0.7, 2.35), (0, 1.25, 1.45), 34),
}


def studio():
    sc = bpy.context.scene
    w = bpy.data.worlds.new("Sky")
    sc.world = w
    w.use_nodes = True
    nt = w.node_tree
    sky = nt.nodes.new("ShaderNodeTexSky")
    kinds = [i.identifier for i in sky.bl_rna.properties["sky_type"].enum_items]
    sky.sky_type = next(k for k in ("MULTIPLE_SCATTERING", "NISHITA", "SINGLE_SCATTERING") if k in kinds)
    sky.sun_elevation, sky.sun_rotation, sky.sun_disc = math.radians(24), math.radians(118), False
    nt.links.new(sky.outputs[0], nt.nodes["Background"].inputs[0])
    nt.nodes["Background"].inputs[1].default_value = 0.16
    sun = bpy.data.objects.new("Sun", bpy.data.lights.new("Sun", "SUN"))
    sun.data.energy, sun.data.angle, sun.data.color = 3.4, math.radians(0.8), (1.0, 0.86, 0.68)
    sun.rotation_euler = (math.radians(62), 0, math.radians(48))
    sc.collection.objects.link(sun)
    n, size = 220, 60.0
    v = []
    r = np.random.default_rng(3)
    bumps = r.normal(size=(n + 1, n + 1))
    for _ in range(3):
        bumps = (bumps + np.roll(bumps, 1, 0) + np.roll(bumps, 1, 1) + np.roll(bumps, -1, 0) + np.roll(bumps, -1, 1)) / 5
    for i in range(n + 1):
        for j in range(n + 1):
            x, y = (i / n - 0.5) * size, (j / n - 0.5) * size
            flat = min(1.0, max(0.0, (math.hypot(x, y * 0.6) - 1.6) / 3))
            v.append((x, y, bumps[i, j] * 0.10 * flat))
    f = [(i * (n + 1) + j, (i + 1) * (n + 1) + j, (i + 1) * (n + 1) + j + 1, i * (n + 1) + j + 1) for i in range(n) for j in range(n)]
    g = from_data("Ground", v, f)
    m, gt, b = new_mat("MurramGround")
    tc = add(gt, "ShaderNodeNewGeometry")
    a, c = add(gt, "ShaderNodeTexNoise"), add(gt, "ShaderNodeTexNoise")
    a.inputs["Scale"].default_value, a.inputs["Detail"].default_value = 0.6, 10
    c.inputs["Scale"].default_value, c.inputs["Detail"].default_value = 26, 12
    ramp = add(gt, "ShaderNodeValToRGB")
    ramp.color_ramp.elements[0].color, ramp.color_ramp.elements[1].color = (0.115, 0.052, 0.026, 1), (0.29, 0.155, 0.085, 1)
    ramp.color_ramp.elements[0].position, ramp.color_ramp.elements[1].position = 0.3, 0.72
    mx = add(gt, "ShaderNodeMath", operation="MULTIPLY_ADD")
    mx.inputs[1].default_value = 0.45
    for tex in (a, c):
        gt.links.new(tc.outputs["Position"], tex.inputs["Vector"])
    gt.links.new(c.outputs[0], mx.inputs[0]), gt.links.new(a.outputs[0], mx.inputs[2])
    sub = add(gt, "ShaderNodeMath", operation="SUBTRACT")
    sub.inputs[1].default_value = 0.22
    gt.links.new(mx.outputs[0], sub.inputs[0]), gt.links.new(sub.outputs[0], ramp.inputs[0]), gt.links.new(ramp.outputs[0], b.inputs["Base Color"])
    bn = add(gt, "ShaderNodeBump")
    bn.inputs["Strength"].default_value, bn.inputs["Distance"].default_value = 0.8, 0.02
    gt.links.new(c.outputs[0], bn.inputs["Height"]), gt.links.new(bn.outputs[0], b.inputs["Normal"])
    b.inputs["Roughness"].default_value = 0.93
    g.data.materials.append(m)
    far = from_data("GroundFar", [(-3000, -3000, -0.12), (3000, -3000, -0.12), (3000, 3000, -0.12), (-3000, 3000, -0.12)], [(0, 1, 2, 3)])
    far.data.materials.append(m)
    for p in g.data.polygons:
        p.use_smooth = True


def render(out_dir, views, samples, width, threads):
    sc = bpy.context.scene
    studio()
    sc.render.engine = "CYCLES"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.use_adaptive_sampling = samples, True, True
    sc.cycles.max_bounces, sc.cycles.transparent_max_bounces = 6, 8
    sc.render.use_persistent_data = True
    if threads:
        sc.render.threads_mode, sc.render.threads = "FIXED", threads
    sc.render.resolution_x, sc.render.resolution_y = width, width * 9 // 16
    sc.view_settings.view_transform = "AgX"
    cam = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    sc.camera = cam
    for n in views:
        p, t, lens = VIEWS[n]
        cam.location, cam.data.lens = p, lens
        cam.rotation_euler = (Vector(t) - Vector(p)).to_track_quat("-Z", "Y").to_euler()
        sc.render.filepath = os.path.join(out_dir, f"kifaru_{n}.png")
        bpy.ops.render.render(write_still=True)


def main(argv):
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    p.add_argument("--render", action="store_true")
    p.add_argument("--samples", type=int, default=48)
    p.add_argument("--width", type=int, default=1280)
    p.add_argument("--threads", type=int, default=0)
    p.add_argument("--views", default=",".join(VIEWS))
    a = p.parse_args(argv)
    a.out = os.path.abspath(a.out)
    os.makedirs(a.out, exist_ok=True)
    bpy.ops.wm.read_factory_settings(use_empty=True)
    root, parts = build()
    report = check(parts)
    bpy.ops.object.select_all(action="DESELECT")
    for o in [root, *parts.values()]:
        o.select_set(True)
    bpy.ops.export_scene.fbx(filepath=os.path.join(a.out, "SM_KifaruLX.fbx"), use_selection=True, object_types={"EMPTY", "MESH"},
                             mesh_smooth_type="FACE", add_leaf_bones=False, bake_anim=False)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(a.out, "KifaruLX.blend"), compress=True)
    with open(os.path.join(a.out, "kifaru_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print("KIFARU", json.dumps({k: v for k, v in report.items() if k != "tris"}))
    if a.render:
        render(a.out, a.views.split(","), a.samples, a.width, a.threads)
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[sys.argv.index("--") + 1:]))
