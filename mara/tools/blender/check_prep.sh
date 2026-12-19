#!/usr/bin/env bash
# End-to-end check of the one-click prep in real Blender: build the stand-in test animal (painted light, overlapping
# parts), run prep_animal.py on it and check the report. Used by test_all.sh when Blender is available.
#   bash mara/tools/blender/check_prep.sh BLENDER_EXE WORK_DIR
set -euo pipefail
BLENDER="$1"; WORK="$2"
HERE="$(cd "$(dirname "$0")" && pwd)"
mkdir -p "$WORK"
"$BLENDER" -b --factory-startup -P "$HERE/make_test_animal.py" -- "$WORK/test_animal.glb" >"$WORK/make.log" 2>&1 ||
  { tail -20 "$WORK/make.log"; exit 1; }
if ! "$BLENDER" -b --factory-startup -P "$HERE/prep_animal.py" -- --in "$WORK/test_animal.glb" --out "$WORK/out" \
     --name TestZebra --height-m 1.7 --forward +x --tris 20000 --tex 1024 --samples 4 --min-texel 100 \
     >"$WORK/prep.log" 2>&1; then
  echo "   prep_animal.py failed (gates or error):"; grep -E '"(passed|method)"|false|Error|Traceback' "$WORK/prep.log" | head -20
  exit 1
fi
python3 - "$WORK/out" <<'PY'
import json, os, sys
out = sys.argv[1]
r = json.load(open(os.path.join(out, "prep_report.json")))
problems = []
if not r["passed"]:
    problems.append("gates failed: " + ", ".join(k for k, v in r["gates"].items() if not v))
if r["lighting_before"] < 0.2:
    problems.append(f"test animal should start with painted light, got {r['lighting_before']}")
for key, path in r["files"].items():
    if not os.path.getsize(path):
        problems.append(f"{key} file empty: {path}")
if problems:
    print("   " + "\n   ".join(problems)); sys.exit(1)
print(f"   Blender {r['blender']}: {r['game_tris']} tris ({r['method']}), shape error p99 "
      f"{r['shape_error_mm']['p99']} mm, painted light {r['lighting_before']} -> {r['lighting_after']}, "
      f"UV {r['uv_coverage']:.0%}, {r['seconds']} s")
PY
