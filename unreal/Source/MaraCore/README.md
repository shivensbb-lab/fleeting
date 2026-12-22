# MaraCore (Unreal C++ module)

The gameplay core for the safari guide sim. **Not compiled in Unreal yet**: there's no `.uproject` in this repo.
The maths in it **is** tested.

| File | What it does |
|---|---|
| `Public/MaraScoring.h` | All scoring maths: disturbance stress, sighting value, habituation, guest satisfaction, stars, tips, fault chance. Plain C++17, no Unreal dependency. **Checked against the Python model on 300 shared test vectors** (`unreal/Tests/`) |
| `Public/MaraDataRows.h` | DataTable row structs for every CSV in `mara/data/` |
| `Public/MaraSettings.h` | Project Settings → Game → MARA: which DataTable asset is which |
| `Public/MaraDriveSubsystem.h` | One game drive: `StartDrive` → `ReportSighting` per sighting → `EndDrive` gives stars/tips. Keeps per-species habituation between drives |
| `Public/MaraVehicleStateComponent.h` | Add to the Chaos Vehicle pawn: fuel, engine on/off, noise, km, daily check, random faults by surface |
| `Public/MaraRadioSubsystem.h` | VHF channels, code words, sighting sharing, rival share chance, network goodwill |
| `Public/MaraWorld.h` | Open-world rules: clock, sleep and fatigue, calendar and payday, salary and fines, exams, grid cells and area unlocks, migration by season, sun position. Plain C++17, **checked against `mara/sim/world_sim.py` on 400 shared vectors** |
| `Public/MaraWorldSubsystem.h` | The open world after Crossing Day (GameInstance subsystem): runs the clock, ends the day only on sleep (or collapse at 02:00), pays the salary on the last day of the month, unlocks areas, promotes after exams, saves every night |
| `Public/MaraWorldTypes.h`, `Public/MaraSaveGame.h` | The saved career state |
| `Public/MaraTerritory.h` | Resident territories (where each pride, leopard, herd and hippo pod is, by seed, day and minute; kills that last days) and the day's random events. Plain C++17, **checked against `mara/sim/territory_sim.py` on 3000 shared vectors** |
| `Public/MaraEffects.h` | What the day's events do to the world: zones that close surfaces (black cotton, tracks, drifts, off-road), cut visibility and speed, raise fault chance and attract species, including lingering after the event. Plain C++17, **checked against `mara/sim/effects_sim.py` on 1500 shared vectors** |
| `Public/MaraWildlifeSubsystem.h` | GameInstance subsystem over `MaraTerritory.h`: `GetResidentsNear`, `GetResident`, `GetTodaysEvents`, `CompleteWorldEvent`, and `OnWorldEventStarted`/`Ended` as the clock passes |
| `Public/MaraSpawn.h` | Turning groups into animals: members placed round the group centre (the same spot every time you come back), LOD by distance with a 10% gap against flicker, a Full-detail budget that goes to the nearest. Plain C++17, **checked against `mara/sim/spawn_sim.py` on 900 shared vectors** |
| `Public/MaraWildlifeSpawner.h` | Actor for the persistent level: draws the residents and event herds round the player. Full (< 300 m, nearest 60) = pooled Blueprint actors that walk to their spot; Mid (< 2 km) = one instanced vertex-animated mesh per species; models from `DT_SpeciesVisuals` |
| `Public/MaraSunDriver.h` | Actor that turns the sky rig's DirectionalLight to the real solar position for the game clock (set the light to **Movable**) |

## Adding it to the project

Double-click `unreal/Make-MaraGame.bat`: it does steps 1–6. By hand:

1. Create the UE project as **C++** (or add a C++ class once, so it gets a `Source/` folder).
2. Copy `unreal/Source/MaraCore/` into `<Project>/Source/MaraCore/`.
3. In `<Project>.uproject`, add a module entry: `{ "Name": "MaraCore", "Type": "Runtime", "LoadingPhase": "Default" }`.
4. In `Source/<Project>.Target.cs` and `<Project>Editor.Target.cs`, add `"MaraCore"` to `ExtraModuleNames`.
5. Right-click the `.uproject` → *Generate Visual Studio project files*, then build *Development Editor* in Visual
   Studio 2022.
6. Import `mara/data/*.csv` as DataTables with the matching row structs. Set them in Project Settings → Game → MARA.
   That includes `DT_Career` (`FMaraCareerRow`), `DT_Areas` (`FMaraAreaRow`), `DT_Territories` (`FMaraTerritoryRow`)
   , `DT_WorldEvents` (`FMaraWorldEventRow`) `DT_EventEffects` (`FMaraEventEffectRow`) and `DT_SpeciesVisuals` (`FMaraSpeciesVisualRow`). Also set **Landscape Grid Origin** to
   the world position of tile x0_y0's top-left corner (doc 12).

When it first compiles there may be small fixes (include paths, UHT complaints). Ask Claude in a local session with
the compiler output and it can fix them directly.

## Re-checking everything (the sandbox)

```bash
bash mara/tools/test_all.sh      # pytest, vector freshness, C++ parity, stub-engine compile; expect ALL CHECKS PASSED
```

The individual steps, if you need them:

```bash
python mara/sim/make_test_vectors.py
g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public unreal/Tests/mara_scoring_test.cpp -o mara_scoring_test
./mara_scoring_test unreal/Tests/mara_scoring_vectors.csv   # expect: 300 vectors, 0 mismatches
python mara/sim/make_world_vectors.py
g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public unreal/Tests/mara_world_test.cpp -o mara_world_test
./mara_world_test unreal/Tests/mara_world_vectors.csv       # expect: 400 vectors, 0 mismatches
python mara/sim/make_territory_vectors.py
g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public unreal/Tests/mara_territory_test.cpp -o mara_territory_test
./mara_territory_test unreal/Tests                           # expect: 3000 vectors, 0 mismatches
```
