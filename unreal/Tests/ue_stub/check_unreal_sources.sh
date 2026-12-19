#!/usr/bin/env bash
# Compiles every MaraCore Unreal source file against the stub engine (syntax and types only; nothing runs).
#   bash unreal/Tests/ue_stub/check_unreal_sources.sh [build dir]
set -uo pipefail
ROOT="$(cd "$(dirname "$0")/../../.." && pwd)"
STUB="$ROOT/unreal/Tests/ue_stub"
SRC="$ROOT/unreal/Source/MaraCore"
BUILD="${1:-$(mktemp -d)}/ue_stub_build"
mkdir -p "$BUILD/gen"
python3 "$STUB/make_generated_headers.py" "$SRC/Public" "$BUILD/gen" || exit 1
# Every engine include path MaraCore uses resolves to the stub engine.
for h in Engine/DataTable.h Engine/World.h Engine/GameInstance.h Subsystems/WorldSubsystem.h \
         Subsystems/GameInstanceSubsystem.h GameFramework/Actor.h GameFramework/Pawn.h Containers/Ticker.h \
         Modules/ModuleManager.h Misc/Guid.h Kismet/GameplayStatics.h GameFramework/SaveGame.h \
         Engine/DirectionalLight.h Engine/DeveloperSettings.h Components/LightComponent.h \
         Components/ActorComponent.h Components/SceneComponent.h Components/StaticMeshComponent.h \
         Components/InstancedStaticMeshComponent.h Components/HierarchicalInstancedStaticMeshComponent.h \
         Engine/StaticMesh.h GameFramework/PlayerController.h CollisionQueryParams.h Engine/HitResult.h; do
  mkdir -p "$BUILD/gen/$(dirname "$h")"
  echo '#include "MaraStubEngine.h"' > "$BUILD/gen/$h"
done
# Two Unreal Header Tool rules the compiler can't see.
for h in "$SRC"/Public/*.h; do
  n="$(basename "$h" .h)"
  if grep -q "GENERATED_BODY()" "$h"; then
    last_inc="$(grep '^#include' "$h" | tail -1)"
    if [ "$last_inc" != "#include \"$n.generated.h\"" ]; then
      echo "   UHT: $n.h must include \"$n.generated.h\" as its last #include"; FAIL_UHT=1
    fi
  fi
  if grep -nE "UPROPERTY\(.*\).*std::|UFUNCTION" "$h" | grep -q "std::"; then
    echo "   UHT: $n.h exposes a std:: type through UPROPERTY/UFUNCTION"; FAIL_UHT=1
  fi
done
CXX="${CXX:-clang++}"
FLAGS="-std=c++20 -fsyntax-only -Wall -Wextra -Wshadow -Werror -Wno-unused-parameter -Wno-unused-private-field \
       -Wno-unused-function -Wno-unused-variable -I $STUB -I $BUILD/gen -I $SRC/Public -include $STUB/MaraStubEngine.h"
FAIL=${FAIL_UHT:-0}
for f in "$SRC"/Private/*.cpp; do
  if $CXX $FLAGS "$f"; then echo "   compiles: $(basename "$f")"; else echo "   ERRORS in $(basename "$f")"; FAIL=1; fi
done
exit $FAIL
