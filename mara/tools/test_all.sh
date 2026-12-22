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

# Independent checks run side by side, at most one per CPU core. Each writes its own log; collect() waits for all of
# them, prints the logs in the order they were started and fails if any check failed or left no exit code.
JOBS=0
MAX_JOBS="$(nproc 2>/dev/null || echo 2)"
job() {
  while [ "$(jobs -rp | wc -l)" -ge "$MAX_JOBS" ]; do wait -n || true; done
  JOBS=$((JOBS + 1))
  local id="$BUILD/job_$JOBS"
  printf '%s' "$*" > "$id.cmd"
  ( "$@" > "$id.log" 2>&1; echo $? > "$id.rc" ) &
}
collect() {
  wait
  local i id
  for i in $(seq 1 "$JOBS"); do
    id="$BUILD/job_$i"
    cat "$id.log"
    if [ "$(cat "$id.rc" 2>/dev/null)" = 0 ]; then echo "   ok"; else echo "   FAILED: $(cat "$id.cmd")"; FAIL=1; fi
  done
  JOBS=0
}

step "1. Test vectors are up to date with the models"
# Snapshot the vector files on disk, regenerate them from the models, and compare: any difference means a model or
# table changed without its vectors (or the other way round). Works before or after committing.
mkdir -p "$BUILD/vectors_before"
cp unreal/Tests/*.csv "$BUILD/vectors_before/"
for gen in mara/sim/make_test_vectors.py mara/sim/make_world_vectors.py mara/sim/make_territory_vectors.py \
           mara/sim/make_effects_vectors.py mara/sim/make_spawn_vectors.py mara/sim/make_herd_vectors.py mara/sim/make_camera_vectors.py \
           mara/sim/make_vehicle_vectors.py mara/sim/make_park_rules_vectors.py mara/sim/make_radio_vectors.py; do
  [ -f "$gen" ] && job python3 "$gen"
done
collect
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

step "2-5. Python models and data tables, C++ ports (g++, -Wall -Wextra -Wshadow -Werror), Unreal stub compile, demo in step"
job bash -c "cd mara/sim && python3 -m pytest -q ."
job python3 -m pytest -q unreal/Tests/test_make_project.py
if [ -f mara/tools/terrain/test_build_mara_terrain.py ]; then
  job bash -c "cd mara/tools/terrain && python3 -m pytest -q test_build_mara_terrain.py test_bake_river_maps.py"
fi
# Unreal editor and Blender scripts can't all run here, but they must at least parse
job python3 -c "import ast, glob; [ast.parse(open(f).read(), f) for f in glob.glob('unreal/Scripts/*.py') + glob.glob('mara/tools/blender/*.py') + glob.glob('mara/tools/blender/toggle_studio/*.py')]"

# 3. C++ ports match Python (g++, -Wall -Wextra -Wshadow -Werror)
CXX="g++ -std=c++17 -O1 -Wall -Wextra -Wshadow -Werror -I unreal/Source/MaraCore/Public"
build_and_run() {  # name, args...
  local name="$1"; shift
  if $CXX "unreal/Tests/$name.cpp" -o "$BUILD/$name"; then
    "$BUILD/$name" "$@" | tail -1  # pipefail: the test's own exit code counts
  else return 1; fi
}
job build_and_run mara_scoring_test unreal/Tests/mara_scoring_vectors.csv
job build_and_run mara_world_test unreal/Tests/mara_world_vectors.csv
job build_and_run mara_territory_test unreal/Tests
[ -f unreal/Tests/mara_effects_test.cpp ] && job build_and_run mara_effects_test unreal/Tests
[ -f unreal/Tests/mara_spawn_test.cpp ] && job build_and_run mara_spawn_test unreal/Tests/mara_spawn_vectors.csv
[ -f unreal/Tests/mara_herd_test.cpp ] && job build_and_run mara_herd_test unreal/Tests/mara_herd_vectors.csv
[ -f unreal/Tests/mara_camera_test.cpp ] && job build_and_run mara_camera_test unreal/Tests/mara_camera_vectors.csv
[ -f unreal/Tests/mara_vehicle_test.cpp ] && job build_and_run mara_vehicle_test unreal/Tests/mara_vehicle_vectors.csv
job build_and_run mara_park_rules_test unreal/Tests/mara_park_rules_vectors.csv
job build_and_run mara_radio_test unreal/Tests/mara_radio_vectors.csv

# 4. Unreal classes compile against the stub engine (syntax and types, no Unreal needed)
if [ -f unreal/Tests/ue_stub/check_unreal_sources.sh ]; then
  job bash unreal/Tests/ue_stub/check_unreal_sources.sh "$BUILD"
else
  echo "   (no stub check yet)"
fi

# 5. Placeholder demo is in step with the sim (mara/tools/demo)
if [ -f mara/tools/demo/make_demo_data.py ]; then
  demo_fresh() {
    python3 mara/tools/demo/make_demo_data.py --out "$BUILD/demo_data.js" >/dev/null &&
      cmp -s "$BUILD/demo_data.js" mara/tools/demo/demo_data.js ||
      { echo "   demo_data.js differs from a fresh export: run make_demo_data.py and re-record"; return 1; }
  }
  job demo_fresh
  if command -v node >/dev/null; then
    demo_js_parses() {
      python3 - "$BUILD/demo_page.js" <<'PY' && node --check "$BUILD/demo_page.js" && node --check mara/tools/demo/record_demo.js
import re, sys
html = open("mara/tools/demo/index.html").read()
open(sys.argv[1], "w").write("\n".join(re.findall(r"<script>(.*?)</script>", html, re.S)))
PY
    }
    job demo_js_parses
  fi
fi
collect

step "6. One-click Blender prep and rig for animal models (mara/tools/blender)"
if [ -f mara/tools/blender/texture_ops.py ]; then
  job bash -c "cd mara/tools/blender && python3 -m pytest -q test_texture_ops.py test_animal_parts.py test_rig_families.py test_realism_checks.py"
  job bash -c "cd mara/tools/blender/toggle_studio && python3 -m pytest -q test_mara_look_stats.py test_mara_mocap_prompts.py"
  collect
  BLENDER_EXE="${MARA_BLENDER:-$(command -v blender || true)}"
  if [ -n "$BLENDER_EXE" ] && [ -x "$BLENDER_EXE" ]; then
    # check_toggle_studio.sh scores the zebra that check_prep.sh rigs, so those two stay in order
    prep_then_toggle() {
      bash mara/tools/blender/check_prep.sh "$BLENDER_EXE" "$BUILD/blender_prep" &&
        bash mara/tools/blender/toggle_studio/check_toggle_studio.sh "$BLENDER_EXE" "$BUILD/blender_prep"
    }
    job prep_then_toggle
    job bash mara/tools/blender/check_elephant.sh "$BLENDER_EXE" "$BUILD/elephant"
    job bash mara/tools/blender/check_kifaru.sh "$BLENDER_EXE" "$BUILD/kifaru"
    collect
  else
    echo "   Blender run skipped: Blender not found (set MARA_BLENDER to blender's path to include it)"
  fi
fi

echo
if [ $FAIL -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "SOME CHECKS FAILED"; fi
exit $FAIL
