#!/usr/bin/env bash
# Doc 20 Blender checks: the smoke test, then mara_rig_check.py on the test zebra that check_prep.sh rigged.
# Usage: check_toggle_studio.sh <blender> <check_prep output dir>
set -euo pipefail
BLENDER="$1"; PREP="$2"
HERE="$(cd "$(dirname "$0")" && pwd)"
"$BLENDER" -b --factory-startup --python "$HERE/smoke_toggle_studio.py" 2>&1 | grep -E "^(ok|FAIL|info)|SMOKE"
test "${PIPESTATUS[0]}" -eq 0
FBX="$PREP/rig/SK_TestZebra.fbx"
test -f "$FBX" || { echo "missing $FBX (run check_prep.sh first)"; exit 1; }
"$BLENDER" -b --factory-startup --python "$HERE/mara_rig_check.py" -- --in "$FBX" --out "$PREP/rig_pick.json" 2>&1 | grep -E "RIGCHECK"
python3 - "$PREP/rig_pick.json" <<'PY'
import json, sys
r = json.load(open(sys.argv[1]))
score = r["best_score"]
print(f"   rig check on the rigged test zebra: {score}/100")
sys.exit(0 if score is not None and score >= 90 else 1)
PY
