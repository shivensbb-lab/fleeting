"""One-time setup inside the Unreal editor: imports every MARA table, the Kifaru, and builds a small test map.

Started by init_unreal.py. Every step is separate: a failure is written to Saved/MaraSetup.txt and the rest still runs.
Never replaces a map or model that already exists; tables are refilled from the CSVs.
Not run in Unreal yet: the sandbox only checks it against a stand-in for the `unreal` module.
"""
import json
import os

import unreal

DATA, VEHICLES, MAP = "/Game/Mara/Data", "/Game/Mara/Vehicles", "/Game/Mara/Maps/L_MaraTest"
GROUND = "/Game/Mara/Materials/M_TestMurram"


def _project(*parts):
    return os.path.join(unreal.Paths.convert_relative_path_to_full(unreal.Paths.project_dir()), *parts)


def _exists(path):
    return unreal.EditorAssetLibrary.does_asset_exist(path)


def _create(path, cls, factory):
    folder, name = path.rsplit("/", 1)
    asset = unreal.AssetToolsHelpers.get_asset_tools().create_asset(name, folder, cls, factory)
    if not asset:
        raise RuntimeError(f"could not create {path}")
    return asset


def needed():
    """Until a run finishes clean. make_project.py deletes the report when it brings new data, which runs this again."""
    try:
        with open(_project("Saved", "MaraSetup.txt"), encoding="utf-8") as f:
            return "all done" not in f.readline() or not _exists(MAP)
    except OSError:
        return True


def import_table(name, struct_name):
    csv = _project("SourceData", "Tables", name + ".csv")
    struct = unreal.load_object(None, "/Script/MaraCore." + struct_name)
    path = f"{DATA}/{name}"
    if _exists(path):
        table = unreal.EditorAssetLibrary.load_asset(path)
    else:
        factory = unreal.DataTableFactory()
        factory.set_editor_property("struct", struct)
        table = _create(path, unreal.DataTable, factory)
    if not unreal.DataTableFunctionLibrary.fill_data_table_from_csv_file(table, csv):
        raise RuntimeError("the CSV import failed; see the Output Log")
    rows = len(unreal.DataTableFunctionLibrary.get_data_table_row_names(table))
    if rows == 0:
        raise RuntimeError("imported, but with no rows")
    unreal.EditorAssetLibrary.save_loaded_asset(table)
    return f"{rows} rows"


def import_kifaru():
    path = f"{VEHICLES}/SM_KifaruLX"
    fbx = _project("SourceData", "Models", "SM_KifaruLX.fbx")
    if _exists(path):
        return "already imported"
    if not os.path.isfile(fbx):
        return "skipped: no model yet (Blender wasn't found)"
    ui = unreal.FbxImportUI()
    ui.set_editor_property("import_mesh", True)
    ui.set_editor_property("import_as_skeletal", False)
    ui.set_editor_property("import_materials", True)
    ui.set_editor_property("mesh_type_to_import", unreal.FBXImportType.FBXIT_STATIC_MESH)
    ui.static_mesh_import_data.set_editor_property("combine_meshes", True)   # one piece, to look at; the drivable rig comes later
    task = unreal.AssetImportTask()
    for k, v in dict(filename=fbx, destination_path=VEHICLES, destination_name="SM_KifaruLX", automated=True, save=True, options=ui).items():
        task.set_editor_property(k, v)
    unreal.AssetToolsHelpers.get_asset_tools().import_asset_tasks([task])
    if not _exists(path):
        raise RuntimeError("imported, but not as one mesh called SM_KifaruLX; check " + VEHICLES)
    return "imported (plain colours, not driveable yet)"


def ground_material():
    if _exists(GROUND):
        return unreal.EditorAssetLibrary.load_asset(GROUND)
    m = _create(GROUND, unreal.Material, unreal.MaterialFactoryNew())
    lib = unreal.MaterialEditingLibrary
    colour = lib.create_material_expression(m, unreal.MaterialExpressionConstant3Vector, -300, 0)
    colour.set_editor_property("constant", unreal.LinearColor(0.21, 0.10, 0.055, 1.0))
    rough = lib.create_material_expression(m, unreal.MaterialExpressionConstant, -300, 200)
    rough.set_editor_property("r", 0.93)
    lib.connect_material_property(colour, "", unreal.MaterialProperty.MP_BASE_COLOR)
    lib.connect_material_property(rough, "", unreal.MaterialProperty.MP_ROUGHNESS)
    lib.recompile_material(m)
    unreal.EditorAssetLibrary.save_loaded_asset(m)
    return m


def build_map():
    """Flat red ground, the August golden-hour sky, the Kifaru and a start point. Only a check that things work."""
    if _exists(MAP):
        return "already there"
    level = unreal.get_editor_subsystem(unreal.LevelEditorSubsystem)
    if not level.new_level(MAP):
        raise RuntimeError("could not create the map")
    actors = unreal.get_editor_subsystem(unreal.EditorActorSubsystem)

    def mesh(asset, label, at, scale=1.0, yaw=0.0):
        a = actors.spawn_actor_from_class(unreal.StaticMeshActor, at, unreal.Rotator(roll=0.0, pitch=0.0, yaw=yaw))
        a.set_actor_label(label)
        a.static_mesh_component.set_static_mesh(unreal.EditorAssetLibrary.load_asset(asset))
        a.set_actor_scale3d(unreal.Vector(scale, scale, 1.0))
        return a

    ground = mesh("/Engine/BasicShapes/Plane", "Test_Ground", unreal.Vector(0, 0, 0), 2000.0)       # 2 km across
    ground.static_mesh_component.set_material(0, ground_material())
    if _exists(f"{VEHICLES}/SM_KifaruLX"):
        mesh(f"{VEHICLES}/SM_KifaruLX", "Kifaru", unreal.Vector(0, 0, 0), yaw=30.0)
    start = actors.spawn_actor_from_class(unreal.PlayerStart, unreal.Vector(-900, 0, 120), unreal.Rotator(0, 0, 0))
    start.set_actor_label("Start")
    import mara_sky_rig
    mara_sky_rig.build("golden")
    level.save_current_level()
    return "built"


def run():
    lines, failed = [], 0
    with open(_project("SourceData", "tables.json"), encoding="utf-8") as f:
        tables = json.load(f)
    steps = [(t, lambda t=t, s=s: import_table(t, s)) for t, s in sorted(tables.items())]
    steps += [("Kifaru", import_kifaru), ("Test map", build_map)]
    for name, step in steps:
        try:
            lines.append(f"ok      {name}: {step()}")
        except Exception as e:  # keep going: one report with everything that went wrong beats stopping at the first
            failed += 1
            lines.append(f"FAILED  {name}: {e}")
    head = "MARA SETUP: " + ("all done. Press Play to look around." if not failed else f"{failed} step(s) failed. Send Claude this file.")
    os.makedirs(_project("Saved"), exist_ok=True)
    with open(_project("Saved", "MaraSetup.txt"), "w", encoding="utf-8") as f:
        f.write("\n".join([head] + lines) + "\n")
    (unreal.log_error if failed else unreal.log)("\n".join([head] + lines))
    return failed
