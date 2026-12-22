#!/usr/bin/env bash
# Builds the Kifaru LX in real Blender and checks its gates (size, clearance, 9 seats, wheels steer and bounce without
# rubbing), then re-imports the FBX and checks the moving parts are still separate with their pivots in place.
#   bash mara/tools/blender/check_kifaru.sh BLENDER_EXE WORK_DIR
set -euo pipefail
BLENDER="$1"; WORK="$2"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$WORK"
"$BLENDER" -b --factory-startup -P "$HERE/build_kifaru.py" -- --out "$WORK" >"$WORK/build.log" 2>&1 ||
  { echo "   build_kifaru.py failed:"; grep -E '^KIFARU|Error' "$WORK/build.log"; exit 1; }
test -f "$WORK/kifaru_report.json" || { echo "   no report:"; tail -5 "$WORK/build.log"; exit 1; }
cat >"$WORK/reimport.py" <<'PY'
import json, sys
import bpy
work, here = sys.argv[-2:]
sys.path.insert(0, here)
import build_kifaru as k
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.fbx(filepath=f"{work}/SM_KifaruLX.fbx")
r = json.load(open(f"{work}/kifaru_report.json"))
bad = [f"gate {n}" for n, ok in r["gates"].items() if not ok]
for n in r["tris"]:
    if n not in bpy.data.objects:
        bad.append(f"{n} missing from the FBX")
for n, want in k.PIVOTS.items():
    got = bpy.data.objects[n].matrix_world.translation
    if max(abs(a - b) for a, b in zip(got, want)) > 0.002:
        bad.append(f"{n} pivot {tuple(round(c, 3) for c in got)}, expected {want}")
print("KCHECK " + (("FAILED: " + "; ".join(bad)) if bad else
      f"ok: {r['dims_m'][1]:.2f} x {r['dims_m'][0]:.2f} x {r['dims_m'][2]:.2f} m, {r['seats']} seats, clearance {r['clearance_m']} m, "
      f"{r['tris_total']} tris, {len(r['tris'])} separate parts"))
PY
"$BLENDER" -b --factory-startup -P "$WORK/reimport.py" -- "$WORK" "$HERE" >"$WORK/reimport.log" 2>&1 || true
grep -E "KCHECK|Error" "$WORK/reimport.log" | sed 's/^KCHECK/   Kifaru LX/'
grep -q "KCHECK ok" "$WORK/reimport.log"
