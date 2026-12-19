"""
MARA: creates Water-plugin river actors from the river centrelines that
mara/tools/terrain/build_mara_terrain.py exports (*_river_splines.json).

Before you run it:
  1. Enable the Water plugin (and restart the editor). The Landscape must use Edit Layers
     (tick "Enable Edit Layers" when creating it) so rivers can carve their channels.
  2. Import the matching heightmap (see mara/tools/terrain/README.md) and note the Landscape actor's label.

Run inside the Unreal Editor (Python Editor Script Plugin enabled), from the Output Log "Python" console:
    import mara_import_rivers
    mara_import_rivers.build(r"C:/path/to/fleeting/mara/terrain/mara_home_slice_river_splines.json",
                             landscape_label="Landscape", min_catchment_km2=20,
                             maps_json=r"C:/path/to/fleeting/mara/terrain/mara_home_slice_river_maps.json")

Points in the JSON are local to the Landscape actor (cm, X east, Y south, Z relative to the actor),
so each river actor is placed at the Landscape's location and receives the points in LOCAL space.
River width is printed per river. The Water plugin keeps width in per-point spline metadata, which this
script tries to set but cannot confirm from outside the editor. If the widths look default, set
"River Width" on the river's spline points by hand.

This script has NOT been run in Unreal yet. It uses only documented editor Python calls, and every
optional step is wrapped so a failure is printed instead of stopping the import.
"""
import json

import unreal

TAG = "MaraRivers"


def _actors():
    return unreal.get_editor_subsystem(unreal.EditorActorSubsystem)


def _find_landscape(label):
    for a in _actors().get_all_level_actors():
        if isinstance(a, unreal.LandscapeProxy) and (not label or a.get_actor_label() == label):
            return a
    raise RuntimeError(f"No Landscape actor labelled '{label}' in the open level")


def _clear_previous():
    for a in _actors().get_all_level_actors():
        if TAG in [str(t) for t in a.tags]:
            _actors().destroy_actor(a)


def _try_set_curve(actor, prop, values, what):
    """Best effort: per-point river width/depth/velocity live in UWaterSplineMetadata curves."""
    try:
        meta = actor.get_editor_property("water_spline_metadata")
        curve = meta.get_editor_property(prop)
        pts = []
        for i, v in enumerate(values):
            p = unreal.InterpCurvePointFloat()
            p.in_val = float(i)
            p.out_val = float(v)
            pts.append(p)
        curve.set_editor_property("points", pts)
        meta.set_editor_property(prop, curve)
        return True
    except Exception as e:  # property names differ between engine versions
        unreal.log_warning(f"[MaraRivers] could not set {what} automatically ({e}); set it by hand")
        return False


def _try_set_width(actor, n_points, width_cm):
    return _try_set_curve(actor, "river_width", [width_cm] * n_points, "width")


def build(json_path, landscape_label="Landscape", min_catchment_km2=20.0, clear=True, maps_json=None):
    """maps_json: optional *_river_maps.json from mara/tools/terrain/bake_river_maps.py. With it, each river also
    gets per-point depth and velocity (Manning hydraulics from its slope) instead of the plugin defaults."""
    with open(json_path, "r") as f:
        data = json.load(f)
    hydro = {}
    if maps_json:
        with open(maps_json, "r") as f:
            hydro = {r["index"]: r for r in json.load(f)["rivers"]}
    land = _find_landscape(landscape_label)
    origin = land.get_actor_location()
    if clear:
        _clear_previous()

    made = 0
    order = sorted(range(len(data["rivers"])), key=lambda k: -data["rivers"][k]["catchment_km2"])
    for i, src in enumerate(order):
        river = data["rivers"][src]
        if river["catchment_km2"] < min_catchment_km2 or len(river["points_cm"]) < 2:
            continue
        actor = _actors().spawn_actor_from_class(unreal.WaterBodyRiver, origin, unreal.Rotator(0, 0, 0))
        label = f"River_{i:02d}_{int(river['catchment_km2'])}km2"
        actor.set_actor_label(label)
        actor.tags = [TAG]
        actor.set_folder_path(TAG)

        spline = actor.get_water_spline()
        spline.clear_spline_points(False)
        # The heightmap is upsampled 30 m data, so every 4th point is plenty for a spline
        idx = list(range(0, len(river["points_cm"]), 4))
        if idx[-1] != len(river["points_cm"]) - 1:
            idx.append(len(river["points_cm"]) - 1)
        pts = [river["points_cm"][k] for k in idx]
        for x, y, z in pts:
            spline.add_spline_point(unreal.Vector(x, y, z), unreal.SplineCoordinateSpace.LOCAL, False)
        spline.update_spline()

        width_cm = river["width_m"] * 100.0
        ok = _try_set_width(actor, len(pts), width_cm)
        h = hydro.get(src)
        if h:
            _try_set_curve(actor, "depth", [h["point_depth_cm"]] * len(pts), "depth")
            # Velocity in cm/s, Manning from the bed slope; check the first river's flow speed by eye
            _try_set_curve(actor, "water_velocity_scalar", [h["point_velocity_cm_s"][k] for k in idx], "velocity")
        unreal.log(f"[MaraRivers] {label}: {len(pts)} points, width {river['width_m']} m"
                   f"{'' if ok else ' (set width by hand)'}")
        made += 1

    unreal.log(f"[MaraRivers] created {made} river actors from {json_path}")
    return made
