"""Checks for herd_sim.py: reactions follow doc 15's rules for every species, and steering behaves."""
import csv
import math
import os

import herd_sim as h

NAMES = [r["Name"] for r in csv.DictReader(open(os.path.join(h.DATA_DIR, "DT_SpeciesBehaviour.csv")))]


def test_every_species_has_params():
    for n in NAMES:
        p = h.species_params(n)
        walk, trot, run, sprint = p["speeds"]
        assert 0 <= walk <= trot <= run <= sprint, n
        assert p["walks"] == (walk > 0) and (p["walks"] or p["fly_mps"] > 0), n
        assert p["foot_alert_m"] > 0 and p["vehicle_alert_m"] >= 0 and p["spacing_m"] > 0, n
        # People on foot never worry an animal less than a vehicle does
        assert p["foot_reaction"] >= p["vehicle_reaction"], n


def test_calm_outside_alert_distance():
    for r in range(6):
        assert h.reaction_state(r, 100.0, 50.0) == h.CALM
    assert h.reaction_state(h.CALM, 1.0, 50.0) == h.CALM


def test_fast_approach_widens_alert():
    # 60 m is outside a 50 m alert at walking pace, inside it at speed (up to 75 m)
    assert h.reaction_state(h.WATCH, 60.0, 50.0, 0.5) == h.CALM
    assert h.reaction_state(h.WATCH, 60.0, 50.0, 10.0) == h.WATCH
    # Moving away never widens it
    assert h.reaction_state(h.WATCH, 60.0, 50.0, -10.0) == h.CALM


def test_chargers_warn_first():
    for r in (h.MOCK_CHARGE, h.CHARGE):
        assert h.reaction_state(r, 40.0, 50.0) == h.WATCH      # warning zone
        assert h.reaction_state(r, 20.0, 50.0) == r            # the charge
    assert h.reaction_state(h.MOCK_CHARGE, 10.0, 50.0) == h.MOVE_OFF  # bluff over
    assert h.reaction_state(h.CHARGE, 10.0, 50.0) == h.CHARGE         # a real charge doesn't stop


def test_escalation_close_in():
    assert h.reaction_state(h.WATCH, 30.0, 50.0) == h.WATCH
    assert h.reaction_state(h.WATCH, 10.0, 50.0) == h.MOVE_OFF
    assert h.reaction_state(h.MOVE_OFF, 10.0, 50.0) == h.FLEE
    assert h.reaction_state(h.FLEE, 10.0, 50.0) == h.FLEE


def test_state_speeds():
    sp = (1.0, 3.0, 10.0, 15.0)
    assert h.state_speed(h.WATCH, *sp) == 0
    assert h.state_speed(h.CALM, *sp) == 1.0
    assert h.state_speed(h.MOVE_OFF, *sp) == 1.3
    assert h.state_speed(h.FLEE, *sp) == 10.0 and h.state_speed(h.CHARGE, *sp) == 15.0


def _run(state, steps=200, dt=0.1, start=(0.0, 0.0), threat=(-20.0, 0.0), goal=(0.0, 0.0), neighbours=()):
    px, py = start
    vx = vy = yaw = 0.0
    for _ in range(steps):
        px, py, vx, vy, yaw = h.step(px, py, vx, vy, yaw, goal[0], goal[1], list(neighbours), threat[0], threat[1],
                                     state, (1.4, 3.5, 12.0, 16.0), 4.0, dt)
    return px, py, vx, vy, yaw


def test_flee_moves_away_and_reaches_run_speed():
    px, py, vx, vy, yaw = _run(h.FLEE)
    assert px > 100 and abs(py) < 1e-6
    assert math.isclose(math.hypot(vx, vy), 12.0, rel_tol=1e-6)
    assert abs(yaw) < 1e-6  # facing away from the threat (+x)


def test_charge_heads_for_threat():
    px, _, _, _, yaw = _run(h.CHARGE, steps=10)
    assert px < 0 and abs(abs(yaw) - 180) < 1e-6


def test_watch_stops_and_faces_threat():
    px, py, vx, vy, yaw = h.step(0, 0, 2.0, 0, 0, 0, 0, [], 0.0, 30.0, h.WATCH, (1.4, 3.5, 12, 16), 4.0, 1.0)
    assert math.hypot(vx, vy) < 2.0 and abs(yaw - 90) < 1e-6


def test_calm_walks_to_goal_and_stops():
    px, py, vx, vy, _ = _run(h.CALM, steps=400, goal=(20.0, 5.0))
    assert math.hypot(px - 20, py - 5) < h.ARRIVE_M + 0.2 and math.hypot(vx, vy) < 0.5


def test_separation_pushes_apart():
    px, py, _, _, _ = _run(h.CALM, steps=30, neighbours=[(1.0, 0.0)])
    assert px < -1.0  # pushed away from a neighbour 1 m off, to about the 4 m spacing
    px, py, _, _, _ = _run(h.CALM, steps=30, neighbours=[(10.0, 0.0)])
    assert abs(px) < 1e-9  # a neighbour beyond the spacing doesn't push


def test_acceleration_limited():
    _, _, vx, vy, _ = h.step(0, 0, 0, 0, 0, 0, 0, [], -10, 0, h.FLEE, (1.4, 3.5, 12, 16), 4.0, 0.1)
    assert math.isclose(math.hypot(vx, vy), 0.6)


def test_gaits():
    assert [h.gait(s, 1.4, 3.5, 12.0) for s in (0.0, 1.4, 3.0, 9.0, 12.0, 15.0)] == [0, 1, 2, 3, 3, 4]
