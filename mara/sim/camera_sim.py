"""First-person camera on foot and in the vehicle (doc 14 §7: on foot is first person). The reference for
MaraCamera.h, checked on shared vectors (make_camera_vectors.py).

Head bob from walking speed and tiredness, the binocular zoom, smoothing that never overshoots, and how far you can
turn your head sitting in the vehicle. Metres, seconds, degrees. Numbers are game feel, tuned in play.
"""
import math

WALK_REF_MPS = 1.4            # an ordinary walking pace
BOB_VERTICAL_M = 0.018        # at walking pace, rested
BOB_LATERAL_M = 0.010
RUN_MPS = 3.0                 # above this the stride lengthens and the bob grows
MAX_CADENCE_HZ = 3.2          # strides per second never go past this
FATIGUE_BOB = 0.6             # tired: +60% bob at full fatigue
BASE_FOV_DEG = 90.0           # horizontal, 16:9
SEATED_YAW_DEG = 150.0        # you can look nearly behind you from a game-drive seat
SEATED_PITCH_UP_DEG = 70.0
SEATED_PITCH_DOWN_DEG = 55.0
STANDING_PITCH_DEG = 80.0     # on foot, or standing at the roof hatch: turn freely, pitch limited


def cadence_hz(speed_mps):
    """Strides per second (one stride = left + right foot)."""
    if speed_mps <= 0.05:
        return 0.0
    return min(MAX_CADENCE_HZ, 0.9 * math.sqrt(speed_mps / WALK_REF_MPS) + 0.05)


def advance_phase(phase, speed_mps, dt):
    """Stride phase in radians, kept in [0, 2*pi)."""
    return math.fmod(phase + 2.0 * math.pi * cadence_hz(speed_mps) * dt, 2.0 * math.pi)


def bob_offset(phase, speed_mps, fatigue01):
    """(lateral, vertical) head offset in metres. Vertical dips twice a stride (each footfall), lateral once."""
    s = min(speed_mps / WALK_REF_MPS, 1.0)
    if speed_mps > RUN_MPS:
        s *= 1.0 + 0.5 * min((speed_mps - RUN_MPS) / RUN_MPS, 1.0)
    k = s * (1.0 + FATIGUE_BOB * min(max(fatigue01, 0.0), 1.0))
    return BOB_LATERAL_M * k * math.sin(phase), -BOB_VERTICAL_M * k * abs(math.sin(phase))


def binocular_fov(base_fov_deg, magnification):
    """Field of view through binoculars of this magnification (8x, 10x)."""
    return math.degrees(2.0 * math.atan(math.tan(math.radians(base_fov_deg) / 2.0) / max(magnification, 1.0)))


def smooth_damp(current, target, velocity, smooth_time, dt):
    """Critically damped spring toward target (Game Programming Gems 4, 1.10). Returns (value, velocity).
    Never overshoots the target."""
    smooth_time = max(1e-4, smooth_time)
    omega = 2.0 / smooth_time
    x = omega * dt
    exp = 1.0 / (1.0 + x + 0.48 * x * x + 0.235 * x * x * x)
    change = current - target
    temp = (velocity + omega * change) * dt
    velocity = (velocity - omega * temp) * exp
    out = target + (change + temp) * exp
    if (target - current > 0.0) == (out > target):
        out = target
        velocity = (out - target) / dt if dt > 0 else 0.0
    return out, velocity


def wrap180(deg):
    d = math.fmod(deg + 180.0, 360.0)
    if d < 0:
        d += 360.0
    return d - 180.0


def clamp_look(yaw_rel_deg, pitch_deg, seated):
    """Look direction relative to the body (or the vehicle's nose when seated): (yaw, pitch) after the limits."""
    yaw = wrap180(yaw_rel_deg)
    if seated:
        return (min(max(yaw, -SEATED_YAW_DEG), SEATED_YAW_DEG),
                min(max(pitch_deg, -SEATED_PITCH_DOWN_DEG), SEATED_PITCH_UP_DEG))
    return yaw, min(max(pitch_deg, -STANDING_PITCH_DEG), STANDING_PITCH_DEG)
