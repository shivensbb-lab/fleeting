"""mara_kopje_rocks.py - granite kopjes and boulders for the Mara savanna, built like rock, not noise blobs.

Use inside Blender 4.5 (Python console, blender-mcp execute_blender_code, or background):
  import mara_kopje_rocks as k; k.build_kopje(seed=3, location=(0,0,0), radius=6.0)
Method (Toggle Studio environments, adapted to granite kopjes instead of sea stacks):
  1 block -> random planar fracture cuts (keep one side) -> facets
  2 voxel remesh (voxel ~ max(0.07, 0.022 * radius))
  3 layered Displace: crackle-like (0.2 r), squashed strata / exfoliation sheets (0.1 r), fine clouds
  4 planar Decimate to flatten faces back into facets
  5 fuse several blocks per kopje, odd-numbered group, one hero stack, satellites shrinking outward,
    each sunk 15-40% into the soil so nothing floats
Material: slope-based colour (dusty red-brown tops from Mara soil, grey-pink granite faces), AO cavity,
lichen patches (pale green/orange) by noise on up-facing faces, three bump scales, roughness 0.7-0.9.
Everything is code; no downloaded assets. Tune by render against a real kopje photo.
"""
# Bump "Distance" defaults to 0.001 in Blender 4.5: always set it in metres or the bump is invisible.
# ShaderNodeMix (RGBA): colour sockets are inputs[6] (A), inputs[7] (B), outputs[2]; the name "A" finds the float socket.
import bpy, bmesh, math, random
from mathutils import Vector

def _fracture_block(name, size, rng, cuts=9):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    for v in bm.verts:
        v.co.x *= size[0]; v.co.y *= size[1]; v.co.z *= size[2]
    for _ in range(cuts):
        n = Vector((rng.uniform(-1, 1), rng.uniform(-1, 1), rng.uniform(-0.6, 1.0))).normalized()
        d = rng.uniform(0.25, 0.45) * min(size)
        geom = bm.verts[:] + bm.edges[:] + bm.faces[:]
        res = bmesh.ops.bisect_plane(bm, geom=geom, plane_co=n * d, plane_no=n, clear_outer=True)
        edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
        if edges:
            bmesh.ops.edgenet_fill(bm, edges=edges)  # cap the cut so the block stays closed
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me); bm.free()
    ob = bpy.data.objects.new(name, me)
    bpy.context.collection.objects.link(ob)
    return ob

def _tex(name, kind, size, rng, **kw):
    t = bpy.data.textures.new(name, kind)
    if hasattr(t, "noise_scale"): t.noise_scale = size
    for k, v in kw.items():
        if hasattr(t, k): setattr(t, k, v)
    return t

def _shape(ob, radius, rng):
    m = ob.modifiers.new("remesh", 'REMESH'); m.mode = 'VOXEL'; m.voxel_size = max(0.07, 0.022 * radius)
    d1 = ob.modifiers.new("crackle", 'DISPLACE')
    d1.texture = _tex(ob.name + "_vor", 'VORONOI', 0.55 * radius, rng, distance_metric='DISTANCE')
    d1.strength = 0.2 * radius * 0.6; d1.mid_level = 0.5
    d2 = ob.modifiers.new("strata", 'DISPLACE')
    t2 = _tex(ob.name + "_str", 'CLOUDS', 0.35 * radius, rng, noise_depth=1)
    d2.texture = t2; d2.strength = 0.1 * radius * 0.5; d2.texture_coords = 'OBJECT'
    emp = bpy.data.objects.new(ob.name + "_strata_axis", None)
    bpy.context.collection.objects.link(emp); emp.scale = (1, 1, 0.18); emp.parent = ob  # squash vertically -> sheets
    d2.texture_coords_object = emp
    d3 = ob.modifiers.new("fine", 'DISPLACE')
    d3.texture = _tex(ob.name + "_fine", 'CLOUDS', 0.08 * radius, rng, noise_depth=3); d3.strength = 0.012 * radius
    dec = ob.modifiers.new("facets", 'DECIMATE'); dec.decimate_type = 'DISSOLVE'; dec.angle_limit = math.radians(4.5)
    ob.modifiers.new("ws", 'WEIGHTED_NORMAL')

def granite_material(name="MARA_Granite"):
    if name in bpy.data.materials: return bpy.data.materials[name]
    mat = bpy.data.materials.new(name); mat.use_nodes = True
    nt = mat.node_tree; N = nt.nodes; L = nt.links
    bsdf = N["Principled BSDF"]
    geo = N.new("ShaderNodeNewGeometry")
    sep = N.new("ShaderNodeSeparateXYZ"); L.new(geo.outputs["Normal"], sep.inputs[0])
    up = N.new("ShaderNodeMapRange"); up.inputs[1].default_value = 0.55; up.inputs[2].default_value = 0.9
    L.new(sep.outputs["Z"], up.inputs[0])                       # 0 on faces, 1 on tops
    big = N.new("ShaderNodeTexNoise"); big.inputs["Scale"].default_value = 0.6; big.inputs["Detail"].default_value = 6
    tones = N.new("ShaderNodeValToRGB")                         # granite: grey-pink to warm grey
    tones.color_ramp.elements[0].color = (0.16, 0.135, 0.12, 1); tones.color_ramp.elements[1].color = (0.34, 0.29, 0.26, 1)
    L.new(big.outputs["Fac"], tones.inputs[0])
    dust = N.new("ShaderNodeMix"); dust.data_type = 'RGBA'; dust.inputs[7].default_value = (0.42, 0.24, 0.15, 1)  # Mara red-brown soil
    L.new(up.outputs[0], dust.inputs["Factor"]); L.new(tones.outputs[0], dust.inputs[6])
    lich_n = N.new("ShaderNodeTexNoise"); lich_n.inputs["Scale"].default_value = 3.0; lich_n.inputs["Detail"].default_value = 8
    lich_m = N.new("ShaderNodeMapRange"); lich_m.inputs[1].default_value = 0.62; lich_m.inputs[2].default_value = 0.68
    L.new(lich_n.outputs["Fac"], lich_m.inputs[0])
    lich_up = N.new("ShaderNodeMath"); lich_up.operation = 'MULTIPLY'
    L.new(lich_m.outputs[0], lich_up.inputs[0]); L.new(up.outputs[0], lich_up.inputs[1])
    lich = N.new("ShaderNodeMix"); lich.data_type = 'RGBA'; lich.inputs[7].default_value = (0.55, 0.52, 0.36, 1)
    L.new(lich_up.outputs[0], lich.inputs["Factor"]); L.new(dust.outputs[2], lich.inputs[6])
    speck = N.new("ShaderNodeTexNoise"); speck.inputs["Scale"].default_value = 40
    speck_r = N.new("ShaderNodeMapRange"); speck_r.inputs[3].default_value = 0.8; speck_r.inputs[4].default_value = 1.15
    L.new(speck.outputs["Fac"], speck_r.inputs[0])
    ao = N.new("ShaderNodeAmbientOcclusion"); ao.inputs["Distance"].default_value = 0.6
    cav = N.new("ShaderNodeMapRange"); cav.inputs[3].default_value = 0.45; cav.inputs[4].default_value = 1.0
    L.new(ao.outputs["AO"], cav.inputs[0])
    m1 = N.new("ShaderNodeMix"); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; m1.inputs["Factor"].default_value = 1
    L.new(lich.outputs[2], m1.inputs[6]); L.new(speck_r.outputs[0], m1.inputs[7])
    m2 = N.new("ShaderNodeMix"); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs["Factor"].default_value = 1
    L.new(m1.outputs[2], m2.inputs[6]); L.new(cav.outputs[0], m2.inputs[7])
    L.new(m2.outputs[2], bsdf.inputs["Base Color"])
    rough = N.new("ShaderNodeMapRange"); rough.inputs[3].default_value = 0.7; rough.inputs[4].default_value = 0.92
    L.new(big.outputs["Fac"], rough.inputs[0]); L.new(rough.outputs[0], bsdf.inputs["Roughness"])
    # three bump scales, each its own noise (one noise, one job)
    prev = None
    for sc, st, dist in ((1.2, 0.35, 0.15), (9.0, 0.18, 0.03), (60.0, 0.06, 0.006)):
        n = N.new("ShaderNodeTexNoise"); n.inputs["Scale"].default_value = sc; n.inputs["Detail"].default_value = 10
        b = N.new("ShaderNodeBump"); b.inputs["Strength"].default_value = st; b.inputs["Distance"].default_value = dist
        L.new(n.outputs["Fac"], b.inputs["Height"])
        if prev: L.new(prev.outputs["Normal"], b.inputs["Normal"])
        prev = b
    L.new(prev.outputs["Normal"], bsdf.inputs["Normal"])
    return mat

def build_kopje(seed=1, location=(0, 0, 0), radius=6.0, blocks=5, apply=False):
    """One kopje: an odd number of fused blocks, hero first, satellites shrinking outward, all sunk into soil."""
    rng = random.Random(seed)
    blocks = blocks if blocks % 2 else blocks + 1
    mat = granite_material()
    parts = []
    for i in range(blocks):
        s = radius * (1.0 if i == 0 else rng.uniform(0.45, 0.8) * (0.9 ** i))
        size = (s * rng.uniform(0.8, 1.2), s * rng.uniform(0.7, 1.1), s * rng.uniform(0.55, 0.9))
        ob = _fracture_block(f"Kopje{seed}_b{i}", size, rng)
        ang = rng.uniform(0, math.tau); dist = 0 if i == 0 else radius * rng.uniform(0.6, 1.15)
        sink = rng.uniform(0.15, 0.40)
        ob.location = (location[0] + math.cos(ang) * dist, location[1] + math.sin(ang) * dist,
                       location[2] + size[2] * (1 - 2 * sink))
        ob.rotation_euler = (rng.uniform(-0.15, 0.15), rng.uniform(-0.15, 0.15), rng.uniform(0, math.tau))
        _shape(ob, s, rng)
        ob.data.materials.append(mat)
        parts.append(ob)
    if apply:
        for ob in parts:
            bpy.context.view_layer.objects.active = ob
            for m in list(ob.modifiers):
                bpy.ops.object.modifier_apply(modifier=m.name)
    return parts

if __name__ == "__main__":
    build_kopje(seed=3)
