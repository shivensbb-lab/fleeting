# 12: Open-world framework

Doc 11 says **what** the open world is. This doc says **how it's built** and where each piece lives. Shiv's rules
come first, because everything else hangs off them:

| Rule (Shiv) | Where it's enforced |
|---|---|
| **Money only comes as a monthly salary** | `MaraWorld::MonthlySalary`/`Payslip`, paid in `UMaraWorldSubsystem::EndDay` on the last day of each month; `DT_Career` |
| **New areas unlock over time** | `DT_Areas` + `MaraWorld::AreaOpen`, checked every night and after promotions and goodwill changes |
| **One vehicle, no vehicle unlocks** | `DT_Vehicles` has one player vehicle (Kifaru LX); nothing in the framework grants another |
| **You must sleep to end the day** | `UMaraWorldSubsystem::TryGoToBed` (from 20:00, at a bed); only `EndDay` advances `DayIndex` |

## 1. The pieces

| Layer | File | Tested how |
|---|---|---|
| Rules (maths) | `mara/sim/world_sim.py` → `unreal/Source/MaraCore/Public/MaraWorld.h` | 11 behaviour tests (pytest) + **400 shared vectors, 0 mismatches** (g++) |
| Data | `mara/data/DT_Career.csv`, `DT_Areas.csv` (+ the existing tables) | pytest: grid covered exactly once, grades ordered, pay rises with grade |
| State + events + save | `MaraWorldSubsystem.h/.cpp`, `MaraWorldTypes.h`, `MaraSaveGame.h` | **Not compiled yet** (needs Unreal on Shiv's PC) |
| Sky | `MaraSunDriver.h/.cpp` (+ `unreal/Scripts/mara_sky_rig.py`) | Sun maths tested (mid-August: sunrise ~06:45, sunset ~18:40, noon ~74.5° up in the north); the actor isn't compiled yet |
| Terrain | `mara/tools/terrain/build_mara_terrain.py --world-tiles` | Seams checked: 0.0 m difference between neighbouring tiles |
| Drives, guests, scoring | `MaraDriveSubsystem`, `MaraScoring.h` (existing) | 300 shared vectors |

## 2. From Crossing Day to the open world

```
New game ─► NewCareer()  (day 1, 05:30, Spotter, clock running)
            Crossing Day mission (doc 08), scripted; area rules are off
            Debrief ends ─► BeginOpenWorld()     ← the open world starts here
            Rest of day 1 is free roam around camp
            20:00+ at your tent ─► TryGoToBed(true) ─► EndDay ─► Day 2, 05:30 (saved)
```

`ContinueCareer()` loads the save (written every time you sleep). There's no mid-day save by design: the bed is the
save point, which fits the "sleep ends the day" rule. An autosave for crashes can be added without changing that.

## 3. One day, as code sees it

| Time | What happens | Calls / events |
|---|---|---|
| 05:30 | Wake (or 08:00 after a collapse: `bMissedMorning`, and Mama Njeri covers your drive) | `OnNewDay(Day, bMissedMorning)` |
| Each game hour | Schedule hooks: booking board, radio chatter, animal routines | `OnHour(Hour)` |
| Driving | Clock at 6× (a game hour = 10 real min); fatigue +0.06/h | `SetActivity(Drive)` |
| In camp | Same clock speed; fatigue +0.035/h | `SetActivity(Camp)` |
| Jobs that take time | Tyre change, workshop, waiting at a crossing | `AdvanceMinutes(n)` |
| After each drive | Average guest stars feed your **performance**, not your wallet | `RecordDrive(avgStars)` |
| Rule broken | Fine off your next pay; serious ones block raises and exams | `AddFine(kes)`, `RecordSeriousBreach()` |
| Midday rest | Lowers fatigue, uses time, never ends the day | `Nap(minutes)` |
| 23:00 | Saitoti and the HUD tell you to go to bed | `OnLateNight` |
| 20:00 onward, at a bed | **Sleep** ends the day: pay (if it's the last day of the month), raises, area unlocks, save | `TryGoToBed(true)` → `OnPayday`, `OnAreaUnlocked`, `OnNewDay` |
| 02:00, or fatigue reaches 1 | You fall asleep where you are and miss the morning drive | `OnCollapsed` → day ends anyway |

### Time, distance and no fast travel (Shiv: 10 real minutes per game hour, no fast travel)

The clock runs at **6×** in every activity (`RealMinutesPerGameDay` = 240). The vehicle drives at real speed, so one
game hour of driving covers about 7 km at 40 km/h:

| | Game time | Real time | Distance at 40 km/h on a track |
|---|---|---|---|
| Morning drive 06:15–09:45 | 3 h 30 | **35 min** | ~23 km |
| Afternoon drive 16:00–18:30 | 2 h 30 | 25 min | ~17 km |
| Waking day 05:30 → bed at 20:00 | 14 h 30 | 2 h 25 | |
| Waking day 05:30 → bed at 22:00 | 16 h 30 | **2 h 45** | |
| A whole 24 h | 24 h | 4 h (the night is skipped by sleeping) | |
| Camp → Crossing Day tile (~13 km) | **~2 h** | ~20 min | 13 km |

A full working day fits in an evening's play, and the bed (the save point) is a natural place to stop. The catch is
distance: a drive covers about half the ground a real one would, so the good sightings have to be **close to where
you are** (animal territories and the radio matter more than range). Crossing Day (doc 08) keeps its own scripted
clock: its beats and time skips carry the morning from 05:40 to 09:45 in about an hour of play. The 6× clock starts
with the open world after the debrief. **Midday** in camp is where you can
skip time (`Nap`, workshop jobs, `AdvanceMinutes`); there's still no fast travel.

**Fatigue matters:** `GetSpottingMultiplier()` (1.0 rested, ~0.75 at the end of a normal day, 0.55 exhausted)
scales your spotting range and how quickly animals are noticed. Short nights carry tiredness into the next day.

## 4. Money (salary only)

- **Pay:** `DT_Career.MonthlySalaryKES` for your grade, × (1 + raise)^steps. It's paid when you sleep on the last
  day of the month. The game calendar starts on Crossing Day, **14 August**, so the first payday is the night of
  31 August (day 18).
- **Raises:** at each year in a grade, +1 step if your average stars were ≥ 3.5 with no serious breaches.
- **Fines: 10,000 KES per park-rule breach** (Shiv), via `FineParkRuleBreach()`. They come off the next payslip; if
  they're bigger than the pay, the rest carries over. One fine is a quarter of a junior guide's 40,000 KES month.
- **Guests never pay you.** Their stars and reviews feed raises and exams. (`TipUSD` in the scoring code is now only a
  "generous review" signal.)
- **Spending** (later): living costs, money sent to your family (a life thread), personal kit. **Never a vehicle.**
- Salaries are game values chosen to feel right, not a pay survey.

## 5. Areas (unlock over time)

The 9 × 9 terrain grid (doc 11 §5) is split into nine areas (`DT_Areas.csv`):

```
row  col: 0   1   2   3   4   5   6   7   8
 0       N   N   N   N   N   N   E   E   E      N = Northern conservancies (Guide, goodwill 0.5)
 1       N   N   N   N   N   N   E   E   E      E = Eastern conservancies (Junior, day 21, goodwill 0.3)
 2       T   T   M   M   H   H   E   E   E      H = Home: Olare Ridge Conservancy (from the start)
 3       T   T   M   M   H   H   E   E   E      M = Musiara & northern river (Junior, day 14)
 4       T   T   C  [C]  C   C   E   E   E      C = Talek & central plains (Junior); [C] = Crossing Day tile
 5       T   T   S   S   S   S   K   K   K      S = Sand River & southern plains (Guide, day 30)
 6       T   T   S   S   S   S   K   K   K      K = Keekorok & eastern plains (Guide, day 45)
 7       B   B   B   B   B   B   B   B   B      T = Mara Triangle (Guide, day 60)
 8       B   B   B   B   B   B   B   B   B      B = Southern border country (Senior guide, day 90)
```

- An area opens when **grade ≥ its rank, days worked ≥ its day, and community goodwill ≥ its threshold**. Once open,
  it stays open.
- **Driving into a closed area is possible** (no invisible walls). `OnEnteredClosedArea` fires; design it as a radio
  call from Mama Njeri, then a 10,000 KES fine after a few game minutes if you stay.
- **Off the map** (`OnLeftMap`): turn the vehicle back with a "track ends" moment.
- **Check before placing content:** the area boundaries are approximate, the conservancy names are fictional, the
  **Kenya–Tanzania border in the bottom rows must be checked against a boundary map**.
- **Ridge Camp** (where you wake and sleep) is on the river at Landscape-grid local (39,884.47 m, 31,052.68 m), in
  cell (5,3) of the home area: setting `CampGridLocalCm`. The reserve (Talek & central plains) is just across the
  water in row 4.

## 6. Wildlife across days

| What | How |
|---|---|
| **Habituation** (animals remember disturbance) | Already in `UMaraDriveSubsystem`; now saved every night in the career save |
| **Migration** | `GetMigrationPresence(row)`: the season curve from `DT_Seasonality`, shifted so southern rows fill first (≈ 0.2 months per row). Spawners scale herd density with it |
| **Territories** (prides, coalitions, leopards) | Next to build: a daily update on `OnNewDay` that moves each group's home range centre a little, with births/deaths. Stored per territory, not per animal |
| **Events** (kills, births, crossings, fires) | Next to build: rolled on `OnHour` per area, placed in the world with a start and an end (you can miss them) |
| **Close / mid / far animals** | Mass LOD (doc 11 §6): full skeletons < 300 m, vertex-animated herds to 2 km, numbers-only beyond |

## 7. Unreal setup: World Partition, streaming, time of day

**Landscape**
- Import all `mara_world_x{c}_y{r}_height_r16.png` as **one tiled Landscape** (*Landscape → Import from file*,
  World Partition on). 2017 is one of Unreal's standard sizes: 63-quad sections, 2×2 per component, 16×16
  components per tile.
- Scale: X/Y **386.8785** (3.868785 m), Z from any tile's `*_unreal_import.json` (all tiles share one). Place it
  unrotated, then copy its location into **Project Settings → MARA → Landscape Grid Origin** (the north-west corner
  of tile x0_y0).
- Rivers: run `mara_import_rivers.build(<tile json>, clear=False)` for each tile after the first.

**World Partition** (starting values, tune on Shiv's PC)

| Setting | Value | Why |
|---|---|---|
| Main runtime grid cell size | 256 m (25,600 cm) | Default; fine for grass, rocks and props |
| Main grid loading range | 768 m | ~25 s of driving at 110 km/h, enough to stream ahead |
| Second grid "Landmarks" (big trees, kopjes, camp) | cell 1 km, range 4 km | Landmarks visible from the ridges |
| HLOD | On for both grids | Distant trees and rocks as merged meshes |
| Streaming source | The **vehicle** (or the player on foot) | Built-in: the player controller is a source; add the vehicle if you detach the camera |
| Landscape | Streaming proxies per cell (the default with World Partition) | |
| Data Layers | `Season_LongRains`, `Season_Dry`, `Migration` | Swap grass and water state and herd set-dressing by date |

If driving fast causes hitches, lower the top speed in long grass (it's realistic), raise the loading range, or use
the "Fast" profile (doc 06 §4b).

**Time of day**
- Run `mara_sky_rig.py` once, set its DirectionalLight to **Movable**, place an **AMaraSunDriver** and assign the
  light. The sun then follows the real Mara sun for the game date and time (East Africa Time): in mid-August the sun crosses the horizon at ~06:45
  and ~18:40, with the noon sun high in the north.
- Lumen HWRT and the DLSS settings are unchanged (doc 06); a moving sun is fully supported by Lumen.

## 8. What isn't built yet

- The **territory** and **event** systems (§6): the designs are above; the code is the next step.
- **UI:** clock, fatigue, payslip screen, map with open and closed areas.
- **Compiling the Unreal code** on Shiv's PC (doc 10 step 4). The maths is tested; the Unreal classes aren't.
