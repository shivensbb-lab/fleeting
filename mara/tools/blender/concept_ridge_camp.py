"""Concept blockout renders of Ridge Camp on the river (doc 17): look and layout before modelling.

  blender -b --factory-startup -P mara/tools/blender/concept_ridge_camp.py -- OUT_DIR [--samples 48] [--res 1600x900]
          [--shots aerial,deck,night]

Free route only: everything is built here from simple shapes and procedural materials, rendered with Cycles on the
CPU. No downloads, no image APIs. It's a blockout, not final art:
- the riverbank is procedural, shaped like the real Mara near camp (33 m wide, ~2.2 m deep: the river-map bake), not
  the real DEM;
- the camp follows doc 14 §2 (15 tents, Shiv): tents 1-6 west of the main area, 7-12 east, family tents 13-14, then the
  honeymoon tent (15);
  boardwalk along the bank; back of house behind;
- the sun comes from world_sim.sun_position for 14 August (Crossing Day) at camp, so a shot's light is reproducible
  (the game-visuals rule: same view, time and seed before and after).
Lighting quality, ray tracing and DLSS are NOT judged by these renders: that needs Unreal on Shiv's PC (doc 06).
"""
import math
import os
import random
import sys

import bmesh
import bpy
from mathutils import Euler, Vector

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.normpath(os.path.join(HERE, "..", "..", "sim")))
import world_sim  # noqa: E402

SEED = 14
CROSSING_DAY_DOY = 226                 # 14 August
RIVER_W, RIVER_D = 33.0, 2.2           # mara_home_slice_river_maps.json: Mara 33.2 m wide, 2.21 m deep
BANK_H = 4.5                           # north (camp) bank above the water; south bank is lower plains


# ---- terrain ----------------------------------------------------------------------------------------------------
def river_y(x):
    """River centreline: a gentle bend, flowing east to west, camp on the north (+Y) bank."""
    return 18.0 * math.sin(x / 95.0) - 6.0 * math.sin(x / 37.0)


def noise2(x, y, s):
    return (math.sin(x * 0.071 * s + 1.3) * math.cos(y * 0.053 * s - 0.4) + 0.5 * math.sin((x + y) * 0.13 * s)) / 1.5


def ground_h(x, y):
    d = y - river_y(x)
    half = RIVER_W / 2
    if abs(d) < half:  # channel: a shallow U
        u = d / half
        return -RIVER_D * (1 - u * u) - 0.6
    if d > 0:          # north bank: a cutbank rising to the camp terrace
        t = min(1.0, (d - half) / 9.0)
        h = -0.6 + (BANK_H + 0.6) * (3 * t * t - 2 * t * t * t)
        return h + 0.6 * noise2(x, y, 1.0) * t + 0.002 * max(0.0, d - 60) ** 1.4
    t = min(1.0, (-d - half) / 25.0)  # south bank: a sandbar then low plains
    return -0.6 + 1.6 * t + 0.4 * noise2(x, y, 0.7) * t


def make_ground(size=900, step=3.0):
    n = int(size / step)
    bm = bmesh.new()
    verts = []
    for j in range(n + 1):
        row = []
        for i in range(n + 1):
            x, y = -size / 2 + i * step, -size / 2 + j * step
            row.append(bm.verts.new((x, y, ground_h(x, y))))
        verts.append(row)
    for j in range(n):
        for i in range(n):
            bm.faces.new((verts[j][i], verts[j][i + 1], verts[j + 1][i + 1], verts[j + 1][i]))
    me = bpy.data.meshes.new("Ground")
    bm.to_mesh(me)
    bm.free()
    for p in me.polygons:
        p.use_smooth = True
    ob = bpy.data.objects.new("Ground", me)
    bpy.context.collection.objects.link(ob)
    ob.data.materials.append(mat_ground())
    return ob


# ---- materials ----------------------------------------------------------------------------------------------------
def principled(name, color, rough=0.8, **extra):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (*color, 1)
    b.inputs["Roughness"].default_value = rough
    for k, v in extra.items():
        if k in b.inputs:
            b.inputs[k].default_value = v
    return m


def mat_ground():
    """Dry-season grass on the plains, greener riverine ground on the camp bank, bare earth on the cutbank."""
    m = bpy.data.materials.new("Ground")
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["Roughness"].default_value = 0.95
    geo = nt.nodes.new("ShaderNodeNewGeometry")
    sep = nt.nodes.new("ShaderNodeSeparateXYZ")
    nt.links.new(geo.outputs["Position"], sep.inputs[0])
    noise = nt.nodes.new("ShaderNodeTexNoise")
    noise.inputs["Scale"].default_value = 0.08
    noise.inputs["Detail"].default_value = 8
    ramp = nt.nodes.new("ShaderNodeValToRGB")  # straw to tawny grass
    ramp.color_ramp.elements[0].color = (0.42, 0.33, 0.16, 1)
    ramp.color_ramp.elements[1].color = (0.62, 0.50, 0.27, 1)
    patches = nt.nodes.new("ShaderNodeTexNoise")
    patches.inputs["Scale"].default_value = 0.012
    patches.inputs["Detail"].default_value = 3
    mixf = nt.nodes.new("ShaderNodeMath")
    mixf.operation = "MULTIPLY"
    nt.links.new(noise.outputs["Fac"], mixf.inputs[0])
    nt.links.new(patches.outputs["Fac"], mixf.inputs[1])
    nt.links.new(mixf.outputs[0], ramp.inputs["Fac"])
    ramp.color_ramp.elements[0].color = (0.30, 0.27, 0.13, 1)
    ramp.color_ramp.elements.new(0.25).color = (0.47, 0.38, 0.19, 1)
    # height: below ~1 m above water = mud and sand; above the cutbank on the north side = green riverine
    hr = nt.nodes.new("ShaderNodeMapRange")
    hr.inputs["From Min"].default_value = -0.4
    hr.inputs["From Max"].default_value = 0.8
    nt.links.new(sep.outputs["Z"], hr.inputs["Value"])
    mud = nt.nodes.new("ShaderNodeMix")
    mud.data_type = "RGBA"
    mud.inputs[6].default_value = (0.24, 0.19, 0.13, 1)
    nt.links.new(hr.outputs["Result"], mud.inputs["Factor"])
    nt.links.new(ramp.outputs["Color"], mud.inputs[7])
    green = nt.nodes.new("ShaderNodeMapRange")
    green.inputs["From Min"].default_value = 3.0
    green.inputs["From Max"].default_value = 4.5
    nt.links.new(sep.outputs["Z"], green.inputs["Value"])
    gm = nt.nodes.new("ShaderNodeMix")
    gm.data_type = "RGBA"
    nt.links.new(mud.outputs[2], gm.inputs[6])
    gm.inputs[7].default_value = (0.20, 0.25, 0.10, 1)
    gmul = nt.nodes.new("ShaderNodeMath")
    gmul.operation = "MULTIPLY"
    gmul.inputs[1].default_value = 0.55
    nt.links.new(green.outputs["Result"], gmul.inputs[0])
    nt.links.new(gmul.outputs[0], gm.inputs["Factor"])
    nt.links.new(gm.outputs[2], b.inputs["Base Color"])
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.25
    n2 = nt.nodes.new("ShaderNodeTexNoise")
    n2.inputs["Scale"].default_value = 3.0
    nt.links.new(n2.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


def mat_water():
    """The Mara is brown with silt: dark, glossy, barely see-through."""
    m = principled("Water", (0.16, 0.12, 0.07), rough=0.06)
    nt = m.node_tree
    b = nt.nodes["Principled BSDF"]
    b.inputs["IOR"].default_value = 1.33
    wave = nt.nodes.new("ShaderNodeTexNoise")
    wave.inputs["Scale"].default_value = 0.6
    bump = nt.nodes.new("ShaderNodeBump")
    bump.inputs["Strength"].default_value = 0.08
    nt.links.new(wave.outputs["Fac"], bump.inputs["Height"])
    nt.links.new(bump.outputs["Normal"], b.inputs["Normal"])
    return m


MATS = {}


def mat(name):
    if name not in MATS:
        MATS[name] = {
            "canvas": lambda: principled("Canvas", (0.72, 0.64, 0.50), 0.9),
            "canvas_lit": lambda: principled("CanvasLit", (0.72, 0.64, 0.50), 0.9,
                                             **{"Emission Color": (1.0, 0.62, 0.30, 1), "Emission Strength": 0.6}),
            "timber": lambda: principled("Timber", (0.30, 0.19, 0.11), 0.7),
            "thatch": lambda: principled("Thatch", (0.45, 0.36, 0.22), 1.0),
            "stone": lambda: principled("Stone", (0.45, 0.42, 0.38), 0.85),
            "pool": lambda: principled("Pool", (0.12, 0.35, 0.38), 0.05),
            "bark": lambda: principled("Bark", (0.22, 0.18, 0.14), 0.9),
            "leaf": lambda: principled("Leaf", (0.16, 0.22, 0.08), 0.8),
            "leaf_dry": lambda: principled("LeafDry", (0.27, 0.30, 0.13), 0.85),
            "hide": lambda: principled("Hide", (0.20, 0.18, 0.17), 0.7),
            "hide_light": lambda: principled("HideLight", (0.45, 0.33, 0.20), 0.8),
            "vehicle": lambda: principled("Vehicle", (0.28, 0.30, 0.20), 0.5),
            "fire": lambda: principled("Fire", (0.1, 0.05, 0.02), 1.0,
                                       **{"Emission Color": (1.0, 0.45, 0.12, 1), "Emission Strength": 25.0}),
        }[name]()
    return MATS[name]


# ---- building blocks ----------------------------------------------------------------------------------------------
def box(name, loc, size, material, rot_z=0.0):
    bpy.ops.mesh.primitive_cube_add(location=loc, rotation=(0, 0, rot_z))
    o = bpy.context.active_object
    o.name = name
    o.scale = (size[0] / 2, size[1] / 2, size[2] / 2)
    o.data.materials.append(mat(material))
    return o


def cyl(name, loc, r, depth, material, verts=16, r2=None, rot=(0, 0, 0)):
    if r2 is None:
        bpy.ops.mesh.primitive_cylinder_add(vertices=verts, radius=r, depth=depth, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cone_add(vertices=verts, radius1=r, radius2=r2, depth=depth, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.data.materials.append(mat(material))
    return o


def blob(name, loc, scale, material, rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=12, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.name = name
    o.scale = scale
    bpy.ops.object.shade_smooth()
    o.data.materials.append(mat(material))
    return o


def prism_roof(name, loc, w, l, h, material, rot_z):
    """A pitched canvas fly sheet: a triangular prism along the tent's length."""
    bm = bmesh.new()
    a, b = w / 2, l / 2
    pts = [(-a, -b, 0), (a, -b, 0), (0, -b, h), (-a, b, 0), (a, b, 0), (0, b, h)]
    v = [bm.verts.new(p) for p in pts]
    for f in ((0, 1, 2), (3, 5, 4), (0, 3, 4, 1), (1, 4, 5, 2), (2, 5, 3, 0)):
        bm.faces.new([v[i] for i in f])
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    o = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(o)
    o.location = loc
    o.rotation_euler = (0, 0, rot_z)
    me.materials.append(mat(material))
    return o


def guest_tent(name, x, y, big=False, lit=False):
    """Doc 14 §2: canvas tent on a raised wooden deck, verandah facing the river (south)."""
    z = ground_h(x, y)
    w, l = (9.0, 13.0) if big else (6.5, 10.0)
    for dx in (-w / 2 + 0.3, w / 2 - 0.3):
        for dy in (-l / 2 + 0.3, l / 2 - 0.3):
            cyl(name + "_stilt", (x + dx, y + dy, z + 0.3), 0.12, 1.4, "timber", 8)
    box(name + "_deck", (x, y, z + 1.0), (w + 1.0, l + 3.0, 0.2), "timber")
    box(name + "_walls", (x, y + 0.8, z + 2.1), (w - 0.6, l - 2.0, 2.0), "canvas_lit" if lit else "canvas")
    prism_roof(name + "_fly", (x, y + 0.8, z + 3.0), w + 0.8, l - 0.6, 1.6, "canvas", 0.0)
    return z


def makuti_roof(name, x, y, r, h_post, material="thatch"):
    """Main-area building: open-sided, timber posts under a steep thatched cone (makuti)."""
    z = ground_h(x, y)
    box(name + "_floor", (x, y, z + 0.5), (r * 1.6, r * 1.6, 0.3), "timber")
    for k in range(8):
        a = k * math.pi / 4
        cyl(name + "_post", (x + 0.75 * r * math.cos(a), y + 0.75 * r * math.sin(a), z + 0.5 + h_post / 2), 0.15,
            h_post, "timber", 8)
    cyl(name + "_roof", (x, y, z + 0.5 + h_post + r * 0.55), r, r * 1.1, material, 24, r2=0.2)


def acacia(x, y, s, rng):
    """Umbrella thorn: a leaning trunk, a few branches and a flat crown."""
    z = ground_h(x, y)
    h = 5.5 * s
    lean = rng.uniform(-0.15, 0.15)
    cyl("acacia_trunk", (x, y, z + h / 2), 0.18 * s, h, "bark", 8, rot=(lean, rng.uniform(-0.1, 0.1), 0))
    blob("acacia_crown", (x + lean * h * 0.5, y, z + h + 0.4 * s), (4.2 * s, 3.8 * s, 0.9 * s), "leaf_dry",
         (0, 0, rng.uniform(0, 3)))


def riverine_tree(x, y, s, rng):
    """Riverine woodland on the camp bank (euclea, warburgia, figs): big rounded crowns that shade the tents."""
    z = ground_h(x, y)
    h = 7 * s
    cyl("rtree_trunk", (x, y, z + h / 2), 0.35 * s, h, "bark", 10)
    for k in range(3):
        blob("rtree_crown", (x + rng.uniform(-2, 2) * s, y + rng.uniform(-2, 2) * s, z + h + rng.uniform(0, 2) * s),
             (rng.uniform(3.5, 5) * s, rng.uniform(3.5, 5) * s, rng.uniform(2.5, 3.5) * s), "leaf")


# ---- animal massing (grey-box only: real models come from the pipeline, doc 13) -------------------------------------
def elephant(x, y, heading, s=1.0):
    z = ground_h(x, y)
    rot = Euler((0, 0, heading)).to_matrix()

    def at(dx, dy, dz):
        return Vector((x, y, z)) + rot @ Vector((dx * s, dy * s, dz * s))
    blob("ele_body", at(0, 0, 2.2), (2.0 * s, 1.2 * s, 1.3 * s), "hide", (0, 0, heading))
    blob("ele_head", at(2.0, 0, 2.6), (0.8 * s, 0.7 * s, 0.8 * s), "hide", (0, 0, heading))
    for sx in (-1, 1):
        blob("ele_ear", at(1.7, 0.85 * sx, 2.6), (0.2 * s, 0.7 * s, 0.8 * s), "hide", (0, 0, heading))
        for fx in (-1.2, 1.2):
            cyl("ele_leg", at(fx, 0.55 * sx, 0.8), 0.32 * s, 1.6 * s, "hide", 10)
    cyl("ele_trunk", at(2.6, 0, 1.6), 0.18 * s, 1.8 * s, "hide", 8, r2=0.08 * s, rot=(0, 0.25, heading))


def giraffe(x, y, heading):
    z = ground_h(x, y)
    rot = Euler((0, 0, heading)).to_matrix()

    def at(dx, dy, dz):
        return Vector((x, y, z)) + rot @ Vector((dx, dy, dz))
    blob("gir_body", at(0, 0, 2.6), (1.2, 0.5, 0.6), "hide_light", (0, 0, heading))
    for sx in (-1, 1):
        for fx in (-0.8, 0.8):
            cyl("gir_leg", at(fx, 0.3 * sx, 1.2), 0.08, 2.4, "hide_light", 8)
    cyl("gir_neck", at(1.2, 0, 3.8), 0.18, 2.6, "hide_light", 10, r2=0.1, rot=(0, 0.45, heading))
    blob("gir_head", at(1.8, 0, 5.0), (0.4, 0.15, 0.2), "hide_light", (0, 0, heading))


def hippo_in_water(x, y, heading):
    blob("hippo", (x, y, -0.65), (1.4, 0.8, 0.35), "hide", (0, 0, heading))
    blob("hippo_head", (x + 1.4 * math.cos(heading), y + 1.4 * math.sin(heading), -0.55), (0.6, 0.45, 0.25), "hide",
         (0, 0, heading))


def plains_herd(cx, cy, n, rng):
    """Wildebeest and zebra massing on the far bank: small, dark and light bodies."""
    for _ in range(n):
        x, y = cx + rng.gauss(0, 30), cy + rng.gauss(0, 12)
        z = ground_h(x, y)
        h = rng.uniform(0, math.pi * 2)
        m = "hide" if rng.random() < 0.7 else "hide_light"
        blob("herd_body", (x, y, z + 1.05), (0.9, 0.35, 0.4), m, (0, 0, h))
        blob("herd_head", (x + 0.9 * math.cos(h), y + 0.9 * math.sin(h), z + 1.2), (0.35, 0.15, 0.2), m, (0, 0, h))
        for sx in (-1, 1):
            for fx in (-0.55, 0.55):
                cyl("herd_leg", (x + fx * math.cos(h) - 0.18 * sx * math.sin(h),
                                 y + fx * math.sin(h) + 0.18 * sx * math.cos(h), z + 0.45), 0.05, 0.9, m, 6)


# ---- the camp (doc 14 §2) ------------------------------------------------------------------------------------------
def build_camp(rng, night=False):
    xs_west = [-206, -178, -150, -122, -94, -66]   # tents 1-6
    xs_east = [62, 90, 118, 146, 174, 202]         # tents 7-12
    tents = []
    for i, x in enumerate(xs_west + xs_east):
        y = river_y(x) + RIVER_W / 2 + 24
        guest_tent("Tent%d" % (i + 1), x, y, lit=night and i % 3 != 1)
        tents.append((x, y))
    for i, x in enumerate((236, 256)):         # family tents 13-14, linked
        y = river_y(x) + RIVER_W / 2 + 26
        guest_tent("Family%d" % (i + 13), x, y, big=True, lit=night)
        tents.append((x, y))
    x = 306                                    # honeymoon tent (15) at the far, quiet end
    y = river_y(x) + RIVER_W / 2 + 22
    guest_tent("Honeymoon", x, y, big=True, lit=night)
    zh = ground_h(x + 7, y - 2)
    box("Honeymoon_bath", (x + 7, y - 2, zh + 0.5), (1.8, 0.9, 0.5), "stone")

    # Main area: lounge, bar, library and dining deck under three makuti roofs, facing the river
    my = river_y(0) + RIVER_W / 2 + 26
    makuti_roof("Lounge", -14, my, 9, 3.2)
    makuti_roof("Dining", 6, my - 2, 10, 3.4)
    makuti_roof("Bar", 24, my + 2, 7, 3.0)
    zd = ground_h(0, my - 14)
    box("DiningDeck", (4, my - 13, zd + 0.6), (34, 9, 0.25), "timber")
    # Viewing deck jutting over the cutbank, pool deck and fire pit (boma) in front
    vy = river_y(-35) + RIVER_W / 2 + 6
    zv = ground_h(-35, vy + 4)
    box("ViewingDeck", (-35, vy, zv + 0.4), (10, 8, 0.25), "timber")
    for dx in (-4.5, 4.5):
        cyl("ViewingDeck_post", (-35 + dx, vy - 3.5, zv - 2.0), 0.15, 5.0, "timber", 8)
    py = my - 26 + 18
    zp = ground_h(40, py)
    box("PoolDeck", (40, py, zp + 0.15), (16, 9, 0.3), "stone")
    box("Pool", (40, py, zp + 0.32), (9, 4, 0.05), "pool")
    fx, fy = -2, my + 18
    zf = ground_h(fx, fy)
    cyl("FirePit_ring", (fx, fy, zf + 0.2), 1.4, 0.4, "stone", 24)
    cyl("FirePit_fire", (fx, fy, zf + 0.45), 0.7, 0.3, "fire" if night else "bark", 12)
    for k in range(10):
        a = k * math.tau / 10
        box("Boma_chair", (fx + 4.5 * math.cos(a), fy + 4.5 * math.sin(a), zf + 0.4), (0.7, 0.7, 0.8), "canvas")

    # Boardwalk linking everything along the bank
    path = tents[:6] + [(-14, my), (6, my - 2), (24, my + 2)] + tents[6:]
    for (x0, y0), (x1, y1) in zip(path, path[1:]):
        mx, my2 = (x0 + x1) / 2, (y0 + y1) / 2 + 9
        length = math.hypot(x1 - x0, y1 - y0)
        z = ground_h(mx, my2)
        box("Boardwalk", (mx, my2, z + 0.5), (length, 1.6, 0.12), "timber", math.atan2(y1 - y0, x1 - x0))
        if night:
            light = bpy.data.lights.new("PathLantern", "POINT")
            light.energy = 60
            light.color = (1.0, 0.65, 0.32)
            light.shadow_soft_size = 0.15
            lo = bpy.data.objects.new("PathLantern", light)
            lo.location = (mx, my2 + 1.2, z + 1.0)
            bpy.context.collection.objects.link(lo)

    # Back of house (doc 14 §2): guides' quarters, kitchen, staff mess, workshop, askari post
    by = my + 55
    for i, (nm, w, l) in enumerate((("GuidesQuarters", 5, 7), ("Kitchen", 12, 8), ("StaffMess", 10, 7),
                                    ("RadioRoom", 6, 5), ("Workshop", 12, 9))):
        x = -60 + i * 28
        z = ground_h(x, by)
        box(nm, (x, by, z + 1.4), (w, l, 2.8), "canvas")
        prism_roof(nm + "_roof", (x, by, z + 2.8), w + 1, l + 1, 1.4, "thatch", math.pi / 2)
    # Arrival boma and car park with the guide vehicle (an original design: no real brand)
    ax, ay = 70, my + 40
    z = ground_h(ax, ay)
    makuti_roof("ArrivalBoma", ax, ay, 6, 3.0)
    vx, vy2 = ax + 16, ay - 2
    zv2 = ground_h(vx, vy2)
    box("GuideVehicle_body", (vx, vy2, zv2 + 1.1), (4.9, 2.0, 1.1), "vehicle")
    box("GuideVehicle_roof", (vx - 0.4, vy2, zv2 + 2.4), (3.9, 2.0, 0.08), "canvas")
    for dx in (-1.6, 1.6):
        for dy in (-1.0, 1.0):
            cyl("GuideVehicle_wheel", (vx + dx, vy2 + dy, zv2 + 0.42), 0.42, 0.3, "hide", 16, rot=(math.pi / 2, 0, 0))

    # Trees: riverine canopy over the camp bank, scattered acacia on the plains across the river
    for _ in range(70):
        x = rng.uniform(-340, 360)
        y = river_y(x) + RIVER_W / 2 + rng.uniform(8, 95)
        if 24 < y - river_y(x) - RIVER_W / 2 < 42:
            continue  # keep the boardwalk line clear
        if min(math.hypot(x - tx, y - ty) for tx, ty in tents + [(-14, my), (6, my), (24, my)]) > 13:
            riverine_tree(x, y, rng.uniform(0.8, 1.3), rng)
    for _ in range(45):
        x = rng.uniform(-420, 420)
        y = river_y(x) - RIVER_W / 2 - rng.uniform(40, 380)
        acacia(x, y, rng.uniform(0.7, 1.3), rng)
    return my


# ---- sky and sun ----------------------------------------------------------------------------------------------------
def sun_direction(elev_deg, azim_deg):
    """Unit vector towards the sun. Blender here: X east, Y north, Z up; azimuth clockwise from north."""
    e, a = math.radians(elev_deg), math.radians(azim_deg)
    return Vector((math.sin(a) * math.cos(e), math.cos(a) * math.cos(e), math.sin(e)))


def set_sky(hour, strength=1.0):
    elev, azim = world_sim.sun_position(CROSSING_DAY_DOY, hour)
    world = bpy.data.worlds.new("Sky")
    bpy.context.scene.world = world
    world.use_nodes = True
    nt = world.node_tree
    bg = nt.nodes["Background"]
    sky = nt.nodes.new("ShaderNodeTexSky")
    sky.sky_type = "MULTIPLE_SCATTERING"
    sky.sun_elevation = math.radians(max(elev, -6.0))
    sky.altitude = 1550.0            # the Mara plains
    sky.aerosol_density = 3.0        # dry-season dust haze
    sky.sun_disc = True
    # Find the sky's own sun rotation that matches our azimuth (its zero direction isn't documented as north).
    want = sun_direction(max(elev, 0.5), azim)
    best = min(range(0, 360), key=lambda r: _sky_err(sky, r, want))
    sky.sun_rotation = math.radians(best)
    nt.links.new(sky.outputs["Color"], bg.inputs["Color"])
    bg.inputs["Strength"].default_value = strength
    # A sun lamp along the same direction carries the sharp shadows
    if elev > -2:
        sun = bpy.data.lights.new("Sun", "SUN")
        sun.energy = 3.0 if elev > 5 else 3.0 * max(0.05, (elev + 2) / 7)
        sun.color = (1.0, 0.78, 0.55) if elev < 15 else (1.0, 0.93, 0.85)
        sun.angle = math.radians(0.53)
        so = bpy.data.objects.new("Sun", sun)
        so.rotation_euler = (-want).to_track_quat("-Z", "Y").to_euler()
        bpy.context.collection.objects.link(so)
    return elev, azim


def _sky_err(sky, rot_deg, want):
    sky.sun_rotation = math.radians(rot_deg)
    d = Vector(sky.sun_direction)
    return (d.normalized() - want).length if d.length > 0 else 9.0


# ---- cameras and render ---------------------------------------------------------------------------------------------
def camera(name, loc, look_at, lens=28):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.clip_end = 3000
    o = bpy.data.objects.new(name, cam)
    o.location = loc
    o.rotation_euler = (Vector(look_at) - Vector(loc)).to_track_quat("-Z", "Y").to_euler()
    bpy.context.collection.objects.link(o)
    return o


SHOTS = {
    # name: (hour, camera loc, look at, lens, description)
    "aerial": (17.6, (-210, -170, 95), (30, 40, 0), 30, "Ridge Camp from the air at golden hour"),
    "deck": (18.1, (-35, 0, 0), (65, -148, 1), 28, "From the viewing deck across the river at sunset"),
    "night": (21.8, (35, 0, 0), (120, 0, 1), 30, "The askari walk: boardwalk lanterns at 21:48"),
}


def pick_device():
    """Cycles on the RTX card when Blender can see one (OptiX first), else the CPU. Same order as prep_animal.py."""
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
            try:
                prefs.compute_device_type = kind
            except TypeError:
                continue
            prefs.get_devices()
            if any(d.type == kind for d in prefs.devices):
                for d in prefs.devices:
                    d.use = d.type == kind
                return "GPU"
    except Exception as exc:  # no Cycles GPU support in this build
        print("GPU check failed:", exc)
    return "CPU"


def render_shot(name, out_dir, samples, res):
    hour, loc, look, lens, _ = SHOTS[name]
    bpy.ops.wm.read_factory_settings(use_empty=True)
    MATS.clear()
    rng = random.Random(SEED)
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    scene.cycles.device = pick_device()   # Shiv: always Cycles; the GPU on his PC, the CPU in the sandbox
    print(f"{name}: Cycles on the {scene.cycles.device}, {samples} samples")
    scene.cycles.samples = samples
    scene.cycles.use_denoising = True
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.image_settings.file_format = "PNG"
    scene.view_settings.view_transform = "AgX"
    scene.view_settings.look = "AgX - Medium High Contrast" if hour < 19 else "AgX - Base Contrast"
    night = hour >= 19.5
    make_ground(size=2400, step=6.0)
    water = bpy.data.meshes.new("Water")
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1200)
    bm.to_mesh(water)
    bm.free()
    wo = bpy.data.objects.new("Water", water)
    wo.location.z = -0.9
    bpy.context.collection.objects.link(wo)
    water.materials.append(mat_water())
    my = build_camp(rng, night=night)
    plains_herd(-40, river_y(-40) - RIVER_W / 2 - 140, 60, rng)
    elephant(160, river_y(160) - RIVER_W / 2 - 60, math.radians(160))
    elephant(172, river_y(172) - RIVER_W / 2 - 66, math.radians(150), 0.7)
    giraffe(-180, river_y(-180) - RIVER_W / 2 - 110, math.radians(30))
    for k, (hx, hh) in enumerate(((-20, 0.3), (-8, 2.2), (5, 1.0), (14, 3.0), (-30, 4.0))):
        hippo_in_water(hx, river_y(hx) + (k % 3 - 1) * 4, hh)
    elev, azim = set_sky(hour, strength=0.02 if night else 1.0)
    if night:  # moonlight: a faint, cool fill
        moon = bpy.data.lights.new("Moon", "SUN")
        moon.energy = 0.08
        moon.color = (0.6, 0.7, 1.0)
        mo = bpy.data.objects.new("Moon", moon)
        mo.rotation_euler = (math.radians(35), 0, math.radians(120))
        bpy.context.collection.objects.link(mo)
    # Camera heights: aerial is absolute; deck and night are eye height above the deck / boardwalk
    cl = list(loc)
    if name == "deck":
        cl[1] = river_y(cl[0]) + RIVER_W / 2 + 6
        cl[2] = ground_h(cl[0], cl[1] + 4) + 0.4 + 1.7
    elif name == "night":
        cl[1] = river_y(cl[0]) + RIVER_W / 2 + 32
        cl[2] = ground_h(cl[0], cl[1]) + 0.5 + 1.7
        look = (look[0], river_y(look[0]) + RIVER_W / 2 + 30, ground_h(look[0], cl[1]) + 1.5)
    scene.camera = camera("Cam_" + name, cl, look, lens)
    if night:
        scene.view_settings.exposure = 1.0  # fixed: night should stay dark, lit by lanterns, not adapted to day
    else:
        auto_expose(scene, out_dir, target=0.42)
    path = os.path.join(out_dir, "concept_%s.png" % name)
    scene.render.filepath = path
    bpy.ops.render.render(write_still=True)
    print("CONCEPT %s %s sun elev %.1f az %.1f -> %s" % (name, SHOTS[name][4], elev, azim, path))


def mean_brightness(path):
    img = bpy.data.images.load(path)
    px = list(img.pixels)
    bpy.data.images.remove(img)
    n = len(px) // 4
    return sum(0.2126 * px[i * 4] + 0.7152 * px[i * 4 + 1] + 0.0722 * px[i * 4 + 2] for i in range(n)) / max(1, n)


def auto_expose(scene, out_dir, target):
    """Eye adaptation, like Unreal's auto exposure: small previews, then nudge the exposure until the frame's mean
    brightness (after the AgX view transform) is near the target. Prints the final EV so a shot can be repeated."""
    keep = (scene.render.resolution_x, scene.render.resolution_y, scene.cycles.samples, scene.cycles.use_denoising)
    scene.render.resolution_x, scene.render.resolution_y = 192, 108
    scene.cycles.samples, scene.cycles.use_denoising = 4, False
    probe = os.path.join(out_dir, "_exposure_probe.png")
    scene.view_settings.exposure = 0.0
    for _ in range(4):
        scene.render.filepath = probe
        bpy.ops.render.render(write_still=True)
        m = mean_brightness(probe)
        if m <= 1e-4:
            scene.view_settings.exposure += 4.0
            continue
        step = math.log2(target / m) * 1.6  # AgX compresses: a bigger step than log2 alone
        if abs(step) < 0.1:
            break
        scene.view_settings.exposure = max(-12.0, min(8.0, scene.view_settings.exposure + step))
    os.remove(probe)
    (scene.render.resolution_x, scene.render.resolution_y, scene.cycles.samples, scene.cycles.use_denoising) = keep
    print("EXPOSURE %.2f EV" % scene.view_settings.exposure)


def main():
    argv = sys.argv[sys.argv.index("--") + 1:]
    out_dir = argv[0]
    samples = int(argv[argv.index("--samples") + 1]) if "--samples" in argv else 48
    res = tuple(int(v) for v in (argv[argv.index("--res") + 1] if "--res" in argv else "1600x900").split("x"))
    shots = (argv[argv.index("--shots") + 1] if "--shots" in argv else "aerial,deck,night").split(",")
    os.makedirs(out_dir, exist_ok=True)
    for s in shots:
        render_shot(s, out_dir, samples, res)


if __name__ == "__main__":
    main()
