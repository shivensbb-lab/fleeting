---
name: mara-gamedev
description: Working on MARA, the Maasai Mara safari-guide game (mara/, unreal/, docs/mara-*). Use for any change to its Python models, data tables, C++ (MaraCore) or Unreal setup, and for debugging it. Always tests every change in the sandbox before committing.
---

# MARA game development

## The rule: test everything in the sandbox, every time

Before you say a change works, and before every commit:

```bash
bash mara/tools/test_all.sh
```

It must end with `ALL CHECKS PASSED`. It builds in a throwaway temp folder and runs:

1. **pytest** for the Python reference models (`mara/sim/`) and the terrain tools.
2. **Vector freshness:** regenerates every shared test-vector file and fails if anything in `unreal/Tests/` changed.
   If you changed a model on purpose, regenerate, look at the diff, and commit the new vectors with the change.
3. **C++ parity:** builds each `unreal/Tests/*_test.cpp` with `-Wall -Wextra -Wshadow -Werror` and checks the C++
   ports (`MaraScoring.h`, `MaraWorld.h`, `MaraTerritory.h`, `MaraEffects.h`, `MaraSpawn.h`) against the Python on shared vectors.
4. **Stub-engine compile:** compiles the Unreal classes (`unreal/Source/MaraCore/Private/*.cpp`) against
   `unreal/Tests/ue_stub/`, a small stand-in for the engine headers. It catches typos, wrong types, missing includes and
   shadowing. It can't prove the code works in Unreal; only a real build on Shiv's PC does that.

If a check fails: read the output, find the root cause, fix it, run the whole script again. Don't skip, weaken or
delete a test to get green. If the stub is missing an engine API you used, add it to `ue_stub/` with the real
signature from the Unreal docs (don't invent one).

## Working with the game-dev skills (awesome-gamedev-agent-skills)

Shiv picked github.com/gamedev-skills/awesome-gamedev-agent-skills. Installed as three Claude Code plugins (doc 10
step 1): `unreal`, `disciplines` and `router`. Reviewed at commit `47ad654` (2026-12-18): the Unreal skills are
instructions only (no scripts), the plugins add no hooks or MCP servers, and the only scripts in these bundles are
two local Pillow image tools in `create-game-assets`. Which skill for which MARA job:

| MARA job | Skill |
|---|---|
| MaraCore C++ (UCLASS/UPROPERTY, GC-safe pointers, Build.cs, UHT and linker errors, automation tests) | `unreal-cpp-gameplay` |
| Animal behaviour on top of the spawner (graze, flee the vehicle, hunt) | `unreal-behavior-trees` (StateTree/BT), `game-ai`, `ai-behavior-trees-utility-ai` |
| **Anything about the look** (light, sky, Lumen/HWRT, DLSS, materials, water, atmosphere, "make it feel like dawn") | **`game-visuals`** (core, below), then `unreal-niagara` / `shader-programming` for the engine detail |
| Dust, splashes at the crossing, rain, smoke | `unreal-niagara` (after `game-visuals` decides the look) |
| Driving, camera, binoculars input | `unreal-enhanced-input`, `camera-systems`, `input-systems` |
| Blueprints for the animal actors, interaction points | `unreal-blueprints` |
| Frame budget at 1440p with ray tracing | `performance-optimization` |
| PCG grass and trees, the save game, HUD, ambience | `procedural-gen`, `save-systems`, `game-ui-ux`, `audio-design` |
| Builds for testers | `unreal-packaging` |

**`game-visuals` is a core skill for MARA** (Shiv's call). It's in the `disciplines` plugin, so nothing extra to
install; reviewed at `47ad654`: a `SKILL.md`, two reference pages (`renderers.md`, `looks.md`) and an `agents/openai.yaml`
blurb, instructions and doc links only, no scripts, hooks or network calls. Use it first for every visual task, with
the router and the other skills:

- It turns a feeling ("golden hour on the Talek", "dust behind the Kifaru", "the river should catch the sun") into
  lighting, material, particle and render choices. Keep the project's renderer: Lumen with **hardware ray tracing**
  and **DLSS** (Shiv's requirement, doc 06). Its own rule matches ours: a Lumen checkbox doesn't prove hardware RT;
  check the RHI (DX12), the ray-tracing project settings and the active passes in a GPU capture.
- Verify like it says: the same route, camera, exposure, time of day and seed with and without the change; a still,
  a slow pan and the busiest moment (the crossing herd); then frame time at 1440p on the 5070 Ti. The sun comes from
  `world_sim.sun_position`, so a time of day is reproducible.
- In the cloud there's no GPU: use the placeholder demo (`mara/tools/demo`) for composition, sun direction, LOD and
  layout checks (`node mara/tools/demo/record_demo.js --frames=...` renders stills), and say that lighting quality,
  RT and DLSS were not checked. Its `web-game-playtest` suggestion is in a bundle we don't install; the demo's
  recorder covers that job.
- Where its UE 5.9 notes differ from Shiv's `.uproject` version, his version wins.

When they're installed:

- **Use all of it for all MARA work**: its agents, workflows, planning, design, code, review, asset and engine tools,
  not just testing and debugging. At the start of a session, look at what it offers and use what fits.
- **Sandbox first, every time:** new or changed code runs in a sandbox before it's called done, committed or put into
  the real project. Here that's `bash mara/tools/test_all.sh`; on Shiv's PC it's that plus a real Unreal build and,
  for gameplay, a Play-In-Editor run. Use the skill's own test and debug tools on top of these, not instead of them.
- **Shiv's rules win** over anything the skill says (below): no purchases, sign-ups or licence acceptance on his
  behalf; push only to the session's branch.
- **Not used for MARA:** `game-loop`, `prototype-fast`, `game-jam` (autonomous or throwaway; MARA's design is Shiv's),
  and paid image APIs from `create-game-assets`. The skills target UE 5.9; Shiv's `.uproject` version wins.

## How the code is laid out

- **Python is the reference.** Game rules are written and tuned in `mara/sim/*.py` first, with behaviour tests.
- **Header-only C++ ports** (`unreal/Source/MaraCore/Public/Mara*.h` without UCLASS) are plain C++17, 1:1 with the
  Python, and checked on vectors written by `mara/sim/make_*_vectors.py`.
- **Unreal classes** (subsystems, actors) are thin layers that read DataTables and call the ports.
- **Data** lives in `mara/data/DT_*.csv`; column names must match the `FMara*Row` structs in `MaraDataRows.h`.

## Standing rules from Shiv

- Don't install or run Unreal in a cloud session, and don't buy anything (asset research is fine; purchases are his).
- No real camp names, car brands or famous animal names without a licence: invent them.
- Money is salary only; one vehicle; areas unlock over time; sleep ends the day; no fast travel;
  the clock runs at 10 real minutes per game hour; park-rule fines are 10,000 KES.
- Push to the session's branch only; no pull request unless asked.
- **Every animal species gets its own model**, whatever it is, from an ant to a lion: its own mesh and textures,
  never another species' model re-used or re-coloured. Every row in `DT_Fauna` / `DT_SpeciesVisuals` needs one, and any
  species added later (insects included) comes with its own. `test_spawn_sim.py` fails if two rows point at the same
  Full actor or Mid mesh. Skeletons and animation clips **may** be shared between species as a
  starting point (Shiv, 2026-12-19), as long as each species has its own model.
- **Modelling split (Shiv, 2026-12-22; doc 13 §0):** TRELLIS makes every animal species. Hard-edged assets (the Kifaru
  LX, tents, camp buildings) are built by code in Blender. Shiv approves each species from its Cycles turntable.
- **Claude owns and manages the whole asset pipeline** (Shiv, 2026-12-19): generation, sculpt and cleanup,
  retopology, UVs and baking, rigging, animation, and the Unreal import check. Plan it, track it per species (doc 13
  §8) and keep doc 13 up to date. Within the free route, use several free tools if that gives a better result. Every tool or source is
  judged with the game-dev skills (`create-game-assets` and its 3D pipeline reference, `game-visuals`,
  `performance-optimization`) before it's used. Recommending paid tools is fine; buying, signing up and accepting
  licences stay Shiv's call.
- **Free route only (Shiv, 2026-12-19): all asset work in Blender** (already on his PC), no paid apps. The one-click
  prep is `mara/tools/blender/prep_animal.py` (README there). test_all.sh step 6 tests it, and runs it in real Blender
  when `MARA_BLENDER` points at blender.
- **Animation split (Shiv, 2026-12-19). Claude does not hand-keyframe animal acting.** Claude owns the animation
  *systems*:
  - skeletons (shared per family, doc 13 §8);
  - terrain-aware walking with IK feet;
  - gait blending (walk/trot/run) and turning;
  - breathing, ear and tail layers;
  - retargeting clips across species.

  **Base motion clips** come from a free AI animator if one handles four-legged animals and birds well (ideally
  video-to-motion from wildlife footage). Research: doc 13 §13. If none is good enough, use Claude's procedural
  motion plus free clips on the shared skeletons.
