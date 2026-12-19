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
  run bash -c "cd mara/tools/terrain && python3 -m pytest -q test_build_mara_terrain.py"
fi

step "2. Test vectors are up to date with the models"
for gen in mara/sim/make_test_vectors.py mara/sim/make_world_vectors.py mara/sim/make_territory_vectors.py \
           mara/sim/make_effects_vectors.py; do
  [ -f "$gen" ] && run python3 "$gen" >/dev/null
done
run git diff --quiet -- unreal/Tests   # regenerating must not change committed vectors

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

step "4. Unreal classes compile against the stub engine (syntax and types, no Unreal needed)"
if [ -f unreal/Tests/ue_stub/check_unreal_sources.sh ]; then
  run bash unreal/Tests/ue_stub/check_unreal_sources.sh "$BUILD"
else
  echo "   (no stub check yet)"
fi

echo
if [ $FAIL -eq 0 ]; then echo "ALL CHECKS PASSED"; else echo "SOME CHECKS FAILED"; fi
exit $FAIL
