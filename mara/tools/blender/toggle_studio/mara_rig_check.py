"""mara_rig_check.py - score auto-rigged Mara animals before any mocap or retarget.

Run (Blender 4.5, background):
  blender -b --factory-startup --python mara_rig_check.py -- --in lion_r1.glb lion_r2.glb lion_r3.glb --out lion_rig_pick.json
Checks, all in rest pose, distances over body height H:
  ground   every hoof/paw touching the ground (lowest 5% of H) has a weighted bone within 8% of H
  mirror   every left limb chain has a right partner, same bone count, length within 10%
  inside   at most 5% of weighted joints sit outside the mesh
  bones    no zero-length or duplicate bones
  weights  at least 95% of vertices carry skin weight
Score = 30 ground + 20 mirror + 20 inside + 10 bones + 20 weights; a failed ground or
mirror check halves it, so a rig that breaks a core rule always ranks below one that keeps both.
Take the best rig only when its score is 90+ (50+ at minimum, then fix by hand).
Written for the Mara plan (doc 20), following Toggle Studio's rig-check rules.
"""
import bpy, sys, json, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree

def args():
    a = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    ins, out, cur = [], "rig_pick.json", None
    for t in a:
        if t in ("--in", "--out"):
            cur = t; continue
        if cur == "--in": ins.append(t)
        elif cur == "--out": out = t
    return ins, out

def load(path):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    p = path.lower()
    if p.endswith((".glb", ".gltf")):
        bpy.ops.import_scene.gltf(filepath=path, bone_heuristic='TEMPERANCE')
    elif p.endswith(".fbx"):
        bpy.ops.import_scene.fbx(filepath=path)
    elif p.endswith(".blend"):
        bpy.ops.wm.open_mainfile(filepath=path)
    arms = [o for o in bpy.data.objects if o.type == 'ARMATURE']
    meshes = [o for o in bpy.data.objects if o.type == 'MESH']
    for o in bpy.data.objects:
        if o.animation_data: o.animation_data.action = None
    for a in arms:
        a.data.pose_position = 'REST'
    bpy.context.view_layer.update()
    return arms, meshes

def world_verts(meshes):
    dg = bpy.context.evaluated_depsgraph_get()
    pts, owners = [], []
    for m in meshes:
        for v in m.data.vertices:
            pts.append(m.matrix_world @ v.co); owners.append((m, v.index))
    return pts, owners

def bvh_for(meshes):
    verts, polys, off = [], [], 0
    for m in meshes:
        mw = m.matrix_world
        verts += [mw @ v.co for v in m.data.vertices]
        polys += [[i + off for i in p.vertices] for p in m.data.polygons]
        off += len(m.data.vertices)
    return BVHTree.FromPolygons(verts, polys) if polys else None

def inside(bvh, p):
    # odd number of hits along +X ray = inside (closed meshes); fall back to nearest-normal test
    hits, origin, d = 0, p.copy(), Vector((1, 0.0013, 0.0007)).normalized()
    for _ in range(64):
        loc, nrm, idx, dist = bvh.ray_cast(origin, d)
        if loc is None: break
        hits += 1; origin = loc + d * 1e-5
    if hits % 2 == 1: return True
    loc, nrm, idx, dist = bvh.find_nearest(p)
    return loc is not None and (p - loc).dot(nrm) < 0

def chains(arm):
    """Limb chains: start at a bone whose head is off the mid-plane while its parent's is on it."""
    mw = arm.matrix_world
    bones = arm.data.bones
    xs = [abs((mw @ b.head_local).x) for b in bones] or [0]
    side_eps = max(xs) * 0.08 + 1e-6
    roots = [b for b in bones if abs((mw @ b.head_local).x) > side_eps and
             (b.parent is None or abs((mw @ b.parent.head_local).x) <= side_eps)]
    out = []
    for r in roots:
        chain, b = [r], r
        while b.children:
            b = max(b.children, key=lambda c: c.length)
            chain.append(b)
        out.append(chain)
    return out, side_eps

def jlen(chain, mw):
    """Joint-to-joint length (head to head). glTF stores no bone tails, so leaf tails are guesses."""
    if len(chain) == 1:
        return chain[0].length
    return sum(((mw @ b.head_local) - (mw @ a.head_local)).length for a, b in zip(chain, chain[1:]))

def check(path):
    arms, meshes = load(path)
    rep = {"file": path, "notes": []}
    if len(arms) != 1 or not meshes:
        rep.update(score=0, passed=False, notes=["need exactly one armature and a mesh", f"armatures={len(arms)} meshes={len(meshes)}"])
        return rep
    arm = arms[0]; mw = arm.matrix_world
    pts, owners = world_verts(meshes)
    zs = [p.z for p in pts]; zmin, zmax = min(zs), max(zs); H = max(zmax - zmin, 1e-6)
    bone_names = [b.name for b in arm.data.bones]
    # weights
    weighted, wbone = 0, {}
    for m in meshes:
        idx = {g.index: g.name for g in m.vertex_groups}
        for v in m.data.vertices:
            gs = [(idx[g.group], g.weight) for g in v.groups if g.weight > 0.01 and idx.get(g.group) in bone_names]
            if gs:
                weighted += 1
                wbone[(m.name, v.index)] = max(gs, key=lambda t: t[1])[0]
    wpct = weighted / max(len(pts), 1)
    unbound = [m.name for m in meshes if not any(md.type == 'ARMATURE' for md in m.modifiers)]
    # ground contacts: cluster lowest-5% vertices
    low = [(p, o) for p, o in zip(pts, owners) if p.z <= zmin + 0.05 * H]
    clusters = []
    for p, o in low:
        for c in clusters:
            if (c["c"] - p).length < 0.12 * H:
                c["pts"].append((p, o)); c["c"] = sum((q for q, _ in c["pts"]), Vector()) / len(c["pts"]); break
        else:
            clusters.append({"c": p.copy(), "pts": [(p, o)]})
    clusters = [c for c in clusters if len(c["pts"]) >= 3]
    used = {wbone[(o[0].name, o[1])] for p, o in low if (o[0].name, o[1]) in wbone}
    reached = 0
    for c in clusters:
        best = min((min((mw @ b.head_local - c["c"]).length, (mw @ b.tail_local - c["c"]).length)
                    for b in arm.data.bones if b.name in used), default=1e9)
        c["ok"] = best / H <= 0.08; reached += c["ok"]
    ch, eps = chains(arm)
    leg_chains = [c for c in ch if min((mw @ b.tail_local).z for b in c) <= zmin + 0.12 * H]
    ground_ok = bool(clusters) and reached == len(clusters) and bool(leg_chains)
    # mirror
    left = [c for c in ch if (mw @ c[0].head_local).x > 0]
    right = [c for c in ch if (mw @ c[0].head_local).x < 0]
    pairs, unpaired, matching = [], [], 0
    for l in left:
        lh = mw @ l[0].head_local
        cand = min(right, key=lambda r: ((mw @ r[0].head_local) - Vector((-lh.x, lh.y, lh.z))).length, default=None)
        if cand is None: unpaired.append(l[0].name); continue
        right = [r for r in right if r is not cand]
        ll, rl = jlen(l, mw), jlen(cand, mw)
        diff = abs(ll - rl) / max(ll, rl, 1e-6)
        ok = len(l) == len(cand) and diff <= 0.10
        matching += ok
        pairs.append({"bones": [l[0].name, cand[0].name], "count": [len(l), len(cand)], "length_diff": round(diff, 3), "match": ok})
    unpaired += [r[0].name for r in right]
    mirror_ok = bool(pairs) and not unpaired and matching == len(pairs)
    # inside
    bvh = bvh_for(meshes)
    used_all = set(wbone.values())
    tested = [b for b in arm.data.bones if b.name in used_all]
    outside = [b.name for b in tested if bvh and not inside(bvh, mw @ b.head_local)]
    out_pct = len(outside) / max(len(tested), 1)
    # bones
    zero = [b.name for b in arm.data.bones if b.length < 1e-5]
    seen, dup = {}, []
    for b in arm.data.bones:
        k = (tuple(round(x, 4) for x in b.head_local), tuple(round(x, 4) for x in b.tail_local))
        if k in seen: dup.append(b.name)
        seen[k] = b.name
    sub = {
        "ground": (reached / len(clusters) if clusters else 0) * (1 if leg_chains else 0.5),
        "mirror": matching / max(len(pairs) + len(unpaired), 1),
        "inside": 1.0 if out_pct <= 0.05 else max(0.0, 1 - (out_pct - 0.05) * 4),
        "bones": 1.0 if not zero and not dup else 0.0,
        "weights": min(1.0, wpct / 0.95) if not unbound else min(1.0, wpct / 0.95) * 0.5,
    }
    raw = 30 * sub["ground"] + 20 * sub["mirror"] + 20 * sub["inside"] + 10 * sub["bones"] + 20 * sub["weights"]
    core_failed = [n for n, ok in (("ground", ground_ok), ("mirror", mirror_ok)) if not ok]
    score = raw / 2 if core_failed else raw
    rep.update({
        "score": round(score, 1), "raw_score": round(raw, 1), "core_failed": core_failed,
        "passed": not core_failed and out_pct <= 0.05 and not zero and not dup and wpct >= 0.95 and not unbound,
        "sub_scores": {k: round(v, 3) for k, v in sub.items()}, "height": round(H, 4), "bones": len(bone_names),
        "ground": {"contacts": len(clusters), "reached": reached, "leg_chains": [c[0].name for c in leg_chains]},
        "mirror": {"pairs": pairs, "unpaired": unpaired},
        "inside": {"tested": len(tested), "outside": outside[:20], "pct_outside": round(out_pct * 100, 2)},
        "bad_bones": {"zero_length": zero, "duplicates": dup},
        "weights": {"weighted_pct": round(wpct * 100, 2), "unbound_meshes": unbound},
    })
    if outside and all(n.lower() in ("root", "motion", "armature") for n in outside):
        rep["notes"].append("only a root/motion bone is outside: harmless for retarget")
    return rep

def main():
    ins, out = args()
    reps = [check(p) for p in ins]
    for r in reps:
        print("RIGCHECK", r["file"], "score", r.get("score"), "pass", r.get("passed"), "core_failed", r.get("core_failed"))
    ranking = sorted(reps, key=lambda r: (-r.get("score", 0), len(r.get("inside", {}).get("outside", []))))
    res = {"best": ranking[0]["file"] if ranking else None, "best_score": ranking[0].get("score") if ranking else None,
           "ranking": [[r["file"], r.get("score"), r.get("passed")] for r in ranking], "reports": reps}
    with open(out, "w") as f: json.dump(res, f, indent=2)
    print("WROTE", out)

if __name__ == "__main__":
    main()
