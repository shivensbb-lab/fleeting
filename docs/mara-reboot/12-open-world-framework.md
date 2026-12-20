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
| Resident animals + daily events | `mara/sim/territory_sim.py` → `MaraTerritory.h`; data `DT_Territories.csv`, `DT_WorldEvents.csv`; Unreal layer `MaraWildlifeSubsystem.h/.cpp` | 19 behaviour tests + **3000 shared vectors, 0 mismatches** |
| What events do (closures, visibility, attraction) | `mara/sim/effects_sim.py` → `MaraEffects.h`; data `DT_EventEffects.csv` | 7 behaviour tests + **1500 shared vectors, 0 mismatches** |
| Animals on screen (placement, LOD) | `mara/sim/spawn_sim.py` → `MaraSpawn.h`; data `DT_SpeciesVisuals.csv`; actor `MaraWildlifeSpawner.h/.cpp` | 5 behaviour tests + **900 shared vectors, 0 mismatches** |
| All Unreal classes | `unreal/Source/MaraCore/Private/*.cpp` | Compile-checked against a stub engine in the sandbox (`bash mara/tools/test_all.sh`); a real build still needs Shiv's PC |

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
game hour of driving covers about 5 km at 30 km/h, the legal limit on reserve tracks (50 km/h on graded roads; doc 07 §7):

| | Game time | Real time | Distance at 30 km/h on a track |
|---|---|---|---|
| Morning drive 06:15–09:45 | 3 h 30 | **35 min** | ~17 km |
| Afternoon drive 16:00–18:30 | 2 h 30 | 25 min | ~12 km |
| Waking day 05:30 → bed at 20:00 | 14 h 30 | 2 h 25 | |
| Waking day 05:30 → bed at 22:00 | 16 h 30 | **2 h 45** | |
| A whole 24 h | 24 h | 4 h (the night is skipped by sleeping) | |
| Camp → Crossing Day tile (~13 km) | **~2 h 30** | ~25 min | 13 km |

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
- **Spending:** each payslip pays living costs (3,000 KES), then your family's share (25% by default, your
  choice), and the rest is yours: save it or buy things for your room (doc 14 §2, `DT_RoomItems`,
  `OrderRoomItem()`). **Never a vehicle.**
- Salaries are game values chosen to feel right, not a pay survey.

## 5. Areas (unlock over time)

The 9 × 9 terrain grid (doc 11 §5) is split into nine areas (`DT_Areas.csv`):

```
row  col: 0   1   2   3   4   5   6   7   8
 0       N   N   N   N   N   N   E   E   E      N = Northern conservancies (Guide, goodwill 0.5)
 1       N   N   N   N   H   H   E   E   E      E = Eastern conservancies (Junior, day 21, goodwill 0.3)
 2       T   T   M   M   H   H   E   E   E      H = Home: Olare Ridge Conservancy (from the start)
 3       T   T   M   M   C   C   E   E   E      M = Musiara & northern river (Junior, day 14)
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
- **Ridge Camp** (where you wake and sleep) is on the river at Landscape-grid local (39,079.68 m, 19,271.64 m), in
  cell (5,2) of the home area, 1.6 km north of the reserve boundary: setting `CampGridLocalCm`. The reserve
  (Talek & central plains, now also cells (4,3) and (5,3)) starts about 1.6 km south of
  camp; the river through camp flows south into it.

### 5.1 The real map: roads, rivers, crossings (2026-12-20)

`mara/tools/map/make_map_data.py` puts the reserve's real geography on the grid as two data tables (grid km: x east,
y south from the top-left of cell (0,0), the frame `world_sim` and the demo use):

- **`DT_MapPlaces`**: the gates (Sekenani, Talek, Oloololo, Oloolaimutia), Purungat and Mara Rianta bridges, Keekorok,
  Talek and Mara Rianta villages, Lookout Hill, Rhino Ridge, Musiara and Serena airstrips, Iseiya campsite,
  two wildebeest crossings and Ridge Camp.
- **`DT_MapRoutes`**: the graded roads (C12 from Sekenani, C14 at Talek, E176 Keekorok to Purungat Bridge, the
  Mara Triangle main road), the Talek and Sand rivers, the Mara River and the reserve boundary.

| Source | Used for | Licence |
|---|---|---|
| OpenStreetMap through Nominatim (`mara/data/sources/osm_mara_extract.json`) | roads, Talek and Sand rivers, gates, bridges, villages, landmarks, the reserve boundary | ODbL 1.0: credit "© OpenStreetMap contributors" in the game's credits |
| Copernicus DEM river trace (`mara/terrain/mara_full_river_splines.json`) | the Mara River (OSM had only short pieces) | as the terrain (doc 11) |
| Management plan 2023–32 (doc 07 §7) | the gate list, zones, Mara River Zone (1.5 km either side) | cited |

**Check:** the DEM river and OSM's two bridges are independent, and both bridges sit within 40 m of the river, so
the projection and grid are right. Tests: `mara/sim/test_map_data.py` (tables up to date, all on the grid, camp where
the sim puts it, bridges and crossings on the Mara).

**Approximate:** the crossings are put on the river nearest Lookout Hill and Iseiya; check them against a crossing
map before building the Crossing Day set. The roads are the main OSM ways only; the hundreds of game-drive tracks
are not in yet.

**Camp moved (Shiv, 2026-12-20: "Move the camp"):** by the OSM boundary the first spot was about 9 km inside the
national reserve, where night drives and off-road driving are banned. Ridge Camp now sits on the river 1.6 km north of
the boundary, about 12 km north of the old spot (the nearest river bank with a safe margin); the home area moved up a
row (cells 4–5 / 1–2), its old row 3 cells joined Talek & central plains, and the Ridge pride and the camp hippo pod
moved with the camp. `test_map_data.py` now checks the camp stays outside the reserve.

## 6. Wildlife across days

| What | How |
|---|---|
| **Habituation** (animals remember disturbance) | Already in `UMaraDriveSubsystem`; now saved every night in the career save |
| **Migration** | `GetMigrationPresence(row)`: the season curve from `DT_Seasonality`, shifted so southern rows fill first (≈ 0.2 months per row). Spawners scale herd density with it |
| **Territories** (prides, coalitions, leopards, herds, hippo pods) | Built: §6.1 |
| **Events** (crossings, rain, fires, snares, meetings...) | Built: §6.2 |
| **Close / mid / far animals** | Mass LOD (doc 11 §6): full skeletons < 300 m, vertex-animated herds to 2 km, numbers-only beyond |

### 6.1 Resident territories (`DT_Territories.csv`, 29 groups)

Every group has a home range (centre and radius in grid km) and is a **pure function of (career seed, day,
minute)**, so nothing about it is saved and it's the same for every system that asks (spawner, radio, other guides).
`WorldSeed` is picked when a career starts, so each career has its own animals.

- **Each day** the group picks a resting spot in the inner half of its range.
- **In its species' peak hours** (`DT_Fauna.PeakHours`, e.g. lions 05–09 and 16–20) it goes out towards a roaming
  point and comes back (a sine curve), scaled by `RoamScale`. Hippos (0.15) and crocodiles (0.1) stay by the water.
- **Kills:** each day has `KillChancePerDay`; after a kill the group stays on it for `KillStayDays` (lions 2, leopards
  3 with the carcass up a tree). This is what makes "go back to yesterday's kill" work.
- **Presence:** wild dogs are in range on ~8% of days and the rhino on half; everyone else is always around.

| Group | Where | Why it's there |
|---|---|---|
| Ridge pride, Camp hippo pod | Around camp (cell 5,2) | Something to find on day 1 of the open world; hippos you hear from the tent |
| Confluence pride, Crossing hippo pod, Crossing crocodiles | Crossing Day tile (3,4) | The animals of doc 08, still there afterwards |
| 9 prides | At least one in **every area** (tested) | Each unlock has its own lions |
| Leopards | Within 2 km of a river (Talek luggas, the Mara) or on a kopje | Riverine cover |
| Hippos, crocodiles | Within 300 m of a mapped river (tested against `mara_full_river_splines.json`) | |
| Three-brother coalition | 14 km range across the Ridge and Confluence prides | Males patrol several prides |

All names are **invented** (no real pride or cat names). `UMaraWildlifeSubsystem::GetResidentsNear(location, range)`
returns what's around the vehicle (nearest first, with state and group size). `GetResident(name)` answers the radio.

**Why it matters with the 6× clock:** a drive covers ~23 km, so the guide has to know where the residents are.
Knowledge, not range, finds the animals.

### 6.2 Random events (`DT_WorldEvents.csv`, 12 events)

Rolled once per day from the same seed: **at most 2 a day, none on Crossing Day**. Each has a season curve (a
`DT_Seasonality` row), a minimum grade and day, the areas it can happen in (only **open** areas count), a start window,
a duration, a cooldown and a goodwill reward.

| Event | When | What you do |
|---|---|---|
| Herds gathering at a crossing | Jul–Oct (`RiverCrossings`), only in **Mara River cells** | Get there, position well, don't block the herd |
| Afternoon downpour / River in flood | The rains (`LongRains`) | Black-cotton tracks and drifts close; drive round them |
| Colleague stuck in the mud | Rains | Tow them: costs time, earns respect |
| Grass fire | Dry months (`FireRisk`, new row) | Stay upwind; raptors work the edge |
| Snare line found / Injured animal | All year | Radio the rangers / vet unit: **community goodwill** |
| Community meeting | Home conservancy, every couple of weeks at most | Go: +0.05 goodwill (unlocks the community-gated areas) |
| VIP booking, supply run, newborns reported, ranger checkpoint | All year | Guests, logistics, a reason to drive somewhere new |

`OnWorldEventStarted` / `OnWorldEventEnded` fire as the clock passes each event's start and end; the radio, HUD,
weather and spawners listen. `CompleteWorldEvent(name, bHandledWell)` pays its goodwill. Events you don't reach
simply end; there's no fast travel to catch them.

The cooldown looks at the raw daily rolls of the days before, so it needs no saved history.

### 6.3 What events do to the world (`DT_EventEffects.csv`, `MaraEffects.h`)

A running event makes a **zone** around its spot (`RadiusKm`; 0 = the whole map). Full strength inside 80% of the
radius, fading to nothing at the edge. Zones from **yesterday** count too, so evening rain still matters at dawn.

| Event | Zone | While it runs | After it ends (linger) |
|---|---|---|---|
| Afternoon downpour | 12 km | Black cotton and minor tracks **closed**; spotting ×0.6, speed ×0.7, faults ×1.8 | Closures and faults stay **14 h** (until the next morning) |
| River in flood | Whole map | Every **drift** across a lugga closed all day | — |
| Grass fire | 3 km | Off-road closed; smoke: spotting ×0.8; raptors and bustards attracted (×3.5 density) | Burnt ground stays closed to off-road for 12 h |
| Herds gathering at a crossing | 2 km | Wildebeest, zebra, crocodiles and lions attracted (density ×4 near the bank) | 1 h |
| The rest (snare, meeting, checkpoint...) | Small | Interaction point only | — |

Combining: multipliers multiply (weighted by zone strength), closures apply where strength ≥ 0.5, and each species
keeps its strongest attraction. **In Unreal:** `UMaraWildlifeSubsystem::GetEffectsAt(location)` returns the closures,
multipliers and attraction; `GetSpottingMultiplierAt` combines them with fatigue. The vehicle already uses it: rain
turns dry black cotton into **wet** black cotton for faults (the classic Mara trap), and weather raises the fault
chance. The road graph and spawners read the same call.

### 6.4 Animals on screen (`MaraSpawn.h`, `AMaraWildlifeSpawner`, `DT_SpeciesVisuals.csv`)

Place one **`AMaraWildlifeSpawner`** in the persistent level. Twice a second it asks for every group within 2.2 km
and turns each into animals:

- **Where each animal stands:** spread round the group centre from (seed, group, day, member), so the pride is lying
  in the same places when you come back. Spread = `SpacingM × √size`, tighter when resting (×0.6) and round a kill
  (×0.4). Each animal is snapped to the ground with a trace.
- **Level of detail:** **Full** under 300 m (the Blueprint actor with skeleton and AnimBP, walking to its spot at
  `WalkSpeedMps` in real time, not the 6× clock), **Mid** out to 2 km (an instance of a vertex-animated static
  mesh; one instanced component per species), nothing beyond. Going back out needs 10% more distance, so animals
  don't flicker at the edge. At most **60 Full** animals: the nearest get them, the rest stay Mid.
- **Events:** a running event with attraction (a crossing, a fire) adds a group of each attracted species at its spot,
  `round(GroupSizeMin × (1 + AttractWeight))` animals, using the species' smallest group from `DT_Fauna` (a crossing,
  weight 3: 40 wildebeest, 20 zebra, 4 crocodiles, 4 lions).
- **Pooling:** Full actors that leave range are hidden and reused (16 per species), not destroyed.
- **Before the models exist:** `FullActorClass` and `MidMesh` are empty in `DT_SpeciesVisuals`. A species with no Full
  class is drawn with its Mid mesh up close; one with neither is skipped with one log warning. Fill them in as the
  models from doc 09 arrive.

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

- **Animal behaviour beyond standing and walking to a spot:** grazing drift, alarm and flight from the vehicle
  (`FlightDistanceVehicle_m` in `DT_Fauna`), hunts. The spawner places them; an AI layer (Mass or StateTree) acts.
- **Migration herds** (thousands of wildebeest) need Mass Entity crowds, not the resident spawner; the spawner caps a
  group at 150 drawn animals.
- **Interaction actors** for the small events (the snare line, the office, the stuck vehicle) and the road graph's
  use of `GetEffectsAt` for routing round closed tracks.
- **Births and deaths** in the territories (group sizes vary by day today; cubs come with the `NewbornSighting` event).
- **UI:** clock, fatigue, payslip screen, map with open and closed areas.
- **Compiling the Unreal code** on Shiv's PC (doc 10 step 4). The maths is tested; the Unreal classes aren't.
