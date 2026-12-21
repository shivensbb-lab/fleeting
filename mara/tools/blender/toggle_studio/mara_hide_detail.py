"""mara_hide_detail.py - add a realism detail layer on top of an animal's baked texture (TRELLIS / Hunyuan3D output).

  import mara_hide_detail as h
  h.add_detail(bpy.data.objects["elephant"], preset="elephant")      # or rhino, hippo, buffalo, croc, short_coat
AI mesh textures are flat: one colour per area, one roughness, no pores, no contact darkening.
This keeps the baked colour and adds, as separate named node groups you can switch off one by one:
  1 speckle      mid noise remapped 0.85-1.12, multiplied in (kills the flat CG look)
  2 cavity       AO darkening multiplied into colour, so folds read even in shade
  3 two-stage bump  large folds/wrinkles, then fine grain chained into it (fine << large)
  4 micro detail that fades with camera distance (full under ~2 m, gone past ~25 m: close-ups gain pores,
    wides do not shimmer)
  5 roughness from noise, never one number (dry dusty hide 0.75-0.95, wet hippo/croc 0.25-0.6)
  6 mud/dust: Mara red-brown dust on the lower body and up-facing back (elephants dust-bathe)
Fur is NOT covered here: short coats (lion, impala, zebra, wildebeest) get preset short_coat as a base under
Blender hair curves; mane and long fur stay a separate job (doc 20 section 6).
"""
# Bump "Distance" defaults to 0.001 in Blender 4.5: always set it in metres or the bump is invisible.
# ShaderNodeMix (RGBA): colour sockets are inputs[6] (A), inputs[7] (B), outputs[2]; the name "A" finds the float socket.
import bpy

PRESETS = {  # wrinkle scale, wrinkle strength, fine strength, rough lo/hi, dust amount, wet
    "elephant":   (6.0, 0.55, 0.12, 0.80, 0.95, 0.65, False),
    "rhino":      (4.0, 0.40, 0.10, 0.75, 0.92, 0.50, False),
    "buffalo":    (8.0, 0.25, 0.10, 0.70, 0.90, 0.55, False),
    "hippo":      (3.0, 0.20, 0.06, 0.25, 0.55, 0.35, True),
    "croc":       (12.0, 0.45, 0.10, 0.30, 0.65, 0.30, True),
    "short_coat": (30.0, 0.05, 0.04, 0.70, 0.88, 0.35, False),
}
DUST = (0.40, 0.23, 0.14, 1.0)   # Mara soil

def _base_color_link(nt, bsdf):
    for l in nt.links:
        if l.to_socket == bsdf.inputs["Base Color"]:
            return l.from_socket
    return None

def add_detail(ob, preset="elephant", mat_index=0):
    ws, wstr, fstr, rlo, rhi, dust_amt, wet = PRESETS[preset]
    mat = ob.material_slots[mat_index].material if ob.material_slots else None
    if mat is None:
        mat = bpy.data.materials.new(ob.name + "_hide"); ob.data.materials.append(mat)
    mat.use_nodes = True
    nt = mat.node_tree; N, L = nt.nodes, nt.links
    bsdf = next(n for n in N if n.type == 'BSDF_PRINCIPLED')
    src = _base_color_link(nt, bsdf)
    if src is None:
        rgb = N.new("ShaderNodeRGB"); rgb.outputs[0].default_value = bsdf.inputs["Base Color"].default_value[:]
        src = rgb.outputs[0]
    def node(t, label, **inputs):
        n = N.new(t); n.label = n.name = f"MARA_{label}"
        for k, v in inputs.items(): n.inputs[k].default_value = v
        return n
    # 1 speckle
    sp = node("ShaderNodeTexNoise", "speckle_noise", Scale=55.0, Detail=4.0)
    spr = node("ShaderNodeMapRange", "speckle_range"); spr.inputs[3].default_value = 0.85; spr.inputs[4].default_value = 1.12
    L.new(sp.outputs["Fac"], spr.inputs[0])
    # 2 cavity
    ao = node("ShaderNodeAmbientOcclusion", "cavity_ao"); ao.inputs["Distance"].default_value = 0.15
    aor = node("ShaderNodeMapRange", "cavity_range"); aor.inputs[3].default_value = 0.5; aor.inputs[4].default_value = 1.0
    L.new(ao.outputs["AO"], aor.inputs[0])
    m1 = node("ShaderNodeMix", "speckle_mul"); m1.data_type = 'RGBA'; m1.blend_type = 'MULTIPLY'; m1.inputs["Factor"].default_value = 1
    L.new(src, m1.inputs[6]); L.new(spr.outputs[0], m1.inputs[7])
    m2 = node("ShaderNodeMix", "cavity_mul"); m2.data_type = 'RGBA'; m2.blend_type = 'MULTIPLY'; m2.inputs["Factor"].default_value = 1
    L.new(m1.outputs[2], m2.inputs[6]); L.new(aor.outputs[0], m2.inputs[7])
    # 6 dust: low body + up-facing back, broken by noise
    geo = node("ShaderNodeNewGeometry", "geo")
    sep = node("ShaderNodeSeparateXYZ", "nrm_xyz"); L.new(geo.outputs["Normal"], sep.inputs[0])
    tc = node("ShaderNodeTexCoord", "coords")
    sepp = node("ShaderNodeSeparateXYZ", "pos_xyz"); L.new(tc.outputs["Object"], sepp.inputs[0])
    low = node("ShaderNodeMapRange", "dust_low"); low.inputs[1].default_value = 0.6; low.inputs[2].default_value = 0.0
    L.new(sepp.outputs["Z"], low.inputs[0])          # object-space height: 1 near the feet, 0 above ~0.6
    up = node("ShaderNodeMapRange", "dust_up"); up.inputs[1].default_value = 0.6; up.inputs[2].default_value = 0.95
    L.new(sep.outputs["Z"], up.inputs[0])
    both = node("ShaderNodeMath", "dust_union"); both.operation = 'MAXIMUM'
    L.new(low.outputs[0], both.inputs[0]); L.new(up.outputs[0], both.inputs[1])
    dn = node("ShaderNodeTexNoise", "dust_noise", Scale=3.5, Detail=6.0)
    dm = node("ShaderNodeMath", "dust_mask"); dm.operation = 'MULTIPLY'
    L.new(both.outputs[0], dm.inputs[0]); L.new(dn.outputs["Fac"], dm.inputs[1])
    da = node("ShaderNodeMath", "dust_amount"); da.operation = 'MULTIPLY'; da.inputs[1].default_value = dust_amt
    L.new(dm.outputs[0], da.inputs[0])
    m3 = node("ShaderNodeMix", "dust_mix"); m3.data_type = 'RGBA'; m3.inputs[7].default_value = DUST
    L.new(da.outputs[0], m3.inputs["Factor"]); L.new(m2.outputs[2], m3.inputs[6])
    L.new(m3.outputs[2], bsdf.inputs["Base Color"])
    # 5 roughness (dust is drier/rougher)
    rn = node("ShaderNodeTexNoise", "rough_noise", Scale=8.0, Detail=5.0)
    rr = node("ShaderNodeMapRange", "rough_range"); rr.inputs[3].default_value = rlo; rr.inputs[4].default_value = rhi
    L.new(rn.outputs["Fac"], rr.inputs[0])
    rmax = node("ShaderNodeMath", "rough_dust"); rmax.operation = 'MAXIMUM'
    L.new(rr.outputs[0], rmax.inputs[0]); L.new(da.outputs[0], rmax.inputs[1])
    L.new(rmax.outputs[0], bsdf.inputs["Roughness"])
    # 3 two-stage bump + 4 distance-faded micro
    wr = node("ShaderNodeTexVoronoi", "wrinkle_cells"); wr.feature = 'DISTANCE_TO_EDGE'; wr.inputs["Scale"].default_value = ws
    b1 = node("ShaderNodeBump", "bump_large"); b1.inputs["Strength"].default_value = wstr; b1.inputs["Distance"].default_value = 0.03; b1.invert = True
    L.new(wr.outputs["Distance"], b1.inputs["Height"])
    fg = node("ShaderNodeTexNoise", "grain_noise", Scale=ws * 12, Detail=8.0)
    b2 = node("ShaderNodeBump", "bump_fine"); b2.inputs["Strength"].default_value = fstr; b2.inputs["Distance"].default_value = 0.004
    L.new(fg.outputs["Fac"], b2.inputs["Height"]); L.new(b1.outputs["Normal"], b2.inputs["Normal"])
    cam = node("ShaderNodeCameraData", "cam")
    fade = node("ShaderNodeMapRange", "micro_fade"); fade.inputs[1].default_value = 2.0; fade.inputs[2].default_value = 25.0
    fade.inputs[3].default_value = 1.0; fade.inputs[4].default_value = 0.0
    L.new(cam.outputs["View Distance"], fade.inputs[0])
    pores = node("ShaderNodeTexVoronoi", "pores"); pores.inputs["Scale"].default_value = ws * 60
    mstr = node("ShaderNodeMath", "micro_strength"); mstr.operation = 'MULTIPLY'; mstr.inputs[1].default_value = 0.08
    L.new(fade.outputs[0], mstr.inputs[0])
    b3 = node("ShaderNodeBump", "bump_micro"); b3.inputs["Distance"].default_value = 0.002
    L.new(mstr.outputs[0], b3.inputs["Strength"]); L.new(pores.outputs["Distance"], b3.inputs["Height"])
    L.new(b2.outputs["Normal"], b3.inputs["Normal"])
    L.new(b3.outputs["Normal"], bsdf.inputs["Normal"])
    if wet and "Coat Weight" in bsdf.inputs:
        bsdf.inputs["Coat Weight"].default_value = 0.25; bsdf.inputs["Coat Roughness"].default_value = 0.2
    return mat

def toggle(mat, layer, on):
    """Bisect a look problem: switch one layer off (speckle_mul, cavity_mul, dust_mix, bump_micro, ...)."""
    n = mat.node_tree.nodes.get(f"MARA_{layer}")
    if n: n.mute = not on
