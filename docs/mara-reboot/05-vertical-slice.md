# 05: Vertical slice, "Crossing Day"

The first playable slice for the safari-guide life sim, built on the **real** terrain in `mara/terrain/`.
It's one morning drive in the reserve during migration season. It's small enough to finish, and it exercises the
systems that make the game different: finding animals, positioning the vehicle well, following the rules, and guests
who care about all of it.

## 1. Where it happens (real ground)

The hero tile is **7.8 × 7.8 km** around the **Mara–Talek confluence** and the crossing stretch of the Mara River just
south of it (about 35.009–35.081°E, 1.424–1.496°S). It was traced from Copernicus GLO-30 data:

- **The Mara River** enters from the north and bends south-west across the tile. It drains about 3,400 km² above the
  Talek and about 6,350 km² below it (≈ 33 m bank-full width in the splines).
- **The Talek River** joins from the east at about 35.064°E, 1.434°S (≈ 2,660 km², ≈ 29 m wide).
- Two smaller luggas (≈ 40 km² and ≈ 210 km²) give dry-season sand beds for tracks and leopard cover.
- The terrain falls only about 105 m across the whole tile (1,473–1,578 m). It is rolling plain cut by the river and
  luggas, as in the reference photos.

Landmarks taken from the heightmap (positions are Landscape-local cm in the hero tile):

| Landmark | Why it's there | Where |
|---|---|---|
| **Crossing A, "the gentle ford"** | Gentlest banks along the Mara in the tile: slope under 5° within ~115 m, ~5 m of relief | UE (545 502, 154 465), 35.0591°E 1.4388°S, just below the Talek mouth |
| **Crossing B, "the drop"** | Steepest bank: herds leap down ~14 m of bank. The dramatic crossing. | UE (520 049, 284 543), 35.0568°E 1.4506°S |
| **Crossing C** | Second steep bank, ~21 m relief. Crocodile ambush pool below it. | UE (358 049, 446 543), 35.0423°E 1.4653°S |
| **East rise** | 64 m above the river, ~1.2 km from it. The guide's lookout to scan for gathering herds. | UE (464 160, 501 293), 35.0518°E 1.4702°S |
| **West high ground** | Highest interior point (88 m above the river), the sundowner spot looking back over the river | UE (129 965, 80 454), 35.0218°E 1.4322°S |

*Caveat:* the source is a surface model, so riverine forest adds a few metres beside the channel and can exaggerate
"steep bank" readings. Check A/B/C against satellite imagery when sculpting. Real crossing points carry local names
used by guides. Use invented names in-game unless the lodge consultant (see 04) approves using real ones.

### Real-world rules this tile brings

This stretch is **inside the National Reserve**; the west bank is the Mara Triangle. So the slice teaches **reserve
rules** rather than conservancy freedoms (07 §7.1):

- **Stay on tracks.** There is no off-road driving. Leaving a track is a visible breach with a ranger-patrol risk.
- **No vehicle cap**, so crossings draw crowds of vehicles. Getting a good spot without boxing in the herd is the skill.
- **Never block a crossing line.** Vehicles parked on the far bank turn herds back (real and well documented). In the
  sim this is a large stress hit for the herd and a large ethics hit for the guide.

The lodge itself is fictional and **not** in this tile. Guests arrive by the track from the north edge, as if driving
down from a conservancy camp. That keeps the fictional camp off real ground and saves building the lodge for this slice.

## 2. The slice in one paragraph

It's 06:15 in August. Three guests are aboard: a First-timer, a Photographer and a Nervous guest (archetypes from
`DT_GuestArchetypes`). The radio says herds have been massing east of the Talek. The guide picks a route down the
tracks, reads signs on the way (vultures, alarm calls, fresh tracks), and finds and interprets 4–8 sightings drawn
from `DT_Fauna` × `DT_Seasonality`. The guide then chooses where to wait for a crossing that may or may not happen,
and either gets the guests the shot of their lives or watches a crowd of vehicles turn the herd back. The drive ends
at about 09:45 with a star rating, reviews and reputation from the satisfaction model (money is salary only, doc 07 §8).

Crossing Day is the **first mission**. When it ends, the game opens into the full open world (doc 11).

## 3. What's in and what's out

| In | Out (later) |
|---|---|
| Hero tile landscape, Mara + Talek rivers (splines), 2 luggas | The full 70 km reserve (blockout heightmap only, as background) |
| One vehicle (open-sided Land Cruiser), driving on tracks, engine off/idle, positioning | Off-road rules, breakdowns, mud |
| Golden hour → mid-morning lighting (`unreal/Scripts/mara_sky_rig.py` "golden" → "midday") | Weather, night drives |
| Fauna: wildebeest + zebra herds (Mass, crossing behaviour), lion pride resting, crocodiles, hippos, elephant family, giraffe, plains game, 3 birds | Leopard, cheetah hunts, rare species |
| Guests: 3 archetypes, satisfaction / patience / fear, dinner-table review | Lodge, career progression, money spending |
| Radio: 2 rival AI guides who report or crowd sightings | Full guide network and goodwill |
| Photo mode with the score from 07 §7.8 | Photo editing and sharing |
| Reserve rules: stay on tracks, crossing-line etiquette | Conservancy rules |

## 4. Systems and their sources

| System | Source of truth | Status |
|---|---|---|
| Terrain, rivers | `mara/terrain/*`, `unreal/Scripts/mara_import_rivers.py` | **Built** (data); import not yet run in Unreal |
| Sky / time of day | `unreal/Scripts/mara_sky_rig.py` | Written; not yet run in Unreal |
| Species data | `mara/data/DT_Fauna.csv` → `FMaraFaunaRow` | **Built** (data + struct) |
| Season weights | `mara/data/DT_Seasonality.csv` (migration, crossings, rain, occupancy) | **Built** |
| Sighting value by behaviour | `mara/data/DT_SightingBehaviour.csv` | **Built** |
| Guests | `mara/data/DT_GuestArchetypes.csv` | **Built** |
| Satisfaction, stress, habituation maths | `mara/sim/drive_sim.py`. Port it to C++ once the numbers settle. | **Prototype, tested** |
| Herd + crossing behaviour | GDD 01 §1.3 (Mass processors) | Design only |
| Vehicle | Chaos Vehicle; asset from the 03 shortlist | Not started |
| Animals (meshes/rigs) | 03 asset table (Fab packs to check) | Not started; no purchases yet |

## 5. What the prototype says about the numbers (Aug, 400 drives per cell)

From `python mara/sim/drive_sim.py` and `--season`:

| | Respectful guide (Aug) | Pushy guide (Aug) | Respectful (Apr, long rains) |
|---|---|---|---|
| First-timer, stars | 3.72 | 3.26 | 2.79 |
| Photographer | 3.49 | 3.24 | 2.75 |
| Birder | 2.92 | 2.16 | 2.12 |
| Repeat / VIP | 3.00 | 2.35 | 2.19 |

Over a 30-day season a pushy guide averages about 2.6 stars to the respectful guide's 3.2, and gets less than half
the guest generosity score (the sim's old tip number, now a review signal only). Cheetah habituation collapses (1.0 → 0.05) and leopard falls to 0.25, so those sightings dry up.

How to read this: the **baseline** guide in the sim has average skill. Reaching 4–5 stars must come from the player's
skill (reading signs, positioning for light, timing a crossing, interpreting well), and those are the things the slice
has to make fun. Tuning knobs live in the CSVs and at the top of `drive_sim.py` (`STAR_MIDPOINT`, `STAR_SPREAD`).

Open questions the prototype raises:

- Should a pushy approach pay off *short-term* for first-timers, so the temptation is real? Right now guests punish
  breaches straight away, so there's no temptation.
- April is harsh (rain + no migration). That's realistic, but the low season needs its own draw (green-season light,
  newborns, fewer vehicles) or it'll feel like a penalty.

## 6. Build order (about 6 weeks for one person + Claude, after the Unreal project exists)

1. **Week 1: ground.** Create the UE project (copy `unreal/ProjectTemplate/*`). Import the hero heightmap with the JSON
   scales and run the river script. Flatten the riverine canopy band. Build an auto-material from the slope and river
   masks. Lay out tracks by hand along ridges.
2. **Week 2: light and look.** Run the sky rig and match the reference board (06). PCG grass + acacia scatter on the
   masks. Take a first "postcard" shot from the east rise.
3. **Week 3: vehicle and camera.** Chaos Vehicle on tracks; seated guide/guest camera; engine on/off; binoculars.
4. **Week 4: herds and crossing.** Mass herd gathering on the east bank, hesitation logic, the crossing at A/B/C,
   crocodiles. Rival vehicles that can block the line.
5. **Week 5: guests and scoring.** Port `drive_sim.py`'s satisfaction/stress maths to C++ and read the DataTables.
   Photo mode. End-of-drive review screen.
6. **Week 6: polish and playtest.** Tune with the CSVs. Record a 3-minute capture for feedback.

## 7. What's needed from Shiv (things the cloud session can't do)

- Install UE 5.4+ and create the project (01-tooling-setup has the Windows checklist), then run the two scripts.
- Decide whether the Unreal project gets its own repo (recommended: Git LFS, lockable assets).
- Check the Fab animal packs (species, rigs, licence) before buying anything. Nothing has been bought.
- Confirm the Copernicus DEM licence allows commercial use (see `mara/tools/terrain/README.md`).
