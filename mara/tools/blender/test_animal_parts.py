import numpy as np

import animal_parts as parts


def tube(line, radius, sides=12):
    """Open tube mesh around a polyline that runs in the Y-Z plane."""
    line = np.asarray(line, float)
    pts, faces = [], []
    for i, c in enumerate(line):
        t = line[min(i + 1, len(line) - 1)] - line[max(i - 1, 0)]
        t /= np.linalg.norm(t)
        u, v = np.array([1.0, 0, 0]), np.cross(t, [1.0, 0, 0])
        r = radius(i) if callable(radius) else radius
        pts += [c + r * (np.cos(a) * u + np.sin(a) * v) for a in np.linspace(0, 2 * np.pi, sides, endpoint=False)]
    for i in range(len(line) - 1):
        for k in range(sides):
            a, b = i * sides + k, i * sides + (k + 1) % sides
            faces += [(a, b, b + sides), (a, b + sides, a + sides)]
    return np.array(pts), faces


def curl(n=60):
    a = np.linspace(0, 1.5 * np.pi, n)  # three quarters of a circle: a height-based slice would cut it twice
    return np.stack([np.zeros(n), np.cos(a), np.sin(a)], 1)


def test_trace_follows_a_curled_tube():
    line = curl()
    skin = parts.Skin(*tube(line, 0.1))
    axis, radii, mask = parts.trace_tube(skin, skin.index[0], 0.1, 0.3)
    assert abs(parts.length(axis) - parts.length(line)) < 0.35
    off_circle = np.abs(np.linalg.norm(axis[2:, 1:], axis=1) - 1)
    assert off_circle.max() < 0.05
    assert mask.mean() > 0.9


def test_trace_stops_where_the_tube_joins_the_body():
    line = np.stack([np.zeros(60), np.zeros(60), np.linspace(0, 3, 60)], 1)
    skin = parts.Skin(*tube(line, lambda i: 0.1 if i < 40 else 0.8))
    axis, _, mask = parts.trace_tube(skin, skin.index[0], 0.1, 0.3)
    assert 1.7 < axis[-1][2] < 2.2
    assert skin.p[mask][:, 2].max() < 2.3


def test_split_vertices_are_welded():
    pts, faces = tube(curl(10), 0.1)
    loose = np.array([pts[i] for f in faces for i in f])  # every triangle with its own three points
    skin = parts.Skin(loose, [(3 * i, 3 * i + 1, 3 * i + 2) for i in range(len(faces))])
    assert len(skin.p) == len(pts)
    assert len(skin.components(np.ones(len(skin.p), bool))) == 1


def test_resample_is_even_and_keeps_the_ends():
    out = parts.resample(curl(), 12)
    gaps = np.linalg.norm(np.diff(out, axis=0), axis=1)
    assert len(out) == 13 and gaps.max() / gaps.min() < 1.05
    assert np.allclose(out[[0, -1]], curl()[[0, -1]])
