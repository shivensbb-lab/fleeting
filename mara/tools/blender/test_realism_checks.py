import numpy as np
import pytest

from realism_checks import (
    CLIP_LEVEL,
    clipped_fraction,
    moving_regions,
    quarter_res,
    shot_passes,
    weakest_first,
)


def _frame(h=128, w=192, value=0.4):
    return np.full((h, w, 3), value)


def test_clipped_fraction_counts_blown_pixels_only():
    img = _frame()
    assert clipped_fraction(img) == 0.0
    img[:16, :12] = 1.0                       # 192 of 24576 pixels blown
    img[20, 20] = [CLIP_LEVEL - 0.01, 0.5, 0.5]  # bright but not clipped
    assert clipped_fraction(img) == pytest.approx(192 / (128 * 192))
    rgba = np.concatenate([img, np.ones((128, 192, 1))], axis=-1)  # alpha at 1 must not count
    assert clipped_fraction(rgba) == pytest.approx(192 / (128 * 192))


def test_quarter_res_averages_blocks():
    img = np.arange(64, dtype=float).reshape(8, 8)
    q = quarter_res(img)
    assert q.shape == (2, 2)
    assert q[0, 0] == pytest.approx(img[:4, :4].mean())


def test_still_shot_has_no_moving_regions_and_noise_is_ignored():
    rng = np.random.default_rng(1)
    a = _frame() + rng.normal(0, 0.01, (128, 192, 3))   # render noise, per pixel
    b = _frame() + rng.normal(0, 0.01, (128, 192, 3))
    assert moving_regions(a, b) == 0


def test_counts_each_separate_moving_thing():
    a, b = _frame(), _frame()
    spots = [(8, 8), (8, 60), (8, 120), (60, 8), (60, 60), (60, 120), (100, 30), (100, 90), (100, 160),
             (30, 170), (80, 170), (110, 120)]
    for y, x in spots:                         # 12 separate things, each 12x12 px (3x3 at quarter res)
        b[y:y + 12, x:x + 12] += 0.2
    b[0, 0] += 0.5                             # a single-pixel change is too small to count
    assert moving_regions(a, b) == 12


def test_shot_passes_needs_every_critic_on_target_and_no_cg_vote():
    assert shot_passes([8.5, 9], [False, False], target=8.5)
    assert not shot_passes([8.5, 8], [False, False], target=8.5)
    assert not shot_passes([9, 9.5], [False, True], target=8.5)
    with pytest.raises(ValueError):
        shot_passes([9], [False], target=8)
    with pytest.raises(ValueError):
        shot_passes([9, 11], [False, False], target=8)


def test_weakest_part_is_fixed_first():
    scores = {"grass": 6, "acacia": 7.5, "soil": 8, "river water": 4, "dust": 6, "sky": 9}
    assert weakest_first(scores)[:3] == ["river water", "dust", "grass"]
