"""The project maker and the in-editor first run, checked without Unreal (a stand-in `unreal` module records calls)."""
import csv
import glob
import importlib
import json
import os
import re
import sys
import types
from unittest import mock

import pytest

HERE = os.path.dirname(os.path.abspath(__file__))
UNREAL = os.path.dirname(HERE)
ROOT = os.path.dirname(UNREAL)
sys.path.insert(0, UNREAL)
import make_project as mp  # noqa: E402

CSVS = sorted(os.path.basename(f)[:-4] for f in glob.glob(os.path.join(ROOT, "mara", "data", "DT_*.csv")))


@pytest.fixture
def project(tmp_path):
    dest = str(tmp_path / "MaraGame")
    assert mp.make(dest, "5.9")
    return dest


def read(*parts):
    return open(os.path.join(*parts), encoding="utf-8").read()


def test_project_is_complete(project):
    up = json.loads(read(project, "MaraGame.uproject"))
    assert up["EngineAssociation"] == "5.9"
    for m in up["Modules"]:
        folder = os.path.join(project, "Source", m["Name"])
        assert f"class {m['Name']} : ModuleRules" in read(folder, m["Name"] + ".Build.cs")
        cpp = "".join(read(f) for f in glob.glob(os.path.join(folder, "**", "*.cpp"), recursive=True))
        assert len(re.findall(r"IMPLEMENT_(?:PRIMARY_GAME_)?MODULE\(\w+, " + m["Name"], cpp)) == 1
    for t, kind in (("MaraGame", "Game"), ("MaraGameEditor", "Editor")):
        cs = read(project, "Source", t + ".Target.cs")
        assert f"class {t}Target : TargetRules" in cs and f"TargetType.{kind};" in cs and '"MaraCore"' in cs
        assert cs.count("{") == cs.count("}")
    assert os.path.isfile(os.path.join(project, ".gitattributes"))
    assert "D3D12TargetedShaderFormats=PCD3D_SM6" in read(project, "Config", "DefaultEngine.ini")


def test_every_table_and_setting_is_covered(project):
    assert sorted(json.loads(read(project, "SourceData", "tables.json"))) == CSVS
    ini = read(project, "Config", "DefaultGame.ini")
    header = read(UNREAL, "Source", "MaraCore", "Public", "MaraSettings.h")
    props = re.findall(r"TSoftObjectPtr<UDataTable>\s+(\w+);", header)
    assert len(props) >= 15
    for p in props:
        table = re.search(rf"^{p}=/Game/Mara/Data/(DT_\w+)\.\1$", ini, re.M)
        assert table and table.group(1) in CSVS, p


def test_each_table_gets_the_struct_with_its_columns():
    header = read(UNREAL, "Source", "MaraCore", "Public", "MaraDataRows.h")
    for table, struct in mp.tables().items():
        body = re.search(rf"struct F{struct} : public FTableRowBase\s*{{(.*?)\n}};", header, re.S).group(1)
        props = re.findall(r"UPROPERTY\([^)]*\)\s*[\w<>:, ]+?\s+(\w+)\s*(?:=|;)", body)
        with open(os.path.join(ROOT, "mara", "data", table + ".csv"), newline="") as f:
            assert next(csv.reader(f))[1:] == props, table


def test_second_run_refreshes_code_but_keeps_shivs_work(project):
    mine = [("Config", "DefaultEngine.ini"), ("MaraGame.uproject",), ("Content", "MyMap.umap"), ("Content", "Python", "shivs_tool.py")]
    for parts in mine:
        with open(os.path.join(project, *parts), "w") as f:
            f.write("changed by Shiv")
    stale = os.path.join(project, "Source", "MaraCore", "Public", "Old.h")
    open(stale, "w").close()
    assert mp.make(project, "5.9") is False
    assert not os.path.exists(stale)
    assert all(read(project, *parts) == "changed by Shiv" for parts in mine)


def test_leaves_other_folders_alone(tmp_path):
    other = tmp_path / "MaraGame"
    other.mkdir()
    (other / "important.txt").write_text("x")
    with pytest.raises(SystemExit):
        mp.make(str(other), "5.9")
    assert os.listdir(other) == ["important.txt"]
    with pytest.raises(SystemExit):
        mp.make(os.path.join(ROOT, "MaraGame"), "5.9")
    assert not os.path.exists(os.path.join(ROOT, "MaraGame"))


def test_engine_and_errors(tmp_path):
    v = tmp_path / "UE_5.9" / "Engine" / "Build"
    v.mkdir(parents=True)
    (v / "Build.version").write_text('{"MajorVersion": 5, "MinorVersion": 9}')
    assert mp.find_engine(str(tmp_path / "UE_5.9")) == (str(tmp_path / "UE_5.9"), "5.9")
    assert mp.find_engine(str(tmp_path))[0] is None
    log = "Compiling\nA.h(3): error C2065: 'x'\nA.h(3): error C2065: 'x'\n0 errors so far\nB.cpp(1): fatal error C1083: y"
    assert mp.first_errors(log) == ["A.h(3): error C2065: 'x'", "B.cpp(1): fatal error C1083: y"]


def fake_unreal(project, assets, bad=()):
    """Assets are a set of paths; the CSV import reads the real files."""
    u = mock.MagicMock(name="unreal")
    u.Paths.project_dir.return_value = project
    u.Paths.convert_relative_path_to_full.side_effect = lambda p: p
    u.EditorAssetLibrary.does_asset_exist.side_effect = lambda p: p in assets

    def create(name, folder, cls, factory):
        assets.add(f"{folder}/{name}")
        return types.SimpleNamespace(name=name, rows=[])

    def fill(table, path):
        with open(path, newline="", encoding="utf-8") as f:
            table.rows = [r[0] for r in list(csv.reader(f))[1:]]
        return table.name not in bad

    def import_tasks(tasks):
        assets.add("/Game/Mara/Vehicles/SM_KifaruLX")

    u.AssetToolsHelpers.get_asset_tools.return_value.create_asset.side_effect = create
    u.AssetToolsHelpers.get_asset_tools.return_value.import_asset_tasks.side_effect = import_tasks
    u.DataTableFunctionLibrary.fill_data_table_from_csv_file.side_effect = fill
    u.DataTableFunctionLibrary.get_data_table_row_names.side_effect = lambda t: t.rows
    u.LevelEditorSubsystem = "level"
    subs = {"level": mock.MagicMock(), None: mock.MagicMock()}
    subs["level"].new_level.side_effect = lambda p: assets.add(p) or True
    u.get_editor_subsystem.side_effect = lambda c: subs["level" if c == "level" else None]
    return u


def load(u, project):
    for m in ("mara_first_run", "mara_sky_rig", "init_unreal"):
        sys.modules.pop(m, None)
    return mock.patch.dict(sys.modules, {"unreal": u}), mock.patch.object(sys, "path", [os.path.join(project, "Content", "Python")] + sys.path)


def test_first_run_sets_everything_up(project):
    os.makedirs(os.path.join(project, "SourceData", "Models"))
    open(os.path.join(project, "SourceData", "Models", "SM_KifaruLX.fbx"), "w").close()
    assets = set()
    a, b = load(fake_unreal(project, assets), project)
    with a, b:
        fr = importlib.import_module("mara_first_run")
        assert fr.needed()
        assert fr.run() == 0, read(project, "Saved", "MaraSetup.txt")
        assert not fr.needed()
        mp.make(project, "5.9")
        assert fr.needed()                                                    # new data after a git pull
    assert {f"/Game/Mara/Data/{t}" for t in CSVS} | {"/Game/Mara/Maps/L_MaraTest", "/Game/Mara/Vehicles/SM_KifaruLX"} <= assets


def test_one_bad_table_is_reported_and_the_rest_still_runs(project):
    assets = set()
    a, b = load(fake_unreal(project, assets, bad=("DT_Fauna",)), project)
    with a, b:
        assert importlib.import_module("mara_first_run").run() == 1
    report = read(project, "Saved", "MaraSetup.txt")
    assert "FAILED  DT_Fauna" in report and "ok      Test map" in report and report.count("FAILED") == 1


def test_editor_start_waits_for_assets_then_runs_once(project):
    u = fake_unreal(project, set())
    loading = u.AssetRegistryHelpers.get_asset_registry.return_value.is_loading_assets
    a, b = load(u, project)
    with a, b:
        importlib.import_module("init_unreal")
        tick = u.register_slate_post_tick_callback.call_args[0][0]
        loading.return_value = True
        tick(0.1)
        assert not u.unregister_slate_post_tick_callback.called
        loading.return_value = False
        tick(0.1)
        assert u.unregister_slate_post_tick_callback.called
        assert os.path.isfile(os.path.join(project, "Saved", "MaraSetup.txt"))
