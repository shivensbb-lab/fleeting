"""Builds a stand-in "generated" animal for testing prep_animal.py: a high-poly zebra-like quadruped made of
overlapping parts (like a generator's output), facing +X, with stripes AND fake painted lighting in its colours
(top bright, belly dark), exported as GLB.

  blender -b -P mara/tools/blender/make_test_animal.py -- out.glb
"""
import math
import sys

import bmesh
import bpy
import numpy as np
from mathutils import Vector


def part(kind, loc, scale, rot=(0, 0, 0)):
    if kind == "sphere":
        bpy.ops.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, location=loc, rotation=rot)
    else:
        bpy.ops.mesh.primitive_cylinder_add(vertices=64, location=loc, rotation=rot)
    o = bpy.context.active_object
    o.scale = scale
    return o


def main(out):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    parts = [
        part("sphere", (0, 0, 1.0), (0.75, 0.32, 0.34)),                          # body
        part("sphere", (0.75, 0, 1.35), (0.28, 0.13, 0.32), (0, math.radians(35), 0)),  # neck
        part("sphere", (1.0, 0, 1.55), (0.25, 0.1, 0.12), (0, math.radians(-30), 0)),   # head
        part("sphere", (-0.8, 0, 1.0), (0.3, 0.04, 0.04), (0, math.radians(40), 0)),    # tail
    ]
    for x in (0.5, -0.5):
        for y in (0.17, -0.17):
            parts.append(part("cyl", (x, y, 0.42), (0.06, 0.06, 0.45)))           # legs
    bpy.ops.object.select_all(action="SELECT")
    bpy.context.view_layer.objects.active = parts[0]
    bpy.ops.object.join()
    o = bpy.context.active_object
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    m = o.modifiers.new("sub", "SUBSURF")
    m.levels = 1
    bpy.ops.object.modifier_apply(modifier=m.name)

    for poly in o.data.polygons:  # smooth shading, like a generator's output (flat facets would bake as streaks)
        poly.use_smooth = True

    # Stripes along the body, times a fake top-down light: what a generator's texture looks like.
    me = o.data
    attr = me.color_attributes.new("Col", "FLOAT_COLOR", "POINT")
    co = np.array([v.co[:] for v in me.vertices])
    nz = np.array([v.normal.z for v in me.vertices])
    stripes = (np.sin(co[:, 0] * 2 * np.pi * 5 + co[:, 2] * 3) > 0).astype(float)
    albedo = 0.06 + 0.74 * stripes
    light = 0.35 + 0.65 * np.clip(nz * 0.8 + 0.3, 0, 1)
    c = albedo * light
    attr.data.foreach_set("color", np.stack([c, c, c, np.ones_like(c)], 1).ravel().astype(np.float32))
    me.color_attributes.active_color = attr

    mat = bpy.data.materials.new("Painted")
    mat.use_nodes = True
    nt = mat.node_tree
    ca = nt.nodes.new("ShaderNodeVertexColor")
    ca.layer_name = "Col"
    nt.links.new(ca.outputs["Color"], nt.nodes["Principled BSDF"].inputs["Base Color"])
    me.materials.append(mat)
    print("test animal triangles:", sum(len(p.vertices) - 2 for p in me.polygons))
    bpy.ops.export_scene.gltf(filepath=out, export_format="GLB", use_selection=False)


if __name__ == "__main__":
    main(sys.argv[sys.argv.index("--") + 1])
