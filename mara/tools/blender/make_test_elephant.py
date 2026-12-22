"""Builds a stand-in elephant for testing rig_elephant.py: one closed skin with a trunk, big thin ears, tusks and a
tail in roughly the right places. It tests the rig script only; it is not the game model (TRELLIS makes that).

  blender -b -P mara/tools/blender/make_test_elephant.py -- out.fbx [--curl]     (--curl: trunk tip curls forward)
"""
import math
import sys

import bpy
from mathutils import Vector


def ball(loc, r, scale=(1, 1, 1), rot=(0, 0, 0)):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32, ring_count=16, location=loc, rotation=rot, radius=r)
    bpy.context.active_object.scale = scale


def tube(points, r0, r1):
    pts = [Vector(p) for p in points]
    total = sum((b - a).length for a, b in zip(pts, pts[1:]))
    done = 0.0
    for a, b in zip(pts, pts[1:]):
        seg = (b - a).length
        n = max(2, int(seg / 0.025))
        for i in range(n + 1):
            r = r0 + (r1 - r0) * (done + seg * i / n) / total
            bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=2, radius=r, location=a.lerp(b, i / n))
        done += seg


def main(out, curl):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    ball((0, 0.25, 2.05), 1, (0.78, 1.45, 0.86))                     # barrel
    ball((0, 1.2, 2.05), 1, (0.66, 0.7, 0.8))                        # rump
    ball((0, -1.0, 2.2), 1, (0.55, 0.75, 0.68))                      # shoulders and neck
    ball((0, -1.75, 2.5), 1, (0.42, 0.5, 0.58))                      # head
    for s in (1, -1):
        tube([(0.42 * s, -0.75, 1.9), (0.42 * s, -0.8, 1.0), (0.42 * s, -0.8, 0.2)], 0.3, 0.21)
        tube([(0.42 * s, 1.25, 1.9), (0.42 * s, 1.2, 1.0), (0.42 * s, 1.35, 0.2)], 0.36, 0.2)
        for y in (-0.82, 1.32):
            ball((0.42 * s, y, 0.12), 1, (0.23, 0.25, 0.14))         # feet
        ball((0.72 * s, -1.2, 2.35), 1, (0.045, 0.6, 0.72), (0, 0, math.radians(-40 * s)))   # ears, held out
        tube([(0.24 * s, -2.05, 2.1), (0.28 * s, -2.4, 1.75), (0.3 * s, -2.8, 1.65)], 0.07, 0.035)   # tusks
    trunk = [(0, -2.05, 2.35), (0, -2.35, 1.9), (0, -2.42, 1.3), (0, -2.38, 0.7), (0, -2.4, 0.42)]
    if curl:
        trunk = trunk[:4] + [(0, -2.5, 0.45), (0, -2.75, 0.38), (0, -2.95, 0.55)]
    tube(trunk, 0.24, 0.07)
    tube([(0, 1.85, 2.3), (0, 2.02, 1.9), (0, 2.02, 1.2)], 0.07, 0.035)
    bpy.ops.object.select_all(action="SELECT")
    o = bpy.context.view_layer.objects.active = bpy.context.selected_objects[0]
    bpy.ops.object.join()
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    m = o.modifiers.new("skin", "REMESH")
    m.mode, m.voxel_size = "VOXEL", 0.025
    s = o.modifiers.new("smooth", "SMOOTH")
    s.iterations = 3
    d = o.modifiers.new("dec", "DECIMATE")
    d.ratio = 0.16
    for name in ("skin", "smooth", "dec"):
        bpy.ops.object.modifier_apply(modifier=name)
    low = min(v.co.z for v in o.data.vertices)
    for v in o.data.vertices:
        v.co.z -= low
    print("test elephant triangles:", sum(len(p.vertices) - 2 for p in o.data.polygons))
    bpy.ops.export_scene.fbx(filepath=out, use_selection=True, object_types={"MESH"})


if __name__ == "__main__":
    args = sys.argv[sys.argv.index("--") + 1:]
    main(args[0], "--curl" in args)
