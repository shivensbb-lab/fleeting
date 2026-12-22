"""Finds an animal's trunk, tail, ears and tusks on its own mesh, so a rig can be fitted to them (numpy only, no Blender).

The mesh faces -Y, stands on z = 0 and has +X on the animal's left (prep_animal.py's output). Distances are measured
along the skin, not through the air, so a trunk is followed the same way whether it hangs straight or curls.
"""
import heapq

import numpy as np


class Skin:
    """Mesh as a graph of welded points. `index[i]` is the welded point of original vertex i."""

    def __init__(self, points, faces, weld=1e-4):
        points = np.asarray(points, float)
        _, first, inv = np.unique(np.round(points / weld).astype(np.int64), axis=0, return_index=True,
                                  return_inverse=True)
        self.index = inv.reshape(-1)
        self.p = points[first]
        self.adj = [dict() for _ in range(len(self.p))]
        for f in faces:
            ids = [int(self.index[i]) for i in f]
            for a, b in zip(ids, ids[1:] + ids[:1]):
                if a != b:
                    self.adj[a][b] = self.adj[b][a] = float(np.linalg.norm(self.p[a] - self.p[b]))
        self.edges = np.array([(i, j) for i, n in enumerate(self.adj) for j in n if i < j], int).reshape(-1, 2)
        lengths = np.linalg.norm(self.p[self.edges[:, 0]] - self.p[self.edges[:, 1]], axis=1)
        self.edge = float(np.median(lengths)) if len(lengths) else 0.0

    def distances(self, sources):
        d = np.full(len(self.p), np.inf)
        heap = [(0.0, int(s)) for s in sources]
        for _, s in heap:
            d[s] = 0.0
        while heap:
            w, i = heapq.heappop(heap)
            if w > d[i]:
                continue
            for j, e in self.adj[i].items():
                if w + e < d[j]:
                    d[j] = w + e
                    heapq.heappush(heap, (w + e, j))
        return d

    def components(self, mask):
        """Connected pieces of the masked points, biggest first."""
        todo, out = set(np.flatnonzero(mask).tolist()), []
        while todo:
            stack = [todo.pop()]
            piece = []
            while stack:
                i = stack.pop()
                piece.append(i)
                for j in self.adj[i]:
                    if j in todo:
                        todo.remove(j)
                        stack.append(j)
            out.append(np.array(sorted(piece)))
        return sorted(out, key=len, reverse=True)


def trace_tube(skin, tip, step, max_radius, jump=1.4, max_length=np.inf):
    """Follow a tube (trunk, tail, tusk) from its tip to where it joins the body. Returns (axis points tip -> root,
    radii, member mask). It ends where the ring gets wider than max_radius or suddenly wider than the last few.
    Rings are cut across the edges, so long thin triangles are fine."""
    d = skin.distances([tip])
    a, b = skin.edges[:, 0], skin.edges[:, 1]
    swap = d[a] > d[b]
    a, b = np.where(swap, b, a), np.where(swap, a, b)
    axis, radii = [skin.p[tip]], [0.0]
    member = np.zeros(len(skin.p), bool)
    member[tip] = True
    reach = max_radius + 1.5 * step
    k = 1
    while k * step <= max_length:
        level = k * step
        cut = (d[a] < level) & (d[b] >= level) & np.isfinite(d[b])
        f = ((level - d[a][cut]) / (d[b][cut] - d[a][cut]))[:, None]
        ring = skin.p[a[cut]] * (1 - f) + skin.p[b[cut]] * f
        ring = ring[np.linalg.norm(ring - axis[-1], axis=1) < reach]  # not the far side of the animal
        if len(ring) < 3:
            break
        centre = ring.mean(0)
        r = float(np.linalg.norm(ring - centre, axis=1).mean())
        if r > max_radius or (len(radii) > 5 and r > jump * float(np.median(radii[-4:]))):
            break
        band = (d >= level - step) & (d < level)
        member |= band & (np.linalg.norm(skin.p - centre, axis=1) < reach)
        axis.append(centre)
        radii.append(r)
        k += 1
    return np.array(axis), np.array(radii), member


def resample(line, n):
    """n + 1 points evenly spaced along a polyline (n bones)."""
    line = np.asarray(line, float)
    s = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(line, axis=0), axis=1))])
    t = np.linspace(0, s[-1], n + 1)
    return np.stack([np.interp(t, s, line[:, k]) for k in range(3)], 1)


def length(line):
    return float(np.linalg.norm(np.diff(np.asarray(line), axis=0), axis=1).sum())


def find_parts(skin, thickness):
    """Elephant parts. `thickness` = depth of the body straight in from each welded point (m).
    Returns {trunk, tail: {axis, radii, mask}, ears, tusks: {"L"/"R": mask}}; a part that isn't found is left out."""
    p, H = skin.p, float(np.ptp(skin.p[:, 2]))
    cx = (p[:, 0].min() + p[:, 0].max()) / 2
    x = p[:, 0] - cx
    y0, y1 = p[:, 1].min(), p[:, 1].max()
    ymid = (y0 + y1) / 2
    from_body = skin.distances(np.flatnonzero(np.abs(p[:, 1] - ymid) < max(0.01 * (y1 - y0), skin.edge)))
    from_body[~np.isfinite(from_body)] = -1
    out = {"ears": {}, "tusks": {}}
    for name, end, max_r in (("trunk", p[:, 1] < ymid, 0.075), ("tail", p[:, 1] > ymid, 0.04)):
        near = end & (np.abs(x) < 0.06 * H)
        if not near.any():
            continue
        tip = int(np.flatnonzero(near)[np.argmax(from_body[near])])
        axis, radii, mask = trace_tube(skin, tip, 0.015 * H, max_r * H, max_length=1.2 * H)
        if len(axis) > 5:
            out[name] = {"axis": axis, "radii": radii, "mask": mask}
    # The rim of a thin sheet looks thick (the ray runs along the sheet), so take the thinnest value close by.
    for _ in range(2):
        thickness = np.array([min([thickness[i]] + [thickness[j] for j in skin.adj[i]]) for i in range(len(p))])
    trunk = out["trunk"]["mask"] if "trunk" in out else np.zeros(len(p), bool)
    front = p[:, 1] < y0 + 0.5 * (y1 - y0)
    thin = (thickness < 0.055 * H) & front & ~trunk & (p[:, 2] > 0.2 * H)
    for side, sel in (("L", x > 0.03 * H), ("R", x < -0.03 * H)):
        pieces = [c for c in skin.components(thin & sel) if len(c) >= 12]
        # An ear is a wide sheet (two large directions), a tusk is a rod (one).
        ears, rods = [], []
        for c in pieces:
            sv = np.sqrt(np.clip(np.linalg.eigvalsh(np.cov(p[c].T)), 0, None))[::-1]
            if sv[1] > 0.4 * sv[0] and sv[0] > 0.06 * H:
                ears.append(c)
            elif sv[0] > 0.03 * H and sv[1] < 0.4 * sv[0]:
                rods.append(c)
        for key, found in (("ears", ears), ("tusks", rods)):
            if found:
                m = np.zeros(len(p), bool)
                m[found[0]] = True
                out[key][side] = m
    return out


def ear_axis(skin, mask):
    """Hinge (where the ear meets the head) -> middle -> far edge, as a polyline."""
    ids = np.flatnonzero(mask)
    hinge = [i for i in ids if any(not mask[j] for j in skin.adj[i])]
    if not hinge:
        return None
    d = skin.distances(hinge)[ids]
    far = d.max()
    line = [skin.p[hinge].mean(0)]
    for lo, hi in ((0.3, 0.5), (0.6, 0.8), (0.92, 1.01)):
        sel = ids[(d >= lo * far) & (d < hi * far)]
        if len(sel):
            line.append(skin.p[sel].mean(0))
    return np.array(line)
