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

## Adding it to the project

1. Create the UE project as **C++** (or add a C++ class once, so it gets a `Source/` folder).
2. Copy `unreal/Source/MaraCore/` into `<Project>/Source/MaraCore/`.
3. In `<Project>.uproject`, add a module entry: `{ "Name": "MaraCore", "Type": "Runtime", "LoadingPhase": "Default" }`.
4. In `Source/<Project>.Target.cs` and `<Project>Editor.Target.cs`, add `"MaraCore"` to `ExtraModuleNames`.
5. Right-click the `.uproject` → *Generate Visual Studio project files*, then build *Development Editor* in Visual
   Studio 2022.
6. Import `mara/data/*.csv` as DataTables with the matching row structs. Set them in Project Settings → Game → MARA.

When it first compiles there may be small fixes (include paths, UHT complaints). Ask Claude in a local session with
the compiler output and it can fix them directly.

## Re-checking the maths

```bash
python mara/sim/make_test_vectors.py
g++ -std=c++17 -O2 -I unreal/Source/MaraCore/Public unreal/Tests/mara_scoring_test.cpp -o mara_scoring_test
./mara_scoring_test unreal/Tests/mara_scoring_vectors.csv   # expect: 300 vectors, 0 mismatches
```
