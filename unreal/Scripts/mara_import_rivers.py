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
                             landscape_label="Landscape", min_catchment_km2=20)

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


def _try_set_width(actor, n_points, width_cm):
    """Best effort: per-point river width lives in UWaterSplineMetadata."""
    try:
        meta = actor.get_editor_property("water_spline_metadata")
        curve = meta.get_editor_property("river_width")
        pts = []
        for i in range(n_points):
            p = unreal.InterpCurvePointFloat()
            p.in_val = float(i)
            p.out_val = float(width_cm)
            pts.append(p)
        curve.set_editor_property("points", pts)
        meta.set_editor_property("river_width", curve)
        return True
    except Exception as e:  # property names differ between engine versions
        unreal.log_warning(f"[MaraRivers] could not set width automatically ({e}); set it by hand")
        return False


def build(json_path, landscape_label="Landscape", min_catchment_km2=20.0, clear=True):
    with open(json_path, "r") as f:
        data = json.load(f)
    land = _find_landscape(landscape_label)
    origin = land.get_actor_location()
    if clear:
        _clear_previous()

    made = 0
    for i, river in enumerate(sorted(data["rivers"], key=lambda r: -r["catchment_km2"])):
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
        pts = river["points_cm"][::4] + ([river["points_cm"][-1]] if (len(river["points_cm"]) - 1) % 4 else [])
        for x, y, z in pts:
            spline.add_spline_point(unreal.Vector(x, y, z), unreal.SplineCoordinateSpace.LOCAL, False)
        spline.update_spline()

        width_cm = river["width_m"] * 100.0
        ok = _try_set_width(actor, len(pts), width_cm)
        unreal.log(f"[MaraRivers] {label}: {len(pts)} points, width {river['width_m']} m"
                   f"{'' if ok else ' (set width by hand)'}")
        made += 1

    unreal.log(f"[MaraRivers] created {made} river actors from {json_path}")
    return made
