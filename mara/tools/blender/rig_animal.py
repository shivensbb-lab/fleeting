"""MARA one-click rig (free route: Blender + its bundled Rigify).

Takes a game mesh from prep_animal.py and gives it its family's skeleton (rig_families.json, doc 13 §8):

  family template (a Rigify metarig) -> face -Y, fit to the mesh (length, height, each foot onto the mesh's feet)
  -> game skeleton (face/mane detail bones stripped, clean hierarchy, all deform) -> automatic skin weights
  (max 4 per vertex) -> test pose (does a leg move its hoof and not the head?) -> SK_<Name>.fbx for Unreal
  -> <Name>_rig.blend with the full metarig kept for a Rigify control rig -> rig_report.json with pass/fail gates

  blender -b -P mara/tools/blender/rig_animal.py -- --mesh Prepped/Zebra/SM_Zebra.fbx --species PlainsZebra \
      --out Rigged/Zebra

The automatic fit is a starting point: open the .blend, check the joints sit where the real ones are (knees, hocks,
shoulders), adjust, and re-run with --metarig-blend to reuse the adjusted skeleton. Species that share a family must
keep the same bone names and hierarchy, which the script guarantees; only bone positions differ.
"""
import argparse
import json
import os
import re
import sys
import time

import addon_utils
import bpy
import numpy as np
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import rig_elephant  # noqa: E402


def parse_args(argv):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--mesh", required=True, help="game mesh from prep_animal.py (.fbx/.glb/.obj)")
    p.add_argument("--species", required=True, help="species name as in DT_SpeciesVisuals, e.g. PlainsZebra")
    p.add_argument("--out", required=True, help="output folder")
    p.add_argument("--name", default=None, help="asset name (default: species)")
    p.add_argument("--metarig-blend", default=None, help="reuse a hand-adjusted metarig from an earlier _rig.blend")
    p.add_argument("--max-influences", type=int, default=4, help="bones per vertex (Unreal: 4 is cheap and enough)")
    a = p.parse_args(argv)
    a.name = a.name or a.species
    return a


def family_of(species):
    with open(os.path.join(HERE, "rig_families.json")) as f:
        cfg = json.load(f)
    for fam, c in cfg["families"].items():
        if species in c["species"]:
            return fam, c, re.compile(cfg["strip_bones"])
    raise SystemExit(f"{species} is not in rig_families.json")


# --------------------------------------------------------------------------------------------------------- helpers
def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    addon_utils.enable("rigify", default_set=True)


def select_only(objs, active):
    bpy.ops.object.select_all(action="DESELECT")
    for o in objs:
        o.select_set(True)
    bpy.context.view_layer.objects.active = active


def import_mesh(path):
    ext = os.path.splitext(path)[1].lower()
    {".fbx": lambda: bpy.ops.import_scene.fbx(filepath=path),
     ".glb": lambda: bpy.ops.import_scene.gltf(filepath=path),
     ".gltf": lambda: bpy.ops.import_scene.gltf(filepath=path),
     ".obj": lambda: bpy.ops.wm.obj_import(filepath=path)}[ext]()
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    if len(meshes) != 1:
        raise SystemExit(f"expected one mesh in {path}, found {len(meshes)}")
    m = meshes[0]
    select_only([m], m)
    bpy.ops.object.transform_apply(location=True, rotation=True, scale=True)
    return m


def mesh_points(obj):
    return np.array([v.co[:] for v in obj.data.vertices])


def bone_points(arm):
    return np.array([p for b in arm.data.bones for p in (b.head_local[:], b.tail_local[:])])


def side_of(name):
    return ".L" if name.endswith(".L") or ".L." in name else ".R" if name.endswith(".R") or ".R." in name else None


# ------------------------------------------------------------------------------------------------------ the fit
def add_metarig(kind):
    getattr(bpy.ops.object, f"armature_{kind}_metarig_add")()
    return bpy.context.active_object


def face_minus_y(arm):
    """Rigify templates may face either way along Y; the mesh faces -Y (prep_animal.py). Turn the rig to match."""
    heads = [b.head_local.y for b in arm.data.bones if re.match(r"^(head|face|neck)", b.name)]
    tails = [b.head_local.y for b in arm.data.bones if b.name.startswith("tail") or b.name.startswith("spine.00")]
    if heads and tails and np.mean(heads) > np.mean(tails):
        arm.rotation_euler = (0, 0, np.pi)
        select_only([arm], arm)
        bpy.ops.object.transform_apply(rotation=True)


def leg_roots(arm, height):
    """Side bones whose parent isn't a side bone and whose chain reaches the ground: the legs."""
    bones = arm.data.bones

    def lowest(b):
        return min([b.tail_local.z, b.head_local.z] + [lowest(c) for c in b.children])

    return [b.name for b in bones if side_of(b.name) and not (b.parent and side_of(b.parent.name))
            and lowest(b) < 0.15 * height]


def fit(arm, mesh):
    """Scale the template to the mesh's length and height, sit it on the ground, then move each leg so its lowest
    point lands on the matching foot of the mesh (left/right by X, front/hind by Y)."""
    mp, bp = mesh_points(mesh), bone_points(arm)
    m_lo, m_hi, b_lo, b_hi = mp.min(0), mp.max(0), bp.min(0), bp.max(0)
    sy = (m_hi[1] - m_lo[1]) / max(b_hi[1] - b_lo[1], 1e-6)
    sz = (m_hi[2] - m_lo[2]) / max(b_hi[2] - b_lo[2], 1e-6)
    s = Vector(((sy + sz) / 2, sy, sz))
    arm.matrix_world = Matrix.Diagonal(s.to_4d())
    select_only([arm], arm)
    bpy.ops.object.transform_apply(scale=True)
    bp = bone_points(arm)
    arm.location = Vector(((m_lo[0] + m_hi[0]) / 2 - (bp[:, 0].min() + bp[:, 0].max()) / 2,
                           (m_lo[1] + m_hi[1]) / 2 - (bp[:, 1].min() + bp[:, 1].max()) / 2,
                           m_lo[2] - bp[:, 2].min()))
    bpy.ops.object.transform_apply(location=True)

    height = m_hi[2] - m_lo[2]
    roots = leg_roots(arm, height)
    feet = mp[mp[:, 2] < m_lo[2] + 0.04 * height]
    moved = {}
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    root_y = {r: eb[r].head.y for r in roots}
    mid_y = (min(root_y.values()) + max(root_y.values())) / 2 if roots else 0
    for r in roots:
        chain = [eb[r]] + list(eb[r].children_recursive)
        low = min(chain, key=lambda b: b.tail.z)
        left, front = side_of(r) == ".L", root_y[r] < mid_y  # Blender: .L is +X; animal faces -Y
        sel = feet[((feet[:, 0] > (m_lo[0] + m_hi[0]) / 2) == left) & ((feet[:, 1] < mid_y) == front)]
        if len(sel) < 3:
            continue
        target = sel.mean(0)
        delta = Vector((target[0] - low.tail.x, target[1] - low.tail.y, 0.0))
        for b in chain:
            b.head += delta
            b.tail += delta
        moved[r] = [round(delta.x, 3), round(delta.y, 3)]

    # Centre each leg joint in the mesh's leg at that height (below the belly, where the four legs are apart).
    cx, length, band = (m_lo[0] + m_hi[0]) / 2, m_hi[1] - m_lo[1], 0.02 * height
    between = mp[np.abs(mp[:, 1] - mid_y) < 0.05 * length]
    belly = between[:, 2].min() if len(between) else 0.5 * height  # underside of the body between the legs
    for r in roots:
        left, front = side_of(r) == ".L", root_y[r] < mid_y
        quad = mp[((mp[:, 0] > cx) == left) & ((mp[:, 1] < mid_y) == front)]
        for b in [eb[r]] + list(eb[r].children_recursive):
            for attr in ("head", "tail"):
                p = getattr(b, attr)
                sl = quad[np.abs(quad[:, 2] - p.z) < band] if p.z < belly - band else quad[:0]
                if len(sl) >= 6:
                    c = sl.mean(0)
                    setattr(b, attr, Vector((c[0], c[1], p.z)))

    # Any joint still outside the body (head, ears, tail tip on a differently built animal): move it to the middle
    # of the nearest part of the body.
    bvh = mesh_bvh(mesh)
    for b in eb:
        for attr in ("head", "tail"):
            p = getattr(b, attr).copy()
            if not is_inside(bvh, p):
                setattr(b, attr, to_middle(bvh, p, height, side_of(b.name)))
    for b in eb:  # Blender deletes zero-length bones on leaving edit mode
        if (b.tail - b.head).length < 1e-3 * height:
            b.tail = b.head + Vector((0, 0, 0.01 * height))
    bpy.ops.object.mode_set(mode="OBJECT")
    return roots, moved


def mesh_bvh(mesh):
    return BVHTree.FromPolygons([v.co.copy() for v in mesh.data.vertices], [p.vertices[:] for p in mesh.data.polygons])


def is_inside(bvh, p):
    co, normal, _, _ = bvh.find_nearest(p)
    return co is not None and (p - co).dot(normal) < 0


def to_middle(bvh, p, height, side=None):
    """Move a joint that sits outside the skin to inside it. A centre-line joint goes halfway to the opposite wall;
    a left/right joint goes only a little way in (at most 3% of height) and keeps its side, so a hip or knee never
    ends up across the middle of the torso."""
    co, normal, _, _ = bvh.find_nearest(p)
    hit = bvh.ray_cast(co - normal * 1e-4, -normal)[0]
    half = (co - hit).length / 2 if hit is not None else 0.01 * height
    q = co - normal * (half if side is None else min(half, 0.03 * height))
    if side and (q.x > 0) != (side == ".L"):
        q.x = 0.01 * height * (1 if side == ".L" else -1)
    return q


def game_skeleton(metarig, strip):
    """Copy of the fitted metarig with detail bones removed (their children reparented) and every bone deforming:
    the skeleton Unreal gets. Bone names stay the template's, so family members match exactly."""
    game = metarig.copy()
    game.data = metarig.data.copy()
    bpy.context.collection.objects.link(game)
    game.name = game.data.name = "Armature"  # Unreal skips an armature object named "Armature" as a root bone
    select_only([game], game)
    bpy.ops.object.mode_set(mode="EDIT")
    eb = game.data.edit_bones
    for b in [b for b in eb if strip.match(b.name)]:
        for c in b.children:
            c.parent = b.parent
        eb.remove(b)
    for b in eb:
        b.use_deform = True
    bpy.ops.object.mode_set(mode="OBJECT")
    for b in game.pose.bones:  # Rigify settings mean nothing to Unreal
        for k in list(b.keys()):
            del b[k]
    return game


def skin(mesh, game, max_influences, clean=None):
    select_only([mesh, game], game)
    bpy.ops.object.parent_set(type="ARMATURE_AUTO")
    select_only([mesh], mesh)
    if clean:
        clean()
    bpy.ops.object.vertex_group_limit_total(group_select_mode="ALL", limit=max_influences)
    bpy.ops.object.vertex_group_normalize_all(group_select_mode="ALL", lock_active=False)
    weights = np.zeros(len(mesh.data.vertices))
    counts = np.zeros(len(mesh.data.vertices), int)
    for v in mesh.data.vertices:
        ws = [g.weight for g in v.groups if g.weight > 1e-4]
        weights[v.index], counts[v.index] = sum(ws), len(ws)
    return weights, counts


def bones_inside(mesh, game):
    """Share of bone midpoints that lie inside the closed mesh (closest surface point's normal faces away). A
    skeleton fitted to the wrong axis or scale fails this even when skinning 'works'."""
    bvh = mesh_bvh(mesh)
    inside, outside = 0, []
    for b in game.data.bones:
        if is_inside(bvh, (b.head_local + b.tail_local) / 2):
            inside += 1
        else:
            outside.append(b.name)
    return inside / max(len(game.data.bones), 1), outside


def pose_test(mesh, game, roots, height):
    """Bend one hind leg 35 degrees: its foot must move a lot, the head end barely. Catches swapped or missing
    weights before anything goes to Unreal."""
    hind = [r for r in roots if side_of(r) == ".L"]
    if not hind:
        return {"skipped": "no leg found"}
    eb_y = {r: game.data.bones[r].head_local.y for r in hind}
    leg = max(hind, key=lambda r: eb_y[r])  # largest y = hind (animal faces -Y)
    rest = mesh_points(mesh)
    dg = bpy.context.evaluated_depsgraph_get()
    pb = game.pose.bones[leg]
    pb.rotation_mode = "XYZ"
    pb.rotation_euler = (np.radians(35), 0, 0)
    dg.update()
    ev = mesh.evaluated_get(dg)
    posed = np.array([v.co[:] for v in ev.data.vertices])
    pb.rotation_euler = (0, 0, 0)
    dg.update()
    d = np.linalg.norm(posed - rest, axis=1)
    low_hind = (rest[:, 2] < 0.1 * height) & (rest[:, 1] > np.median(rest[:, 1])) & (rest[:, 0] > np.median(rest[:, 0]))
    front_top = rest[:, 1] < np.percentile(rest[:, 1], 10)
    return {"bone": leg, "hind_foot_move_m": round(float(d[low_hind].mean()) if low_hind.any() else 0.0, 4),
            "head_end_move_m": round(float(d[front_top].mean()), 4)}


def export(mesh, game, path):
    select_only([mesh, game], game)
    bpy.ops.export_scene.fbx(filepath=path, use_selection=True, object_types={"ARMATURE", "MESH"},
                             add_leaf_bones=False, use_armature_deform_only=True, bake_anim=False,
                             mesh_smooth_type="FACE", use_tspace=True, primary_bone_axis="Y",
                             secondary_bone_axis="X", path_mode="RELATIVE")


def reimport(path):
    reset()
    bpy.ops.import_scene.fbx(filepath=path)
    arms = [o for o in bpy.data.objects if o.type == "ARMATURE"]
    meshes = [o for o in bpy.data.objects if o.type == "MESH"]
    return {"armatures": len(arms), "meshes": len(meshes),
            "bones": len(arms[0].data.bones) if arms else 0,
            "bone_names": sorted(b.name for b in arms[0].data.bones) if arms else [],
            "mesh_has_armature_mod": bool(meshes and any(m.type == "ARMATURE" for m in meshes[0].modifiers))}


# ------------------------------------------------------------------------------------------------------------ main
def main(argv):
    a = parse_args(argv)
    t0 = time.time()
    fam, cfg, strip = family_of(a.species)
    os.makedirs(a.out, exist_ok=True)
    reset()
    mesh = import_mesh(os.path.abspath(a.mesh))
    mesh.name = f"SK_{a.name}"
    dims = np.ptp(mesh_points(mesh), axis=0)
    height = float(dims[2])
    own = rig_elephant if cfg.get("fit") == "elephant" else None
    skin_graph, found = own.analyse(mesh, mesh_bvh(mesh)) if own else (None, None)
    if a.metarig_blend:
        with bpy.data.libraries.load(os.path.abspath(a.metarig_blend)) as (src, dst):
            dst.objects = [n for n in src.objects if n.startswith("METARIG")]
        metarig = dst.objects[0]
        bpy.context.collection.objects.link(metarig)
        roots, moved = leg_roots(metarig, height), {}
    else:
        metarig = add_metarig(cfg["metarig"])
        metarig.name = f"METARIG_{fam}"
        face_minus_y(metarig)
        if own:
            roots, fitted = own.fit(metarig, skin_graph, found, strip)
            moved = dict.fromkeys(range(fitted))
        else:
            roots, moved = fit(metarig, mesh)
    game = game_skeleton(metarig, strip)
    inside_share, outside = bones_inside(mesh, game)
    weights, counts = skin(mesh, game, a.max_influences, (lambda: own.clean_weights(mesh, skin_graph, found)) if own else None)
    pose = pose_test(mesh, game, roots, height)
    moves = own.movement_tests(mesh, game, skin_graph, found, height) if own else {}
    metarig.hide_set(True)
    blend = os.path.join(a.out, f"{a.name}_rig.blend")
    bpy.ops.wm.save_as_mainfile(filepath=blend, compress=True)
    fbx = os.path.join(a.out, f"SK_{a.name}.fbx")
    export(mesh, game, fbx)
    n_bones = len(game.data.bones)
    names = sorted(b.name for b in game.data.bones)
    back = reimport(fbx)

    expected_legs = 2 if cfg["metarig"] == "bird" else 4
    gates = {
        "mesh_faces_minus_y": bool(dims[1] > dims[0]),
        "bones_inside_body": inside_share >= 0.9,
        "legs_found": len(roots) >= expected_legs,
        "legs_fitted": a.metarig_blend is not None or len(moved) >= expected_legs,
        "every_vertex_weighted": bool((weights > 0.99).all()),
        "max_influences_ok": int(counts.max()) <= a.max_influences,
        "leg_moves_foot": isinstance(pose.get("hind_foot_move_m"), float) and
                          pose["hind_foot_move_m"] > 0.05 * height,
        "head_stays_put": isinstance(pose.get("head_end_move_m"), float) and pose["head_end_move_m"] < 0.01 * height,
        "fbx_reimports": back["armatures"] == 1 and back["meshes"] == 1 and back["mesh_has_armature_mod"],
        "skeleton_matches": back["bone_names"] == names,
    }
    gates.update({k: v["ok"] for k, v in moves.items()})
    report = {
        "movement_tests": moves, "parts_not_found": own.missing(found) if own else [],
        "species": a.species, "name": a.name, "family": fam, "metarig": cfg["metarig"],
        "family_shared": cfg["shared"], "note": cfg.get("note"), "blender": bpy.app.version_string,
        "bones": n_bones, "mesh_dims_m": [round(float(d), 3) for d in dims],
        "bones_inside_share": round(inside_share, 3), "bones_outside": outside, "leg_roots": roots, "leg_moves_m": {str(k): v for k, v in moved.items()}, "pose_test": pose,
        "unweighted_vertices": int((weights <= 0.99).sum()), "max_influences": int(counts.max()),
        "skeleton_bone_names": names, "files": {"fbx": fbx, "blend": blend},
        "seconds": round(time.time() - t0, 1), "gates": gates, "passed": all(gates.values()),
        "unreal_import": "Skeletal Mesh. For a shared family, import the first species, then pick that Skeleton "
                         "asset when importing the others so their clips are shared.",
    }
    with open(os.path.join(a.out, "rig_report.json"), "w") as f:
        json.dump(report, f, indent=2)
    print(json.dumps({k: report[k] for k in ("family", "bones", "mesh_dims_m", "bones_inside_share", "bones_outside", "pose_test", "movement_tests", "parts_not_found", "unweighted_vertices",
                                              "gates", "passed")}, indent=2))
    return 0 if report["passed"] else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []))
