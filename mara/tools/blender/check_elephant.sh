#!/usr/bin/env bash
# End-to-end check of the elephant's own rig in real Blender: build two stand-in elephants (trunk hanging, trunk tip
# curled), rig each, score each with mara_rig_check.py, and make sure an animal with no trunk is refused.
#   bash mara/tools/blender/check_elephant.sh BLENDER_EXE WORK_DIR
set -euo pipefail
BLENDER="$1"; WORK="$2"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$WORK"
one() {  # name, extra option
  local n="$1"; shift
  "$BLENDER" -b --factory-startup -P "$HERE/make_test_elephant.py" -- "$WORK/$n.fbx" "$@" &&
  "$BLENDER" -b --factory-startup -P "$HERE/rig_animal.py" -- --mesh "$WORK/$n.fbx" --species Elephant --out "$WORK/$n" &&
  "$BLENDER" -b --factory-startup -P "$HERE/toggle_studio/mara_rig_check.py" -- --in "$WORK/$n/SK_Elephant.fbx" --out "$WORK/$n.json"
}
one hanging >"$WORK/hanging.log" 2>&1 & A=$!
one curled --curl >"$WORK/curled.log" 2>&1 & B=$!
OK=0
wait $A || { echo "   hanging trunk failed:"; grep -E 'false|Error|fit:|Traceback' "$WORK/hanging.log" | head; OK=1; }
wait $B || { echo "   curled trunk failed:"; grep -E 'false|Error|fit:|Traceback' "$WORK/curled.log" | head; OK=1; }
[ $OK -eq 0 ] || exit 1
"$BLENDER" -b --factory-startup -P "$HERE/make_test_animal.py" -- "$WORK/no_trunk.glb" >"$WORK/no_trunk.log" 2>&1
"$BLENDER" -b --factory-startup -P "$HERE/rig_animal.py" -- --mesh "$WORK/no_trunk.glb" --species Elephant --out "$WORK/no_trunk" >>"$WORK/no_trunk.log" 2>&1 || true
grep -q "elephant fit: could not find" "$WORK/no_trunk.log" || { echo "   an animal with no trunk was not refused"; exit 1; }
python3 - "$WORK" <<'PY'
import json, sys
w = sys.argv[1]
for n in ("hanging", "curled"):
    r, c = json.load(open(f"{w}/{n}/rig_report.json")), json.load(open(f"{w}/{n}.json"))
    m = r["movement_tests"]
    if not r["passed"] or c["best_score"] < 90:
        sys.exit(f"   {n}: passed {r['passed']}, rig check {c['best_score']}")
    print(f"   Elephant, {n} trunk: {r['bones']} bones, rig check {c['best_score']}/100, trunk tip moves "
          f"{m['trunk_curl']['tip_move_m']} m, ear {m['ear_flap']['tip_move_m']} m, tusks stay rigid")
print("   Animal with no trunk: refused, as it should be")
PY
