"""The elephant's own skeleton (doc 13 section 0), used by rig_animal.py for families with "fit": "elephant".

Starts from the same Rigify horse template as the other hoofed animals, then places every bone on the elephant's own
mesh: short neck, big skull, column legs, a trunk chain, an ear chain each side and the tail. The parts come from
animal_parts.py. Joint heights are typical elephant proportions, a starting point to check by eye in the .blend.
"""
import re

import bpy
import numpy as np
from mathutils import Vector

import animal_parts as parts

TRUNK_BONES, EAR_BONES, TAIL_BONES = 12, 3, 5
# Joint heights as a share of standing height: hip/shoulder, knee/elbow, ankle/wrist, toe, ground.
FORE = {"upper_arm": 0.56, "forearm": 0.38, "forefoot": 0.18, "f_toe": 0.06, "f_hoof": 0.03}
HIND = {"thigh": 0.58, "lower_leg": 0.35, "hind_foot": 0.12, "r_toe": 0.05, "r_hoof": 0.03}


def analyse(mesh, bvh):
    """Welded skin plus the trunk, ears, tusks and tail found on it."""
    skin = parts.Skin([v.co[:] for v in mesh.data.vertices], [p.vertices[:] for p in mesh.data.polygons])
    normal = {int(skin.index[v.index]): v.normal.copy() for v in mesh.data.vertices}
    thickness = np.full(len(skin.p), 1e3)
    for i, n in normal.items():
        hit = bvh.ray_cast(Vector(skin.p[i]) - n * 1e-3, -n)
        if hit[0] is not None:
            thickness[i] = hit[3]
    return skin, parts.find_parts(skin, thickness)


def missing(found):
    out = [k for k in ("trunk", "tail") if k not in found]
    return out + [f"{k[:-1]}.{s}" for k in ("ears", "tusks") for s in ("L", "R") if s not in found[k]]


def fit(arm, skin, found, strip):
    """Place the template's bones on the elephant. Returns (leg roots, legs fitted)."""
    need = [m for m in missing(found) if not m.startswith("tusk")]  # tuskless elephants exist
    if need:
        raise SystemExit(f"elephant fit: could not find {', '.join(need)} on the mesh. The trunk and ears must stand "
                         "clear of the legs and body: pick another reference photo or separate them by hand.")
    p, H = skin.p, float(np.ptp(skin.p[:, 2]))
    limb = found["trunk"]["mask"] | found["tail"]["mask"]
    for group in ("ears", "tusks"):
        for m in found[group].values():
            limb = limb | m
    body = p[~limb]
    cx, z0 = (p[:, 0].min() + p[:, 0].max()) / 2, p[:, 2].min()
    feet = body[body[:, 2] < z0 + 0.04 * H]
    ymid = (feet[:, 1].min() + feet[:, 1].max()) / 2
    y_fore, y_hind = feet[feet[:, 1] < ymid][:, 1].mean(), feet[feet[:, 1] >= ymid][:, 1].mean()
    trunk = parts.resample(found["trunk"]["axis"][::-1], TRUNK_BONES)      # root -> tip
    tail = parts.resample(found["tail"]["axis"][::-1], TAIL_BONES)
    ears = {s: parts.resample(parts.ear_axis(skin, m), EAR_BONES) for s, m in found["ears"].items()}

    centre = body[np.abs(body[:, 0] - cx) < 0.08 * H]
    between = centre[np.abs(centre[:, 1] - (y_fore + y_hind) / 2) < 0.05 * H]
    belly = between[:, 2].min()  # underside of the body halfway between the legs

    def mid(y, up):
        """Point on the centre line at y; up = 0 belly, 1 back."""
        z = centre[np.abs(centre[:, 1] - y) < 0.05 * H][:, 2]
        low = max(z.min(), belly)  # at the shoulders and hips the inside of the legs isn't the belly
        return Vector((cx, y, low + up * (z.max() - low)))

    eb_pos = {}

    def chain(names, points):
        for n, a, b in zip(names, points, points[1:]):
            eb_pos[n] = (Vector(a), Vector(b))

    # Spine from the hips to the withers, a short neck, and the skull from behind the ears to the top of the trunk.
    withers = y_fore - 0.02 * H
    spine = [mid(y, 0.72) for y in np.linspace(y_hind, withers, 7)]
    chain([f"spine.{i:03d}" for i in range(1, 7)], spine)
    hinge = np.mean([e[0] for e in ears.values()], 0)
    skull = Vector((cx, hinge[1] + 0.03 * H, hinge[2]))
    chain([f"neck.{i:03d}" for i in range(1, 5)], [spine[-1].lerp(skull, k / 4) for k in range(5)])
    root = Vector((cx, trunk[0][1], trunk[0][2]))
    eb_pos["head"] = (skull, root)
    jaw = skull.lerp(root, 0.35)
    eb_pos["jaw"] = (jaw, jaw + Vector((0, -0.08 * H, -0.05 * H)))
    chain([f"tail.{i:03d}" for i in range(1, TAIL_BONES + 1)], tail)
    eb_pos["chest"] = (mid(withers + 0.08 * H, 0.6), mid(withers + 0.08 * H, 0.25))
    eb_pos["abdomen"] = (mid((y_fore + y_hind) / 2, 0.6), mid((y_fore + y_hind) / 2, 0.25))
    eb_pos["hip"] = (mid(y_hind, 0.65), mid(y_hind - 0.05 * H, 0.35))

    # Column legs: each joint sits in the middle of the leg at its height; above the belly it carries on straight up.
    fitted = 0
    for side, sgn in ((".L", 1), (".R", -1)):
        for table, front in ((FORE, True), (HIND, False)):
            leg = body[((body[:, 0] - cx) * sgn > 0) & ((body[:, 1] < ymid) == front) & (body[:, 2] < belly)]

            def joint(share):
                z = z0 + share * H
                ring = leg[np.abs(leg[:, 2] - min(z, belly - 0.05 * H)) < 0.03 * H]
                return Vector((*((ring.min(0) + ring.max(0)) / 2)[:2], z)) if len(ring) >= 6 else None

            pts = [joint(v) for v in table.values()]
            if any(q is None for q in pts):
                continue
            fitted += 1
            toe = leg[leg[:, 2] < z0 + 0.04 * H]
            pts.append(Vector((pts[-1].x, toe[:, 1].min() + 0.02 * H, z0 + 0.02 * H)))
            chain([n + side for n in table], pts)
            if front:
                top = mid(pts[0].y + 0.04 * H, 0.85)
                eb_pos["shoulder" + side] = (Vector((cx + 0.55 * (pts[0].x - cx), top.y, top.z)), pts[0])
            else:
                eb_pos["pelvis" + side] = (Vector((cx + 0.02 * H * sgn, y_hind, spine[0].z)), pts[0])
    for s, line in ears.items():
        chain([f"ear.{s}"] + [f"ear.{s}.{i:03d}" for i in range(1, EAR_BONES)], line)

    if arm.name != bpy.context.active_object.name:
        bpy.context.view_layer.objects.active = arm
    bpy.ops.object.mode_set(mode="EDIT")
    eb = arm.data.edit_bones
    for b in [b for b in eb if strip.match(b.name)]:  # the horse's face, mane and breast bones mean nothing here
        for c in b.children:
            c.parent = b.parent
        eb.remove(b)
    names = [f"trunk.{i:03d}" for i in range(1, TRUNK_BONES + 1)]
    chain(names, trunk)
    for i, n in enumerate(names):
        eb.new(n).parent = eb[names[i - 1]] if i else eb["head"]
    for s in ears:
        for i in range(2, EAR_BONES):
            eb.new(f"ear.{s}.{i:03d}").parent = eb[f"ear.{s}.{i - 1:03d}"]
    for b in eb:
        b.use_connect = False
    lost = [b.name for b in eb if b.name not in eb_pos]
    if lost:
        raise SystemExit(f"elephant fit: no position for {', '.join(lost)} (a leg wasn't found?)")
    dips = [round(b[0].z - a[0].z, 3) for a, b in zip([eb_pos[f"spine.{i:03d}"] for i in range(1, 6)],
                                                      [eb_pos[f"spine.{i:03d}"] for i in range(2, 7)])]
    if max(abs(d) for d in dips) > 0.12 * H:
        raise SystemExit(f"elephant fit: the spine jumps up or down between joints ({dips} m)")
    for n, (a, b) in eb_pos.items():
        eb[n].head, eb[n].tail = a, b
    for n in names + [b.name for b in eb if b.name.startswith(("ear.", "tail."))]:
        eb[n].align_roll(Vector((1, 0, 0)))  # local X points sideways or up consistently, so a curl is one axis
    bpy.ops.object.mode_set(mode="OBJECT")
    return [f"{r}{s}" for r in ("shoulder", "pelvis") for s in (".L", ".R")], fitted


def clean_weights(mesh, skin, found):
    """Tusks move with the skull only; ears never pull the shoulders; trunk and ear bones never pull anything else."""
    trunk, ears, tusks = found["trunk"]["mask"], found["ears"], found["tusks"]
    groups = {g.index: g.name for g in mesh.vertex_groups}
    allowed_ear = {s: re.compile(rf"^(head|ear\.{s})") for s in ("L", "R")}
    head = mesh.vertex_groups["head"]
    near = trunk.copy()                                     # let the trunk's skin blend into the face around its root
    for _ in range(5):
        near |= np.array([any(near[j] for j in a) for a in skin.adj])
    changed = 0
    for v in mesh.data.vertices:
        i = int(skin.index[v.index])
        if any(m[i] for m in tusks.values()):
            keep = re.compile(r"^head$")
        elif trunk[i]:
            keep = re.compile(r"^(head|trunk\.)")
        elif any(m[i] for m in ears.values()):
            keep = allowed_ear["L" if ears.get("L") is not None and ears["L"][i] else "R"]
        elif near[i]:
            keep = re.compile(r"^(?!ear\.)")
        else:
            keep = re.compile(r"^(?!trunk\.(?!001)|ear\.[LR]\.)")
        drop = [g.group for g in v.groups if not keep.match(groups[g.group])]
        for g in drop:
            mesh.vertex_groups[g].remove([v.index])
        if drop:
            changed += 1
        if not any(g.weight > 1e-4 for g in v.groups):
            head.add([v.index], 1.0, "REPLACE")
    return changed


def movement_tests(mesh, game, skin, found, height):
    """Curl the trunk, flap an ear, swing the tail: each must move its own tip and nothing else."""
    rest = np.array([v.co[:] for v in mesh.data.vertices])
    idx = skin.index
    trunk, tail = found["trunk"], found["tail"]
    ear = found["ears"]["L"]
    others = ~(trunk["mask"] | tail["mask"] | found["ears"]["L"] | found["ears"]["R"])
    for m in found["tusks"].values():
        others &= ~m
    body = others & (skin.p[:, 1] > skin.p[ear][:, 1].min())       # behind the ears' front edge: no face
    dg = bpy.context.evaluated_depsgraph_get()

    def pose(bones, axis, degrees):
        for n in bones:
            pb = game.pose.bones[n]
            pb.rotation_mode = "XYZ"
            pb.rotation_euler[axis] = np.radians(degrees)
        dg.update()
        ev = mesh.evaluated_get(dg)
        d = np.linalg.norm(np.array([v.co[:] for v in ev.data.vertices]) - rest, axis=1)
        for n in bones:
            game.pose.bones[n].rotation_euler = (0, 0, 0)
        dg.update()
        return d

    def tip_of(line_end, mask):
        d = np.linalg.norm(skin.p - line_end, axis=1)
        d[~mask] = np.inf
        return np.isin(idx, np.argsort(d)[:20])

    out = {}
    tests = {
        "trunk_curl": ([f"trunk.{i:03d}" for i in range(4, TRUNK_BONES + 1)], 0, 14,
                       tip_of(trunk["axis"][0], trunk["mask"]), 0.12),
        "ear_flap": (["ear.L", "ear.L.001", "ear.L.002"], 0, 15,
                     tip_of(parts.ear_axis(skin, ear)[-1], ear), 0.04),
        "tail_swing": ([f"tail.{i:03d}" for i in range(1, TAIL_BONES + 1)], 0, 12,
                       tip_of(tail["axis"][0], tail["mask"]), 0.04),
    }
    for name, (bones, axis, deg, tip, want) in tests.items():
        d = pose(bones, axis, deg)
        moved, rest_max = float(d[tip].mean()), float(np.percentile(d[body[idx]], 99))
        out[name] = {"tip_move_m": round(moved, 3), "body_move_p99_m": round(rest_max, 4),
                     "ok": bool(moved > want * height and rest_max < 0.01 * height)}
    # A nod: the tusks must follow the skull rigidly (same distances between their points).
    if found["tusks"]:
        t = np.flatnonzero(np.isin(idx, np.flatnonzero(next(iter(found["tusks"].values())))))
        pb = game.pose.bones["head"]
        pb.rotation_mode = "XYZ"
        pb.rotation_euler = (np.radians(20), 0, 0)
        dg.update()
        now = np.array([v.co[:] for v in mesh.evaluated_get(dg).data.vertices])[t]
        pb.rotation_euler = (0, 0, 0)
        dg.update()
        stretch = np.abs(np.linalg.norm(now - now[0], axis=1) - np.linalg.norm(rest[t] - rest[t][0], axis=1)).max()
        shift = float(np.linalg.norm(now - rest[t], axis=1).mean())
        out["tusks_rigid"] = {"move_m": round(shift, 3), "stretch_m": round(float(stretch), 5),
                              "ok": bool(shift > 0.02 * height and stretch < 0.001 * height)}
    return out
