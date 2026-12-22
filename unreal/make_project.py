"""Makes the MARA Unreal project (MaraGame) from this repo, so nothing has to be clicked together by hand.

  python unreal/make_project.py [--dest DIR] [--engine DIR] [--build] [--open]     (or double-click Make-MaraGame.bat)

First run: writes the whole project next to the fleeting folder. Later runs refresh only what this repo owns (MaraCore,
Content/Python, SourceData) and never touch maps, assets, Config or the .uproject. It won't write into a folder it
didn't make. When the project first opens in the editor, Content/Python/init_unreal.py imports the data and builds a
test map (mara_first_run.py).

Written without Unreal: the files are checked in the sandbox, but the first real build happens on Shiv's PC.
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
NAME = "MaraGame"
MARKER = ".made_by_mara"
# Optional: the editor carries on without a plugin that this engine version renamed or folded in.
PLUGINS = ["PythonScriptPlugin", "EditorScriptingUtilities", "Water", "ChaosVehiclesPlugin", "PCG", "MassGameplay",
           "StateTree", "GameplayStateTree"]

TARGET = """using UnrealBuildTool;

public class {cls}Target : TargetRules
{{
	public {cls}Target(TargetInfo Target) : base(Target)
	{{
		Type = TargetType.{kind};
		DefaultBuildSettings = BuildSettingsVersion.Latest;
		IncludeOrderVersion = EngineIncludeOrderVersion.Latest;
		ExtraModuleNames.AddRange(new[] {{ "MaraGame", "MaraCore" }});
	}}
}}
"""
MODULE_CS = """using UnrealBuildTool;

public class MaraGame : ModuleRules
{
	public MaraGame(ReadOnlyTargetRules Target) : base(Target)
	{
		PCHUsage = PCHUsageMode.UseExplicitOrSharedPCHs;
		PublicDependencyModuleNames.AddRange(new[] { "Core", "CoreUObject", "Engine", "MaraCore" });
	}
}
"""
MODULE_CPP = """#include "Modules/ModuleManager.h"

IMPLEMENT_PRIMARY_GAME_MODULE(FDefaultGameModuleImpl, MaraGame, "MaraGame");
"""


def tables():
    """DT_<name> -> row struct name without the F, read from MaraDataRows.h."""
    text = open(os.path.join(HERE, "Source", "MaraCore", "Public", "MaraDataRows.h"), encoding="utf-8").read()
    return {t: s[1:] for t, s in re.findall(
        r"/\*\*\s*(DT_\w+)(?:(?!\*/).)*\*/\s*USTRUCT\([^)]*\)\s*struct\s+(\w+)\s*:\s*public FTableRowBase", text, re.S)}


def settings_ini():
    """Project Settings > Game > MARA, already pointing at the tables that the first run imports."""
    text = open(os.path.join(HERE, "Source", "MaraCore", "Public", "MaraSettings.h"), encoding="utf-8").read()
    by_struct = {s: t for t, s in tables().items()}
    pairs = re.findall(r'RowType = "/Script/MaraCore\.(\w+)".*?TSoftObjectPtr<UDataTable>\s+(\w+);', text, re.S)
    lines = [f"{prop}=/Game/Mara/Data/{by_struct[s]}.{by_struct[s]}" for s, prop in pairs]
    return ("[/Script/EngineSettings.GeneralProjectSettings]\nProjectName=MARA\n\n"
            "[/Script/MaraCore.MaraSettings]\n" + "\n".join(lines) + "\n")


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)


def refresh(src, dst):
    """Make dst an exact copy of src. Only used on folders this script owns."""
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    shutil.copytree(src, dst, ignore=shutil.ignore_patterns("__pycache__"))


def make(dest, version):
    """Write or refresh the project. Returns True when it was new."""
    if os.path.commonpath([os.path.realpath(dest), os.path.realpath(ROOT)]) == os.path.realpath(ROOT):
        raise SystemExit("The Unreal project must live outside the fleeting folder. Pick another --dest.")
    if os.path.isdir(dest) and os.listdir(dest) and not os.path.isfile(os.path.join(dest, MARKER)):
        raise SystemExit(f"{dest} already exists and wasn't made by this script, so I left it alone. "
                         "Move it, or pick another folder with --dest.")
    new = not os.path.isfile(os.path.join(dest, NAME + ".uproject"))
    write(os.path.join(dest, MARKER), "Made by unreal/make_project.py. Keep this file: it lets the script refresh the project.\n")
    src = os.path.join(dest, "Source")
    refresh(os.path.join(HERE, "Source", "MaraCore"), os.path.join(src, "MaraCore"))
    os.makedirs(os.path.join(dest, "Content", "Python"), exist_ok=True)
    for f in glob.glob(os.path.join(HERE, "Scripts", "*.py")):
        shutil.copy2(f, os.path.join(dest, "Content", "Python"))
    refresh(os.path.join(ROOT, "mara", "terrain"), os.path.join(dest, "SourceData", "Terrain"))
    data = os.path.join(dest, "SourceData", "Tables")
    shutil.rmtree(data, ignore_errors=True)
    os.makedirs(data)
    for f in glob.glob(os.path.join(ROOT, "mara", "data", "DT_*.csv")):
        shutil.copy2(f, data)
    write(os.path.join(dest, "SourceData", "tables.json"), json.dumps(tables(), indent=2))
    report = os.path.join(dest, "Saved", "MaraSetup.txt")
    if os.path.isfile(report):
        os.remove(report)                                                     # so the editor imports the new data
    if new:
        write(os.path.join(src, NAME + ".Target.cs"), TARGET.format(cls=NAME, kind="Game"))
        write(os.path.join(src, NAME + "Editor.Target.cs"), TARGET.format(cls=NAME + "Editor", kind="Editor"))
        write(os.path.join(src, NAME, NAME + ".Build.cs"), MODULE_CS)
        write(os.path.join(src, NAME, NAME + ".cpp"), MODULE_CPP)
        template = os.path.join(HERE, "ProjectTemplate")
        os.makedirs(os.path.join(dest, "Config"), exist_ok=True)
        shutil.copy2(os.path.join(template, "Config", "DefaultEngine.ini"), os.path.join(dest, "Config"))
        write(os.path.join(dest, "Config", "DefaultGame.ini"), settings_ini())
        for f in (".gitignore", ".gitattributes"):
            shutil.copy2(os.path.join(template, f), dest)
        write(os.path.join(dest, NAME + ".uproject"), json.dumps({
            "FileVersion": 3, "EngineAssociation": version, "Category": "Games",
            "Description": "MARA, a Maasai Mara safari-guide life-sim",
            "Modules": [{"Name": "MaraCore", "Type": "Runtime", "LoadingPhase": "Default"},
                        {"Name": NAME, "Type": "Runtime", "LoadingPhase": "Default"}],
            "Plugins": [{"Name": p, "Enabled": True, "Optional": True} for p in PLUGINS]}, indent=2) + "\n")
    return new


def find_engine(given=None):
    """(folder, '5.9'): the --engine folder, or the newest UE 5 the Epic Games Launcher installed."""
    found = []
    if given:
        found = [given]
    elif os.name == "nt":
        import winreg
        try:
            with winreg.OpenKey(winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\EpicGames\Unreal Engine") as k:
                for i in range(winreg.QueryInfoKey(k)[0]):
                    with winreg.OpenKey(k, winreg.EnumKey(k, i)) as v:
                        try:
                            found.append(winreg.QueryValueEx(v, "InstalledDirectory")[0])
                        except OSError:
                            pass
        except OSError:
            pass
        found += glob.glob(os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Epic Games", "UE_5*"))
    best = None
    for d in found:
        try:
            v = json.load(open(os.path.join(d, "Engine", "Build", "Build.version"), encoding="utf-8"))
        except (OSError, ValueError):
            continue
        key = (v["MajorVersion"], v["MinorVersion"])
        if key[0] == 5 and (best is None or key > best[0]):
            best = (key, d)
    return (best[1], "%d.%d" % best[0]) if best else (None, "5.9")


def find_blender():
    exe = os.environ.get("MARA_BLENDER")
    if exe and os.path.isfile(exe):
        return exe
    found = glob.glob(os.path.join(os.environ.get("ProgramFiles", r"C:\Program Files"), "Blender Foundation", "Blender *", "blender.exe"))
    return max(found, key=lambda p: [int(n) for n in re.findall(r"\d+", os.path.basename(os.path.dirname(p)))], default=None)


def make_kifaru(dest):
    """Build the vehicle with Blender into SourceData, where the first run imports it. Fine to skip."""
    out = os.path.join(dest, "SourceData", "Models")
    if os.path.isfile(os.path.join(out, "SM_KifaruLX.fbx")):
        return "Kifaru: already there"
    exe = find_blender()
    if not exe:
        return "Kifaru: skipped, Blender not found (set MARA_BLENDER to blender.exe, then run this again)"
    script = os.path.join(ROOT, "mara", "tools", "blender", "build_kifaru.py")
    subprocess.run([exe, "-b", "--factory-startup", "-P", script, "--", "--out", out], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    ok = os.path.isfile(os.path.join(out, "SM_KifaruLX.fbx"))
    return "Kifaru: built" if ok else "Kifaru: Blender ran but made no model; tell Claude"


def first_errors(log, n=5):
    seen = []
    for line in log.splitlines():
        if re.search(r"\berror\b[ :]|\berror [A-Z]+\d+", line, re.I) and line.strip() not in seen:
            seen.append(line.strip())
    return seen[:n]


def build(engine, dest):
    bat = os.path.join(engine, "Engine", "Build", "BatchFiles", "Build.bat")
    log = os.path.join(dest, "mara_build.log")
    print("Building the C++ code. The first time takes several minutes...", flush=True)
    r = subprocess.run([bat, NAME + "Editor", "Win64", "Development", "-Project=" + os.path.join(dest, NAME + ".uproject"), "-WaitMutex"],
                       stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, errors="replace")
    write(log, r.stdout)
    if r.returncode == 0:
        print("BUILD OK")
        return True
    print("BUILD FAILED. Send Claude this file: " + log)
    for e in first_errors(r.stdout) or r.stdout.splitlines()[-5:]:
        print("  " + e)
    return False


def main(argv=None):
    p = argparse.ArgumentParser(description="Make or refresh the MARA Unreal project")
    p.add_argument("--dest", default=os.path.join(os.path.dirname(ROOT), NAME))
    p.add_argument("--engine", help="Unreal Engine folder, if it isn't found by itself")
    p.add_argument("--build", action="store_true")
    p.add_argument("--open", action="store_true")
    a = p.parse_args(argv)
    dest = os.path.abspath(a.dest)
    engine, version = find_engine(a.engine)
    new = make(dest, version)
    print(("Made " if new else "Refreshed ") + dest)
    if not (a.build or a.open):
        return 0
    if not engine:
        print("Unreal Engine 5 not found. Install 5.9 from the Epic Games Launcher, then run this again.")
        return 1
    print(f"Unreal Engine {version}: {engine}")
    print(make_kifaru(dest))
    if a.build and not build(engine, dest):
        return 1
    if a.open:
        subprocess.Popen([os.path.join(engine, "Engine", "Binaries", "Win64", "UnrealEditor.exe"), os.path.join(dest, NAME + ".uproject")])
        print("Opening Unreal. The first start compiles shaders and can take a while; the project then sets itself up.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
