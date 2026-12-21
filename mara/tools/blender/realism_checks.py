"""Mechanical checks for the realism loop (doc 19 §3b).

Plain numpy, so they run in the sandbox tests and inside Blender's Python on Shiv's PC (render the frame, read
its pixels into an array, call these). Images are float arrays shaped (H, W, 3) or (H, W, 4), display-referred
(after the view transform), 0..1.
"""

from collections import deque

import numpy as np

CLIP_LEVEL = 254.5 / 255.0      # a channel at or above this shows as pure white on screen
MOTION_TARGET = 12              # aim for 12+ separately moving things per shot
MOTION_THRESHOLD = 0.02         # mean luminance change that counts as movement (quarter-res pixel)
MIN_REGION_PIXELS = 4           # smaller blobs at quarter res are noise, not a moving thing


def _rgb(img):
    a = np.asarray(img, dtype=np.float64)
    if a.ndim != 3 or a.shape[2] < 3:
        raise ValueError("expected an (H, W, 3|4) image")
    return a[..., :3]


def luminance(img):
    rgb = _rgb(img)
    return rgb @ np.array([0.2126, 0.7152, 0.0722])


def clipped_fraction(img, level=CLIP_LEVEL):
    """Share of pixels with any channel blown out. Close-ups must be 0."""
    rgb = _rgb(img)
    return float(np.mean(np.any(rgb >= level, axis=-1)))


def quarter_res(img):
    """Average 4x4 blocks (motion is checked on quarter-res frames, so render noise doesn't count as motion)."""
    a = np.asarray(img, dtype=np.float64)
    h, w = (a.shape[0] // 4) * 4, (a.shape[1] // 4) * 4
    a = a[:h, :w]
    return a.reshape(h // 4, 4, w // 4, 4, *a.shape[2:]).mean(axis=(1, 3))


def _label_count(mask, min_pixels):
    """Number of 4-connected regions of at least min_pixels True cells."""
    seen = np.zeros_like(mask, dtype=bool)
    h, w = mask.shape
    count = 0
    for y0, x0 in zip(*np.nonzero(mask)):
        if seen[y0, x0]:
            continue
        size, q = 0, deque([(y0, x0)])
        seen[y0, x0] = True
        while q:
            y, x = q.popleft()
            size += 1
            for ny, nx in ((y + 1, x), (y - 1, x), (y, x + 1), (y, x - 1)):
                if 0 <= ny < h and 0 <= nx < w and mask[ny, nx] and not seen[ny, nx]:
                    seen[ny, nx] = True
                    q.append((ny, nx))
        if size >= min_pixels:
            count += 1
    return count


def moving_regions(first, last, threshold=MOTION_THRESHOLD, min_pixels=MIN_REGION_PIXELS):
    """Count separate regions that changed between a shot's first and last frame, at quarter resolution."""
    a, b = quarter_res(luminance(first)), quarter_res(luminance(last))
    if a.shape != b.shape:
        raise ValueError("first and last frame differ in size")
    return _label_count(np.abs(a - b) >= threshold, min_pixels)


def shot_passes(critic_scores, looks_cg_votes, target):
    """Two (or more) fresh critics score a shot out of 10. It passes only if every critic reaches the target and
    none says a stranger would call it CG."""
    scores = list(critic_scores)
    if len(scores) < 2:
        raise ValueError("need at least two critics")
    if any(not 0 <= s <= 10 for s in scores):
        raise ValueError("scores are out of 10")
    return min(scores) >= target and not any(looks_cg_votes)


def weakest_first(part_scores):
    """Order a scene's parts (grass, acacia, soil, water, ...) by score, lowest first: fix in this order."""
    return [name for name, _ in sorted(part_scores.items(), key=lambda kv: (kv[1], kv[0]))]
