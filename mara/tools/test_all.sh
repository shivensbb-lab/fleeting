#!/usr/bin/env bash
# MARA: run every check that works without Unreal, in a throwaway build folder (the "sandbox").
#   bash mara/tools/test_all.sh
# Exit code 0 only if everything passes. Nothing outside the build folder is written.
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../.." && pwd)"
BUILD="$(mktemp -d "${TMPDIR:-/tmp}/mara-sandbox.XXXXXX")"
trap 'rm -rf "$BUILD"' EXIT
cd "$ROOT"
FAIL=0
step() { printf '\n== %s ==\n' "$1"; }
run() { if "$@"; then echo "   ok"; else echo "   FAILED: $*"; FAIL=1; fi; }

step "1. Python models and data tables (pytest)"
run bash -c "cd mara/sim && python3 -m pytest -q ."
if [ -f mara/tools/terrain/test_build_mara_terrain.py ]; then
  run bash -c "cd mara/tools/terrain && python3 -m pytest -q test_build_mara_terrain.py test_bake_river_maps.py"
fi
# Unreal editor and Blender scripts can't all run here, but they must at least parse
run python3 -c "import ast, glob; [ast.parse(open(f).read(), f) for f in glob.glob('unreal/Scripts/*.py') + glob.glob('mara/tools/blender/*.py') + glob.glob('mara/tools/blender/toggle_studio/*.py')]"

step "2. Test vectors are up to date with the models"
# Snapshot the vector files on disk, regenerate them from the models, and compare: any difference means a model or
# table changed without its vectors (or the other way round). Works before or after committing.
mkdir -p "$BUILD/vectors_before"
cp unreal/Tests/*.csv "$BUILD/vectors_before/"
for gen in mara/sim/make_test_vectors.py mara/sim/make_world_vectors.py mara/sim/make_territory_vectors.py \
           mara/sim/make_effects_vectors.py mara/sim/make_spawn_vectors.py mara/sim/make_herd_vectors.py mara/sim/make_camera_vectors.py \
           mara/sim/make_vehicle_vectors.py mara/sim/make_park_rules_vectors.py mara/sim/make_radio_vectors.py; do
  [ -f "$gen" ] && run python3 "$gen" >/dev/null
done
vectors_unchanged() {
  local ok=0
  for f in unreal/Tests/*.csv; do
    if ! cmp -s "$f" "$BUILD/vectors_before/$(basename "$f")"; then
      echo "   $(basename "$f") changed when regenerated: run the make_*_vectors.py scripts and review the diff"; ok=1
    fi
  done
  return $ok
}
run vectors_unchanged

step "3. C++ ports match Python (g++, -Wall -Wextra -Wshadow -Werror)"
CXX="g++ -std=c++17 -O1 -Wall -Wextra -Wshadow -Werror -I unreal/Source/MaraCore/Public"
build_and_run() {  # name, args...
  local name="$1"; shift
  if $CXX "unreal/Tests/$name.cpp" -o "$BUILD/$name"; then
    "$BUILD/$name" "$@" | tail -1 && "$BUILD/$name" "$@" >/dev/null
  else return 1; fi
}
run build_and_run mara_scoring_test unreal/Tests/mara_scoring_vectors.csv
run build_and_run mara_world_test unreal/Tests/mara_world_vectors.csv
run build_and_run mara_territory_test unreal/Tests
[ -f unreal/Tests/mara_effects_test.cpp ] && run build_and_run mara_effects_test unreal/Tests
[ -f unreal/Tests/mara_spawn_test.cpp ] && run build_and_run mara_spawn_test unreal/Tests/mara_spawn_vectors.csv
[ -f unreal/Tests/mara_herd_test.cpp ] && run build_and_run mara_herd_test unreal/Tests/mara_herd_vectors.csv
[ -f unreal/Tests/mara_camera_test.cpp ] && run build_and_run mara_camera_test unreal/Tests/mara_camera_vectors.csv
[ -f unreal/Tests/mara_vehicle_test.cpp ] && run build_and_run mara_vehicle_test unreal/Tests/mara_vehicle_vectors.csv
run build_and_run mara_park_rules_test unreal/Tests/mara_park_rules_vectors.csv
run build_and_run mara_radio_test unreal/Tests/mara_radio_vectors.csv

step "4. Unreal classes compile against the stub engine (syntax and types, no Unreal needed)"
if [ -f unreal/Tests/ue_stub/check_unreal_sources.sh ]; then
  run bash unreal/Tests/ue_stub/check_unreal_sources.sh "$BUILD"
else
  echo "   (no stub check yet)"
fi

step "5. Placeholder demo is in step with the sim (mara/tools/demo)"
if [ -f mara/tools/demo/make_demo_data.py ]; then
  demo_fresh() {
    python3 mara/tools/demo/make_demo_data.py --out "$BUILD/demo_data.js" >/dev/null &&
      cmp -s "$BUILD/demo_data.js" mara/tools/demo/demo_data.js ||
      { echo "   demo_data.js differs from a fresh export: run make_demo_data.py and re-record"; return 1; }
  }
  run demo_fresh
  if command -v node >/dev/null; then
    demo_js_parses() {
      python3 - "$BUILD/demo_page.js" <<'PY' && node --check "$BUILD/demo_page.js" && node --check mara/tools/demo/record_demo.js
import re, sys
html = open("mara/tools/demo/index.html").read()
open(sys.argv[1], "w").write("\n".join(re.findall(r"<script>(.*?)</script>", html, re.S)))
PY
    }
    run demo_js_parses
  fi
fi

step "6. One-click Blender prep and rig for animal models (mara/tools/blender)"
if [ -f mara/tools/blender/texture_ops.py ]; then
  run bash -c "cd mara/tools/blender && python3 -m pytest -q test_texture_ops.py test_rig_families.py test_realism_checks.py"
  run bash -c "cd mara/tools/blender/toggle_studio && python3 -m pytest -q test_mara_look_stats.py test_mara_mocap_prompts.py"
  BLENDER_EXE="${MARA_BLENDER:-$(command -v blender || true)}"
  if [ -n "$BLENDER_EXE" ] && [ -x "$BLENDER_EXE" ]; then
    run bash mara/tools/blender/check_prep.sh "$BLENDER_EXE" "$BUILD/blender_prep"
    run bash mara/tools/blender/toggle_studio/check_toggle_studio.sh "$BLENDER_EXE" "$BUILD/blender_prep"
  else
    echo "   Blender run skipped: Blender not found (set MARA_BLENDER to blender's path to include it)"
  fi
fi

echo
if [ $FAIL -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "SOME CHECKS FAILED"; fi
exit $FAIL
