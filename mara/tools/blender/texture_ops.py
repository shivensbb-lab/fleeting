"""Texture fixes for generated animal models, in plain numpy (no Blender needed, so they unit-test anywhere).

Images are float arrays of shape (H, W, C) in 0..1, linear colour. A boolean `mask` (H, W) marks texels that belong to
the model (inside a UV island); everything else is ignored and left untouched.

Why: AI generators paint the lighting of their reference renders into the colour map (top bright, belly dark, dark
cavities). Under Lumen that light is added a second time and the animal looks flat and fake. `delight` removes it:
the painted light follows the surface direction, so a low-order fit of brightness against the world-space normal
finds it, and dividing it out keeps the real pattern (stripes, spots) and drops the lighting.
"""
import numpy as np

LUMA = np.array([0.2126, 0.7152, 0.0722])


def luminance(rgb):
    return rgb[..., :3] @ LUMA


def _sh_basis(n):
    """Order-2 spherical-harmonic style basis of a unit normal (N, 3) -> (N, 9). Smooth light only, no detail."""
    x, y, z = n[:, 0], n[:, 1], n[:, 2]
    return np.stack([np.ones_like(x), x, y, z, x * y, y * z, x * z, x * x - y * y, 3 * z * z - 1], axis=1)


def _fit_shading(loglum, normals, k=3, iters=3):
    """Directional shading (log units, per texel) painted into a map.

    Model: log brightness = albedo class offset + smooth function of surface direction. Texels are grouped into `k`
    brightness classes (stripes, patches, mane...) so the pattern itself isn't mistaken for light, then the classes'
    offsets and the shared direction terms are solved together; grouping and fit are repeated on the de-shaded values.
    """
    basis = _sh_basis(_unit(normals))[:, 1:]
    shade = np.zeros_like(loglum)
    for _ in range(iters):
        flat = loglum - shade
        centers = np.quantile(flat, (np.arange(k) + 0.5) / k)
        for _ in range(10):
            labels = np.argmin(np.abs(flat[:, None] - centers[None, :]), axis=1)
            centers = np.array([flat[labels == c].mean() if np.any(labels == c) else centers[c] for c in range(k)])
        onehot = np.eye(k)[labels]
        coef, *_ = np.linalg.lstsq(np.hstack([onehot, basis]), loglum, rcond=None)
        shade = basis @ coef[k:]
        shade -= shade.mean()
    return shade


def lighting_score(rgb, normal_ws, mask):
    """Strength of light painted into a colour map: spread (std, natural-log units) of the brightness explained by
    surface direction. ~0 for a clean albedo map; 0.2+ is clearly visible top-lit / dark-belly shading."""
    lum = np.log(np.clip(luminance(rgb)[mask], 1e-4, None))
    return float(_fit_shading(lum, normal_ws[mask]).std())


def delight(rgb, normal_ws, mask, ao=None, ao_strength=0.5, max_gain=2.5, strength=1.0):
    """Remove light painted into a colour map.

    rgb: (H, W, 3) baked base colour. normal_ws: (H, W, 3) world-space normals baked on the same UVs (-1..1).
    ao: optional (H, W) ambient occlusion (1 = open); cavity darkening is divided out first, by `ao_strength`.
    strength: 0..1, how much of the found shading to remove. Caution: many antelopes are really darker on the back than
    the belly (countershading), which looks like light from below; compare with reference photos and lower `strength`
    for those species (per-species value in the prep config).
    Returns a new array; texels outside `mask` are unchanged. The overall brightness (mean luminance) is kept.
    """
    out = rgb.astype(np.float64).copy()
    lum = np.clip(luminance(out), 1e-4, None)
    vals = out[mask][:, :3]
    gain = np.ones(len(vals))
    if ao is not None:
        a = np.clip(ao[mask], 0.05, 1.0)
        gain /= np.clip(1.0 - ao_strength * (1.0 - a), 0.2, 1.0)
    shade = _fit_shading(np.log(lum[mask] * gain), normal_ws[mask])
    gain *= np.clip(np.exp(-strength * shade), 1.0 / max_gain, max_gain)
    vals = vals * gain[:, None]
    before = lum[mask].mean()
    after = max(float(luminance(vals).mean()), 1e-6)
    out[mask, :3] = np.clip(vals * (before / after), 0.0, 1.0)
    return out


def roughness_map(rgb, mask, base=0.78, spread=0.12):
    """Hide/fur roughness: mostly rough, darker texels (wet, oily, dense hair) a little smoother."""
    lum = luminance(rgb)
    rough = np.full(lum.shape, base)
    if mask.any():
        m = lum[mask]
        rel = (m - m.mean()) / (m.std() + 1e-6)
        rough[mask] = base + spread * np.clip(rel, -2, 2) / 2
    return np.clip(rough, 0.35, 1.0)


def pack_orm(ao, roughness, metallic=None):
    """Unreal's packed mask: R = ambient occlusion, G = roughness, B = metallic (animals: 0). Linear, not sRGB."""
    metallic = np.zeros_like(roughness) if metallic is None else metallic
    return np.stack([ao, roughness, metallic], axis=-1)


def to_directx_normal(normal_rgb):
    """Blender bakes OpenGL tangent normals (+Y up); Unreal expects DirectX (+Y down): flip green."""
    out = normal_rgb.copy()
    out[..., 1] = 1.0 - out[..., 1]
    return out


def dilate(img, mask, steps=16):
    """Bleed island colours outward so mip-maps and texture filtering don't pull in the black background."""
    img = img.copy()
    filled = mask.copy()
    for _ in range(steps):
        acc = np.zeros_like(img)
        cnt = np.zeros(mask.shape)
        for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            src = np.roll(filled, (dy, dx), axis=(0, 1))
            acc += np.roll(img, (dy, dx), axis=(0, 1)) * src[..., None]
            cnt += src
        grow = (~filled) & (cnt > 0)
        if not grow.any():
            break
        img[grow] = acc[grow] / cnt[grow][:, None]
        filled |= grow
    return img


def _unit(v):
    return v / np.clip(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9, None)
