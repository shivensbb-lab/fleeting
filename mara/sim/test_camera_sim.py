"""Checks for camera_sim.py."""
import math

import camera_sim as c


def test_no_bob_standing_still():
    assert c.cadence_hz(0.0) == 0.0
    assert c.advance_phase(1.0, 0.0, 0.5) == 1.0
    assert c.bob_offset(1.0, 0.0, 1.0) == (0.0, 0.0)


def test_bob_grows_with_speed_and_fatigue():
    def peak(speed, fatigue):
        return max(-c.bob_offset(p / 50 * math.pi, speed, fatigue)[1] for p in range(100))
    assert peak(0.7, 0) < peak(1.4, 0) < peak(5.0, 0)
    assert math.isclose(peak(1.4, 1.0), peak(1.4, 0.0) * 1.6, rel_tol=1e-6)
    assert peak(1.4, 0.0) <= c.BOB_VERTICAL_M + 1e-12


def test_head_only_dips():
    for p in range(100):
        assert c.bob_offset(p * 0.07, 2.0, 0.5)[1] <= 0.0


def test_cadence_limits():
    assert 0.9 < c.cadence_hz(1.4) < 1.0
    assert c.cadence_hz(30.0) == c.MAX_CADENCE_HZ


def test_binoculars():
    assert math.isclose(c.binocular_fov(90.0, 1.0), 90.0)
    f8 = c.binocular_fov(90.0, 8.0)
    assert 14.0 < f8 < 14.3  # 2*atan(1/8)
    assert c.binocular_fov(90.0, 10.0) < f8


def test_smooth_damp_converges_without_overshoot():
    x, v = 0.0, 0.0
    for _ in range(300):
        x, v = c.smooth_damp(x, 10.0, v, 0.3, 1 / 60)
        assert x <= 10.0
    assert abs(x - 10.0) < 1e-3
    x, v = 10.0, 0.0
    for _ in range(300):
        x, v = c.smooth_damp(x, -5.0, v, 0.2, 1 / 30)
        assert x >= -5.0


def test_look_limits():
    assert c.clamp_look(170.0, 0.0, True) == (150.0, 0.0)
    assert c.clamp_look(-200.0, 0.0, True) == (150.0, 0.0)  # -200 is 160 the other way
    assert c.clamp_look(10.0, -80.0, True) == (10.0, -55.0)
    assert c.clamp_look(179.0, 89.0, False) == (179.0, 80.0)
    assert c.wrap180(540.0) == -180.0 and c.wrap180(-190.0) == 170.0
