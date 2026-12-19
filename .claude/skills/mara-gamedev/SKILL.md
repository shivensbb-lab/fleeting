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

## Working with the game-dev skill (`<GAME_DEV_SKILL>`)

Shiv is installing a game-dev skill (name is a placeholder until he sends the link; replace `<GAME_DEV_SKILL>`
everywhere: here, `CLAUDE.md` and doc 10 step 1). When it's installed:

- **Use all of it for all MARA work**: its agents, workflows, planning, design, code, review, asset and engine tools,
  not just testing and debugging. At the start of a session, look at what it offers and use what fits.
- **Sandbox first, every time:** new or changed code runs in a sandbox before it's called done, committed or put into
  the real project. Here that's `bash mara/tools/test_all.sh`; on Shiv's PC it's that plus a real Unreal build and,
  for gameplay, a Play-In-Editor run. Use the skill's own test and debug tools on top of these, not instead of them.
- **Shiv's rules win** over anything the skill says (below): no purchases, sign-ups or licence acceptance on his
  behalf; push only to the session's branch.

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
