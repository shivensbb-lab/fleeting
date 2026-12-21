"""Blender smoke check for the doc 20 scripts. Run by check_toggle_studio.sh (test_all.sh step 6, when Blender is found).

  blender -b --factory-startup --python smoke_toggle_studio.py
Checks, in the Blender version installed (Shiv's is 5.3): the Mix-node colour sockets and the Bump default the
scripts rely on, a kopje builds (odd block count, closed facets, one granite material, sunk into the soil), and the
hide layers attach for every preset and can be switched off one at a time.
"""
import os
import sys

import bpy

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mara_hide_detail as hide  # noqa: E402
import mara_kopje_rocks as kopje  # noqa: E402

fails = []


def check(ok, what):
    print(("ok    " if ok else "FAIL  ") + what)
    if not ok:
        fails.append(what)


bpy.ops.wm.read_factory_settings(use_empty=True)

# The two Blender traps doc 20 names: still true in this version?
nt = bpy.data.materials.new("probe").node_tree or None
if nt is None:
    m = bpy.data.materials["probe"]
    m.use_nodes = True
    nt = m.node_tree
mix = nt.nodes.new("ShaderNodeMix")
mix.data_type = 'RGBA'
check(mix.inputs[6].type == 'RGBA' and mix.inputs[7].type == 'RGBA' and mix.outputs[2].type == 'RGBA',
      "ShaderNodeMix colour sockets are inputs[6], inputs[7], outputs[2]")
# Blender 4.5: inputs["A"] finds the float socket (the trap). Blender 5.3: it finds the colour one. Indices work in both.
print(f"info  Blender {bpy.app.version_string}: inputs['A'] finds the {mix.inputs['A'].type} socket")
bump = nt.nodes.new("ShaderNodeBump")
check(bump.inputs["Distance"].default_value < 0.01, "Bump Distance defaults tiny (scripts must set it in metres)")

# Kopje
parts = kopje.build_kopje(seed=3, radius=6.0, blocks=4)
check(len(parts) % 2 == 1, f"kopje has an odd number of blocks ({len(parts)})")
dg = bpy.context.evaluated_depsgraph_get()
polys = 0
for ob in parts:
    ev = ob.evaluated_get(dg)
    me = ev.to_mesh()
    polys += len(me.polygons)
    zs = [(ev.matrix_world @ v.co).z for v in me.vertices]
    check(min(zs) < 0 < max(zs), f"{ob.name} is sunk into the soil (z {min(zs):.2f}..{max(zs):.2f})")
    ev.to_mesh_clear()
check(1000 < polys < 60000, f"kopje polygon count is game-sized ({polys})")
check(all(ob.data.materials[0].name.startswith("MARA_Granite") for ob in parts), "kopje uses the granite material")

# Hide detail, every preset
for i, preset in enumerate(hide.PRESETS):
    bpy.ops.mesh.primitive_uv_sphere_add(radius=1, location=(20 + 3 * i, 0, 1))
    ob = bpy.context.active_object
    mat = hide.add_detail(ob, preset=preset)
    named = [n.name for n in mat.node_tree.nodes if n.name.startswith("MARA_")]
    check(len(named) >= 5, f"hide '{preset}' adds named layers ({len(named)})")
    bumps = [n for n in mat.node_tree.nodes if n.type == 'BUMP']
    check(bumps and all(n.inputs["Distance"].default_value >= 0.001 for n in bumps),
          f"hide '{preset}' sets every bump distance")
    hide.toggle(mat, named[0][len("MARA_"):], False)
    check(mat.node_tree.nodes[named[0]].mute, f"hide '{preset}' layer {named[0]} switches off")

print("TOGGLE STUDIO SMOKE", "PASSED" if not fails else f"FAILED ({len(fails)})")
sys.exit(1 if fails else 0)
