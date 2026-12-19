"""MARA one-click animal prep (free route: Blender only).

Turns a generated or sculpted high-poly animal into an Unreal-ready game mesh:

  import -> clean -> scale/face forward -> game mesh (QuadriFlow) -> UVs -> bake colour/normal/AO from the high-poly
  -> de-light the colour map -> Unreal maps (DirectX normal, packed ORM) -> FBX -> report with pass/fail gates

Run (Blender 4.5 LTS or newer, nothing else needed):
  blender -b -P mara/tools/blender/prep_animal.py -- --in zebra_sculpt.glb --out out/Zebra --name Zebra \
      --height-m 1.45 --forward +x --tris 45000 --tex 4096

Exit code 0 only if every gate passes; the report (prep_report.json) says which failed and why.
Rigging is the next step (Rigify / shared family skeletons), not this script.
"""
import argparse
import json
import math
import os
import sys
import time

import bmesh
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import texture_ops as tx  # noqa: E402

FORWARD_TO_ROT_Z = {"-y": 0.0, "+x": -90.0, "+y": 180.0, "-x": 90.0}  # rotate so the animal faces Blender -Y


def parse_args(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--in", dest="src", required=True, help="high-poly model: .glb/.gltf/.fbx/.obj/.ply")
    p.add_argument("--out", required=True, help="output folder")
    p.add_argument("--name", required=True, help="species asset name, e.g. Zebra (files become SM_Zebra, T_Zebra_*)")
    p.add_argument("--height-m", type=float, required=True, help="real height of the whole model in metres")
    p.add_argument("--forward", default="-y", choices=sorted(FORWARD_TO_ROT_Z), help="direction the input faces")
    p.add_argument("--tris", type=int, default=45000, help="target triangles for the game mesh")
    p.add_argument("--min-tris", type=int, default=None, help="gate, default 60%% of --tris")
    p.add_argument("--max-tris", type=int, default=80000, help="gate (performance-optimization: 30-80k hero animal)")
    p.add_argument("--tex", type=int, default=4096, help="texture size (square, power of two)")
    p.add_argument("--samples", type=int, default=16, help="Cycles samples for AO bake")
    p.add_argument("--device", default="auto", choices=("auto", "gpu", "cpu"),
                   help="bake on the GPU (OptiX/CUDA/HIP...) if one is found; auto falls back to CPU")
    p.add_argument("--delight-strength", type=float, default=1.0, help="0..1; lower for countershaded species")
    p.add_argument("--ao-strength", type=float, default=0.5, help="how much baked AO is divided out of colour")
    p.add_argument("--roughness", type=float, default=0.78, help="base roughness (hide/fur)")
    p.add_argument("--min-texel", type=float, default=512.0, help="gate: texels per metre on the colour map")
    p.add_argument("--max-lighting", type=float, default=0.05, help="gate: lighting score left in the colour map")
    a = p.parse_args(argv)
    if a.tex & (a.tex - 1):
        p.error("--tex must be a power of two")
    a.min_tris = a.min_tris or int(a.tris * 0.6)
    return a


# ---------------------------------------------------------------------------------------------------- scene helpers
def reset_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene
    s.unit_settings.system = "METRIC"
    s.unit_settings.scale_length = 1.0


def import_any(path):
    ext = os.path.splitext(path)[1].lower()
    before = set(bpy.data.objects)
    if ext in (".glb", ".gltf"):
        bpy.ops.import_scene.gltf(filepath=path)
    elif ext == ".fbx":
        bpy.ops.import_scene.fbx(filepath=path)
    elif ext == ".obj":
        bpy.ops.wm.obj_import(filepath=path)
    elif ext == ".ply":
        bpy.ops.wm.ply_import(filepath=path)
    else:
        raise SystemExit(f"unsupported input type {ext}")
    meshes = [o for o in bpy.data.objects if o not in before and o.type == "MESH"]
    if not meshes:
        raise SystemExit("no mesh found in " + path)
    return meshes


def select_only(objs, active):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


def join_and_apply(meshes):
    for o in bpy.data.objects:  # unparent so transforms bake in correctly
        if o.parent is not None:
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
    select_only(meshes, meshes[0])
    if len(meshes) > 1:
        bpy.ops.object.join()
    src = bpy.context.view_layer.objects.active
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    for o in [o for o in bpy.data.objects if o is not src]:
        bpy.data.objects.remove(o, do_unlink=True)
    src.name = "HighPoly"
    return src


def clean_mesh(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    size = max(obj.dimensions) or 1.0
    bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=size * 1e-5)
    loose = [v for v in bm.verts if not v.link_faces]
    bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bm.to_mesh(obj.data)
    bm.free()
    obj.data.update()


def orient_and_scale(obj, forward, height_m):
    # Rotate the mesh data, not the object: importers (glTF) leave objects in quaternion mode, where setting
    # rotation_euler silently does nothing and the animal would keep facing the wrong way.
    obj.data.transform(Matrix.Rotation(math.radians(FORWARD_TO_ROT_Z[forward]), 4, "Z"))
    pts = np.array([v.co[:] for v in obj.data.vertices])
    lo, hi = pts.min(0), pts.max(0)
    s = height_m / max(hi[2] - lo[2], 1e-9)
    centre = Vector(((lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2, lo[2]))  # origin: on the ground, under the middle
    obj.data.transform(Matrix.Scale(s, 4) @ Matrix.Translation(-centre))
    obj.data.update()


def ensure_material(obj):
    if not obj.data.materials or all(m is None for m in obj.data.materials):
        m = bpy.data.materials.new("HighPolyGrey")
        m.use_nodes = True
        obj.data.materials.clear()
        obj.data.materials.append(m)


# ------------------------------------------------------------------------------------------------- game mesh + UVs
def triangle_count(obj):
    return sum(len(p.vertices) - 2 for p in obj.data.polygons)


def _bvh(obj):
    me = obj.data
    return BVHTree.FromPolygons([v.co.copy() for v in me.vertices], [tuple(p.vertices) for p in me.polygons])


def shape_error(src, low, samples=20000):
    """Two-way distance between the game mesh and the high-poly (metres): game-mesh verts to the high surface, and
    high-poly verts (sampled) to the game surface. The second catches thin parts (legs, tails, ears) that collapsed;
    it only counts high-poly points outside the game mesh, because hidden inner surfaces (overlapping sculpt parts,
    which the voxel shell rightly removes) are not part of the visible shape."""
    hb, lb = _bvh(src), _bvh(low)
    d1 = np.array([hb.find_nearest(v.co)[3] for v in low.data.vertices])
    verts = src.data.vertices
    d2 = []
    for i in range(0, len(verts), max(1, len(verts) // samples)):
        co = verts[i].co
        loc, normal, _, dist = lb.find_nearest(co)
        if loc is not None and (co - loc).dot(normal) > 0:
            d2.append(dist)
    d = np.concatenate([d1, np.array(d2)])
    return float(np.percentile(d, 99)), float(np.percentile(d, 99.9))  # 99.9th, not max: ignores stray inner points


def make_game_mesh(src, target_tris, height_m):
    """Game mesh from the high-poly. Quads (QuadriFlow) are preferred because their edge loops bend well, but only if
    the shape survives; otherwise a voxel shell decimated to the budget (triangles, keeps thin legs).

    A watertight voxel shell comes first: generated meshes often have holes and self-intersections. Blender's
    QuadriFlow (5.3.1) refuses many clean, manifold shells with "needs to be manifold" (the solver failing on some
    inputs: a test sphere passed at voxel 0.03 and 0.01 but not 0.02), and on animals it starves thin parts (legs got
    2% of the faces for 15% of the surface). So several shells are tried and each result is measured.
    """
    low = src.copy()
    low.data = src.data.copy()
    low.name = "GameMesh"
    bpy.context.collection.objects.link(low)
    low.data.materials.clear()
    select_only([low], low)
    area = sum(p.area for p in low.data.polygons)
    base_voxel = max(math.sqrt(area / (target_tris * 8.0)), 1e-4)
    original = low.data.copy()
    limit_p99, limit_max = 0.003 * height_m, 0.01 * height_m
    tried = []

    def shell(vf, dec):
        low.data = original.copy()
        low.data.remesh_voxel_size = base_voxel * vf
        bpy.ops.object.voxel_remesh()
        if dec < 1.0:
            mod = low.modifiers.new("PreDecimate", "DECIMATE")
            mod.ratio = dec
            bpy.ops.object.modifier_apply(modifier=mod.name)

    for vf, dec in [(vf, dec) for vf in (1.0, 2.0, 3.0) for dec in (1.0, 0.5, 0.25, 0.1)]:
        shell(vf, dec)
        if len(low.data.polygons) < target_tris // 2:
            continue
        try:
            res = bpy.ops.object.quadriflow_remesh(mode="FACES", target_faces=max(target_tris // 2, 100),
                                                   use_mesh_symmetry=False, use_preserve_sharp=False,
                                                   use_preserve_boundary=False, smooth_normals=False, seed=0)
        except RuntimeError as exc:
            res = {str(exc)}
        if "FINISHED" not in res:
            tried.append(f"quadriflow v{vf} d{dec}: refused")
            continue
        p99, mx = shape_error(src, low)
        tried.append(f"quadriflow v{vf} d{dec}: p99 {p99 * 1000:.1f} mm, p99.9 {mx * 1000:.1f} mm")
        if p99 <= limit_p99 and mx <= limit_max and abs(triangle_count(low) - target_tris) <= target_tris * 0.4:
            method = f"quadriflow (voxel x{vf}, pre-decimate {dec})"
            break
    else:
        shell(0.5, 1.0)  # fine shell, then let decimation spend the budget where the detail is
        mod = low.modifiers.new("Decimate", "DECIMATE")
        mod.ratio = min(1.0, target_tris / max(triangle_count(low), 1))
        bpy.ops.object.modifier_apply(modifier=mod.name)
        bpy.ops.object.mode_set(mode="EDIT")  # pair triangles back into quads where they lie flat: same shape,
        bpy.ops.mesh.select_all(action="SELECT")  # cleaner loops, bigger UV islands
        bpy.ops.mesh.tris_convert_to_quads()
        bpy.ops.object.mode_set(mode="OBJECT")
        method = "decimate + quads (no QuadriFlow result kept the shape)"
    for p in low.data.polygons:
        p.use_smooth = True
    print("remesh attempts:", *tried, sep="\n  ")
    return low, method, tried


def unwrap(obj, smooth_iterations=10):
    """UVs that waste little texture space and keep one texel density across the animal.

    Smart UV Project splits faces by direction, and a decimated mesh's faces point every which way (a test animal
    gave ~950 islands and 28% coverage). So the projection is done on a smoothed copy with the same topology, the
    UVs are copied back, islands are scaled to a common texel density and packed tightly (test: ~280 islands, ~54%).
    """
    proxy = obj.copy()
    proxy.data = obj.data.copy()
    bpy.context.collection.objects.link(proxy)
    mod = proxy.modifiers.new("Smooth", "SMOOTH")
    mod.factor, mod.iterations = 0.5, smooth_iterations
    select_only([proxy], proxy)
    bpy.ops.object.modifier_apply(modifier=mod.name)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66.0), island_margin=0.0, area_weight=0.0)
    bpy.ops.object.mode_set(mode="OBJECT")
    if not obj.data.uv_layers:
        obj.data.uv_layers.new(name="UVMap")
    uv = np.empty(len(proxy.data.loops) * 2)
    proxy.data.uv_layers.active.data.foreach_get("uv", uv)
    obj.data.uv_layers.active.data.foreach_set("uv", uv)
    bpy.data.objects.remove(proxy, do_unlink=True)
    select_only([obj], obj)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(rotate=True, margin=1.0 / 256, shape_method="CONCAVE")
    bpy.ops.object.mode_set(mode="OBJECT")
    obj.data.uv_layers.active.name = "UVMap"


def uv_and_surface_area(obj):
    bm = bmesh.new()
    bm.from_mesh(obj.data)
    uv = bm.loops.layers.uv.active
    uv_area = surf = 0.0
    for f in bm.faces:
        surf += f.calc_area()
        pts = [l[uv].uv for l in f.loops]
        uv_area += abs(sum(pts[i].x * pts[i - 1].y - pts[i - 1].x * pts[i].y for i in range(len(pts)))) / 2
    nonmanifold = sum(1 for e in bm.edges if not e.is_manifold)
    bm.free()
    return uv_area, surf, nonmanifold


# ---------------------------------------------------------------------------------------------------------- baking
def new_float_image(name, size):
    img = bpy.data.images.new(name, size, size, alpha=True, float_buffer=True)
    img.colorspace_settings.name = "Non-Color"
    img.generated_color = (0, 0, 0, 0)
    return img


def bake(src, low, img, bake_type, extrusion, **kw):
    mat = low.data.materials[0]
    nodes = mat.node_tree.nodes
    node = nodes.get("BakeTarget") or nodes.new("ShaderNodeTexImage")
    node.name = "BakeTarget"
    node.image = img
    nodes.active = node
    select_only([src, low], low)
    bpy.ops.object.bake(type=bake_type, use_selected_to_active=True, cage_extrusion=extrusion,
                        max_ray_distance=extrusion * 2, margin=0, use_clear=True, **kw)


def pixels(img):
    a = np.empty(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    return a.reshape(img.size[1], img.size[0], 4).astype(np.float64)


def srgb_encode(x):
    x = np.clip(x, 0, 1)
    return np.where(x <= 0.0031308, 12.92 * x, 1.055 * np.power(x, 1 / 2.4) - 0.055)


def save_png(arr3, path, size, encode_srgb):
    data = srgb_encode(arr3) if encode_srgb else np.clip(arr3, 0, 1)
    rgba = np.concatenate([data, np.ones(data.shape[:2] + (1,))], axis=-1).astype(np.float32)
    img = bpy.data.images.new(os.path.basename(path), size, size, alpha=False)
    img.colorspace_settings.name = "Non-Color"  # values above are already encoded as wanted; store them as they are
    img.pixels.foreach_set(rgba.ravel())
    img.filepath_raw = path
    img.file_format = "PNG"
    img.save()
    return img


def pick_device(want):
    """'GPU (OPTIX)' when a GPU is usable (an RTX card bakes many times faster), else 'CPU'."""
    if want == "cpu":
        return "CPU"
    try:
        prefs = bpy.context.preferences.addons["cycles"].preferences
        for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
            try:
                prefs.compute_device_type = kind
            except TypeError:
                continue
            prefs.get_devices()
            gpus = [d for d in prefs.devices if d.type == kind]
            if gpus:
                for d in prefs.devices:
                    d.use = d.type == kind
                return f"GPU ({kind})"
    except Exception as exc:  # no Cycles GPU support in this build
        print("GPU check failed:", exc)
    if want == "gpu":
        raise SystemExit("--device gpu asked for, but Blender found no usable GPU")
    return "CPU"


def bake_all(src, low, args, max_err):
    scene = bpy.context.scene
    scene.render.engine = "CYCLES"
    args.device_used = pick_device(args.device)
    scene.cycles.device = "GPU" if args.device_used.startswith("GPU") else "CPU"
    scene.cycles.samples = args.samples
    mat = bpy.data.materials.new("M_" + args.name)
    mat.use_nodes = True
    low.data.materials.append(mat)
    # Rays start this far outside the game mesh and look inward: more than the worst gap between the two meshes.
    extrusion = max(1.5 * max_err, 0.005 * args.height_m)
    t = args.tex
    out = {}
    img = new_float_image("bake_color", t)
    bake(src, low, img, "DIFFUSE", extrusion, pass_filter={"COLOR"})
    out["color"] = pixels(img)
    img = new_float_image("bake_normal_ts", t)
    bake(src, low, img, "NORMAL", extrusion, normal_space="TANGENT")
    out["normal_ts"] = pixels(img)
    img = new_float_image("bake_normal_ws", t)
    bake(src, low, img, "NORMAL", extrusion, normal_space="OBJECT")
    out["normal_ws"] = pixels(img)
    img = new_float_image("bake_ao", t)
    bake(src, low, img, "AO", extrusion)
    out["ao"] = pixels(img)
    return out, mat


# ---------------------------------------------------------------------------------------------------------- export
def build_preview_material(mat, paths):
    nt = mat.node_tree
    bsdf = nt.nodes.get("Principled BSDF")
    col = nt.nodes.new("ShaderNodeTexImage")
    col.image = bpy.data.images.load(paths["base"])
    col.image.colorspace_settings.name = "sRGB"
    nt.links.new(col.outputs["Color"], bsdf.inputs["Base Color"])
    orm = nt.nodes.new("ShaderNodeTexImage")
    orm.image = bpy.data.images.load(paths["orm"])
    orm.image.colorspace_settings.name = "Non-Color"
    sep = nt.nodes.new("ShaderNodeSeparateColor")
    nt.links.new(orm.outputs["Color"], sep.inputs["Color"])
    nt.links.new(sep.outputs["Green"], bsdf.inputs["Roughness"])
    if "BakeTarget" in nt.nodes:
        nt.nodes.remove(nt.nodes["BakeTarget"])


def export_fbx(low, path):
    select_only([low], low)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"MESH"}, mesh_smooth_type="FACE",
                             use_tspace=True, add_leaf_bones=False, path_mode="RELATIVE", bake_anim=False)


def reimport_check(path):
    """Read the exported FBX back in a clean scene: what Unreal will get."""
    reset_scene()
    bpy.ops.import_scene.fbx(filepath=path)
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if len(meshes) != 1:
        return {"meshes": len(meshes)}
    o = meshes[0]
    dims = [round(d, 4) for d in o.dimensions]
    pts = np.array([(o.matrix_world @ v.co)[:] for v in o.data.vertices])
    top = pts[pts[:, 2] > pts[:, 2].min() + 0.8 * np.ptp(pts[:, 2])]  # the highest fifth: head (or ears) on most animals
    return {"meshes": 1, "tris": triangle_count(o), "uv_layers": len(o.data.uv_layers), "dimensions_m": dims,
            "top_centre_m": [round(float(c), 3) for c in top.mean(0)]}


# ------------------------------------------------------------------------------------------------------------ main
def main(argv):
    args = parse_args(argv)
    t0 = time.time()
    os.makedirs(args.out, exist_ok=True)
    reset_scene()
    src = join_and_apply(import_any(os.path.abspath(args.src)))
    clean_mesh(src)
    orient_and_scale(src, args.forward, args.height_m)
    ensure_material(src)
    src_tris = triangle_count(src)

    low, method, tried = make_game_mesh(src, args.tris, args.height_m)
    err_p99, err_max = shape_error(src, low)
    unwrap(low)
    uv_area, surface_m2, nonmanifold = uv_and_surface_area(low)

    maps, mat = bake_all(src, low, args, err_max)
    mask = maps["color"][..., 3] > 0.5
    normal_ws = maps["normal_ws"][..., :3] * 2 - 1
    ao = maps["ao"][..., 0]
    colour = maps["color"][..., :3]
    light_before = tx.lighting_score(colour, normal_ws, mask) if mask.any() else 0.0
    colour = tx.delight(colour, normal_ws, mask, ao=ao, ao_strength=args.ao_strength, strength=args.delight_strength)
    light_after = tx.lighting_score(colour, normal_ws, mask) if mask.any() else 0.0
    rough = tx.roughness_map(colour, mask, base=args.roughness)
    orm = tx.pack_orm(np.where(mask, ao, 1.0), rough)
    normal_dx = tx.to_directx_normal(maps["normal_ts"][..., :3])
    normal_dx[~mask] = (0.5, 0.5, 1.0)

    # Images are stored bottom-up in Blender; PNG writing handles that, so arrays go out as they are.
    paths = {k: os.path.join(args.out, f"T_{args.name}_{s}.png") for k, s in
             (("base", "BaseColor"), ("normal", "Normal"), ("orm", "ORM"))}
    save_png(tx.dilate(colour, mask), paths["base"], args.tex, encode_srgb=True)
    save_png(tx.dilate(normal_dx, mask), paths["normal"], args.tex, encode_srgb=False)
    save_png(tx.dilate(orm, mask), paths["orm"], args.tex, encode_srgb=False)
    build_preview_material(mat, paths)
    bpy.data.objects.remove(src, do_unlink=True)
    fbx = os.path.join(args.out, f"SM_{args.name}.fbx")
    low.name = f"SM_{args.name}"
    export_fbx(low, fbx)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(args.out, f"{args.name}_prep.blend"), compress=True)

    tris = triangle_count(low)
    uv_cov = uv_area
    texel = math.sqrt(uv_area * args.tex * args.tex / max(surface_m2, 1e-9))
    back = reimport_check(fbx)
    gates = {
        "tris_in_budget": args.min_tris <= tris <= args.max_tris,
        "shape_kept": err_p99 <= 0.003 * args.height_m and err_max <= 0.01 * args.height_m,
        "manifold": nonmanifold == 0,
        "uv_coverage_ok": uv_cov >= 0.45,
        "texel_density_ok": texel >= args.min_texel,
        "lighting_removed": light_after <= args.max_lighting,
        "baked_texels": bool(mask.mean() >= 0.3),
        "fbx_reimports": back.get("meshes") == 1 and back.get("tris") == tris and back.get("uv_layers", 0) >= 1,
        "height_ok": abs(back.get("dimensions_m", [0, 0, 0])[2] - args.height_m) <= args.height_m * 0.02,
    }
    report = {
        "name": args.name, "input": os.path.abspath(args.src), "blender": bpy.app.version_string,
        "bake_device": args.device_used,
        "source_tris": src_tris, "game_tris": tris, "method": method, "remesh_attempts": tried,
        "shape_error_mm": {"p99": round(err_p99 * 1000, 2), "p99_9": round(err_max * 1000, 2)}, "non_manifold_edges": nonmanifold,
        "uv_coverage": round(uv_cov, 3), "surface_m2": round(surface_m2, 3), "texel_per_m": round(texel, 1),
        "baked_fraction": round(float(mask.mean()), 3), "lighting_before": round(light_before, 4),
        "lighting_after": round(light_after, 4), "reimport": back, "files": {**paths, "fbx": fbx},
        "seconds": round(time.time() - t0, 1), "gates": gates, "passed": all(gates.values()),
        "unreal_import": "Base colour sRGB; Normal: Normalmap compression (DirectX, already flipped); ORM: Masks, "
                         "sRGB off (R=AO, G=Roughness, B=Metallic). Mesh faces +Y in Unreal, origin on the ground.",
    }
    with open(os.path.join(args.out, "prep_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps({k: report[k] for k in ("game_tris", "method", "shape_error_mm", "texel_per_m", "lighting_before",
                                              "lighting_after", "gates", "passed")}, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    argv = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    sys.exit(main(argv))
