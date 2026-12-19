import numpy as np

from texture_ops import delight, dilate, lighting_score, luminance, pack_orm, roughness_map, to_directx_normal


def _sphere_normals(h=96, w=192):
    """A lat-long sphere's normals laid out as a texture: every surface direction appears once."""
    v, u = np.meshgrid(np.linspace(0.02, 0.98, h), np.linspace(0, 1, w, endpoint=False), indexing="ij")
    th, ph = v * np.pi, u * 2 * np.pi
    n = np.stack([np.sin(th) * np.cos(ph), np.sin(th) * np.sin(ph), np.cos(th)], axis=-1)
    return n, u


def _zebra(u):
    stripes = (np.sin(u * 2 * np.pi * 9) > 0).astype(float)
    alb = 0.08 + 0.75 * stripes
    return np.repeat(alb[..., None], 3, axis=-1), stripes


def test_delight_removes_painted_light_and_keeps_stripes():
    n, u = _sphere_normals()
    albedo, stripes = _zebra(u)
    light = 0.35 + 0.65 * np.clip(n[..., 2] * 0.8 + 0.3, 0, 1)  # sun from above, belly in shadow
    painted = albedo * light[..., None]
    mask = np.ones(u.shape, bool)
    assert lighting_score(painted, n, mask) > 0.2
    fixed = delight(painted, n, mask)
    assert lighting_score(fixed, n, mask) < 0.03
    lum = luminance(fixed)
    white, black = lum[stripes > 0].mean(), lum[stripes == 0].mean()
    assert white / black > 5  # stripes survive
    top, belly = lum[(n[..., 2] > 0.6) & (stripes > 0)].mean(), lum[(n[..., 2] < -0.6) & (stripes > 0)].mean()
    assert abs(top - belly) / top < 0.15  # same white on back and belly
    assert abs(lum.mean() - luminance(painted).mean()) < 1e-6  # overall brightness kept


def test_delight_leaves_clean_maps_and_background_alone():
    n, u = _sphere_normals()
    albedo, _ = _zebra(u)
    mask = np.ones(u.shape, bool)
    mask[:, :20] = False
    fixed = delight(albedo, n, mask)
    assert lighting_score(albedo, n, mask) < 0.03
    ratio = luminance(fixed)[mask] / luminance(albedo)[mask]
    assert ratio.min() > 0.97 and ratio.max() < 1.03
    assert np.array_equal(fixed[~mask], albedo[~mask])


def test_delight_divides_out_cavity_ao():
    n, u = _sphere_normals()
    albedo = np.full(u.shape + (3,), 0.5)
    ao = np.where(np.sin(u * 2 * np.pi * 7) > 0, 1.0, 0.5)  # cavities in a pattern, not by direction
    painted = albedo * (1 - 0.5 * (1 - ao))[..., None]
    fixed = delight(painted, n, np.ones(u.shape, bool), ao=ao, ao_strength=0.5)
    lum = luminance(fixed)
    assert lum.std() < 0.01


def test_delight_strength_zero_is_identity_and_half_is_between():
    n, u = _sphere_normals()
    albedo, _ = _zebra(u)
    painted = albedo * (0.5 + 0.5 * np.clip(n[..., 2] + 0.5, 0, 1))[..., None]
    mask = np.ones(u.shape, bool)
    assert np.allclose(delight(painted, n, mask, strength=0.0), painted)
    s_full = lighting_score(delight(painted, n, mask), n, mask)
    s_half = lighting_score(delight(painted, n, mask, strength=0.5), n, mask)
    assert s_full < s_half < lighting_score(painted, n, mask)


def test_orm_roughness_and_normals():
    rgb = np.random.default_rng(1).random((8, 8, 3))
    mask = np.ones((8, 8), bool)
    r = roughness_map(rgb, mask)
    assert r.min() >= 0.35 and r.max() <= 1.0 and abs(r.mean() - 0.78) < 0.05
    orm = pack_orm(np.ones((8, 8)), r)
    assert orm.shape == (8, 8, 3) and np.all(orm[..., 2] == 0) and np.array_equal(orm[..., 1], r)
    flat = np.tile([0.5, 0.7, 1.0], (2, 2, 1))
    assert np.allclose(to_directx_normal(flat)[..., 1], 0.3)


def test_dilate_bleeds_into_background_only():
    img = np.zeros((10, 10, 3))
    mask = np.zeros((10, 10), bool)
    img[4:6, 4:6] = [1, 0.5, 0.25]
    mask[4:6, 4:6] = True
    out = dilate(img, mask, steps=3)
    assert np.allclose(out[1, 4], [1, 0.5, 0.25]) and np.allclose(out[4:6, 4:6], img[4:6, 4:6])
