# 11: The open world after Crossing Day

**Shiv's call:** "after first mission there should be open world." So Crossing Day (doc 08) is the guided first
mission, and when Mama Njeri says *"Tomorrow you're on the conservancy… Rest."*, the game opens up. From day 2 on
you live and work in the whole Mara, about **70 × 70 km of real terrain**, and nothing is on rails any more.

## 1. What opens up, and when

| Moment | What the player gets |
|---|---|
| End of Crossing Day (debrief) | **Open world from here.** The rest of day 1 is free roam; at night you go to bed, and that ends the day (and saves). You wake on day 2 at 05:30 |
| Day 2 | The camp, the conservancy (home ground: off-road allowed, night drives) and the reserve boundary. Guests come from the booking board |
| Career grade "Junior guide" (doc 07 §10) | Your own vehicle and reserve day-trips on your own |
| Later grades | Far corners of the map (Mara Triangle side, Sand River south), VIP and photo safaris, longer trips, flying camps |

**Shiv's rules for the open world:** money only comes as a monthly **salary**; **areas unlock over time**; there is
**one vehicle**, the Kifaru LX, for the whole game (no vehicle unlocks); and **you must sleep to end the day**. The
systems that implement these are in doc 12 (the open-world framework).

**The map is never walled off.** The limits are the ones a real guide has: fuel and range, daylight
(reserve gates, no night driving in the reserve), park fees, the guests' patience, rules and fines, and what your
camp lets you do at your grade. A junior can still drive to the far south on a day off; it just costs fuel and
time, and the head guide will ask why.

## 2. The daily loop (the open world's spine)

1. **05:30, camp:** the booking board (today's guests and their requests), the radio, the weather, a vehicle check.
2. **Morning drive (06:00–10:00):** you choose where to go. The world tells you through tracks, birds, other
   guides' radio calls and your field journal.
3. **Midday, free time:** this is where the open world lives:
   - scout alone;
   - follow up yesterday's tracks;
   - fix the car in the workshop;
   - help the rangers;
   - photograph for the camp;
   - study for the guide exam;
   - rest. Fatigue is real: it lowers how far you see.
4. **Afternoon drive (15:30–18:30):** new guests or the same ones; a sundowner spot.
5. **Night:** a night drive (conservancy only), dinner with the guests (reviews), the journal, then **sleep**. Going
   to bed is the only way a day ends: it saves the game, restores fatigue and starts the next morning at 05:30.

**Days off** (1 in 6) have no guests: pure exploring, fixing the car, or a long trip to the far corners.

## 3. A living world (it goes on whether you watch or not)

| System | What it does | Built from |
|---|---|---|
| **Animal territories** | Lion prides, cheetah coalitions and leopards keep home ranges, move with prey and the seasons, have cubs, fight, die | `DT_Fauna` ranges + Mass agents; off-screen they're cheap map-level states |
| **The migration** | Herds move north into the Mara around July, cross the rivers at several real points, and leave around October | `DT_Seasonality`; Crossing Day's crossing sites A/B/C plus more along the Mara and Talek |
| **Events** | Kills, births, river crossings, a stuck vehicle, a snared animal, a grass fire, a rainstorm closing a lugga | Event scheduler; each event has a place, a start and an end, so you can miss it |
| **Other guides** | Kamau and the rival camps drive their own routes, share (or don't share) sightings on the radio, crowd sightings | Radio subsystem (`RivalShareChance`, goodwill) |
| **Weather and seasons** | Long rains make the black-cotton soil impassable and the grass tall; dry season brings dust and crowds | `DT_Seasonality`, `DT_VehicleFaults` mud multipliers |
| **Memory** | Animals remember disturbance (habituation, doc 07); the community and the rangers remember how you behave | `UMaraDriveSubsystem` habituation, goodwill values |

## 4. Things to do beyond game drives

Side work in the open world (none of it is a marker-chasing checklist; it comes from the world and the radio):

- **Tracking:** follow spoor from a kill site to a leopard's tree (field journal, doc 07 §6).
- **Ranger calls:** a snared zebra, a broken-down tourist vehicle, a fence breach. Help and goodwill goes up.
- **Research:** log ID photos of known lions and cheetahs (whisker spots, ear notches) for the conservancy's monitoring.
- **Community:** take a cultural visit with guests to a manyatta (done with care; it needs consultant review).
- **Photo commissions:** the camp wants a leopard shot for its brochure, or a crossing at golden hour.
- **Exams:** the practical and written guiding exams that unlock grades.
- **Your car:** the one Kifaru LX you keep for the whole game. Keep it serviced, fix faults, keep it clean.

## 5. The map: real ground at walking-level detail

The whole map uses the same real data as Crossing Day: Copernicus 30 m elevation, reprojected and traced for rivers.
To make the whole map as detailed as the hero tile, the terrain tool now builds it as a **9 × 9 grid of tiles** that
fit together exactly:

| | Value |
|---|---|
| Tile | 2017 × 2017 px at **3.868 m/px** = 7.8 km (the same as the Crossing Day tile) |
| Grid | 9 × 9 = **70.2 km square**, 34.80–35.43 °E, 1.14–1.78 °S |
| Crossing Day tile | Cell **(3, 4)**, exactly where the current hero tile is |
| Heights | One shared encoding for all tiles (1350–2280 m, 1.4 cm per step), so seams match |
| Seams | Verified: neighbouring tiles' shared edges are identical (0.0 m difference) |
| Rivers | Water-plugin splines per tile, already in the whole Landscape's space |
| Size | About 2 MB per heightmap, ~160 MB for all 81 (generate them, don't commit them) |

```bash
cd mara/tools/terrain
# Phase 1: the 3x3 block around Crossing Day (23 km square)
python build_mara_terrain.py --out ./out --world-tiles 3,3 4,3 5,3 3,4 4,4 5,4 3,5 4,5 5,5
# Everything
python build_mara_terrain.py --out ./out --world-tiles all
```

**Being honest about detail:** the real elevation is 30 m data. Below that, the 3.9 m tiles are smooth
interpolation. Small detail (erosion gullies, termite mounds, rocks, game trails, tyre ruts) is added procedurally
by PCG and materials, guided by the slope and river masks. The **shape** of the land is real; the small
stuff is plausible, not surveyed.

## 6. How it's built in Unreal

- **World Partition** on one big map; the tiles import as **one Landscape** (*Import from file*, tiled heightmap
  `mara_world_x{col}_y{row}`), and Unreal streams it in cells.
- **HLODs** for distant trees and rocks; **Lumen Far Field** (already on in `DefaultEngine.ini`) for distant
  lighting.
- **Data Layers** for seasons: long-rains grass and water, the migration herds, wet black-cotton tracks.
- **Animals:** Mass entities at three levels:
  - **close** (under 300 m): full skeletal animation and behaviour;
  - **mid** (300 m to 2 km): cheap vertex-animated herds;
  - **far / off-screen:** no meshes, just a map-level simulation of where each herd and pride is.
  The migration is mostly the far and mid levels.
- **Save game:** the world state (pride positions, cubs, habituation, goodwill, the calendar, the car) is saved
  each night at camp. Animal positions are stored per territory, not per animal.
- **Performance target on Shiv's PC** (RTX 5070 Ti, 1440p): the same as the slice, a base ≥ 60 fps before Frame
  Generation. The open world risks are streaming hitches while driving fast and herd counts. The "Fast" profile
  in doc 06 §4b is the fallback.

## 7. Build order (after the Crossing Day slice)

| Phase | What | Rough time |
|---|---|---|
| **OW-1** | 3×3 tiles (23 km): cols 3–5, rows 3–5, holding the camp and Crossing Day; World Partition; drive from camp to the crossing and back; save/load | 3–4 weeks |
| **OW-2** | Daily loop: booking board, morning/afternoon drives, free midday, night at camp; fuel and fatigue; **the full walkable lodge** (doc 14 §9) | 3–4 weeks |
| **OW-3** | Living world: territories, the event scheduler, off-screen animal simulation, rival guides on the radio | 4–6 weeks |
| **OW-4** | Full 9×9 map, migration over the season, more crossing sites, side work (ranger calls, research, photo jobs) | 6+ weeks |
| **OW-5** | Career grades, exams, salary raises, seasons as Data Layers | ongoing |

Crossing Day stays the first thing built (doc 05). It's the quality bar, and the open world reuses everything in it:
the vehicle, the guests, the sighting scoring, the radio and the dialogue table.

## 8. Decided (Shiv)

- **The camp is on the river:** Ridge Camp sits on the north bank of the big river in cell (5,3), ~13 km east-north-east
  of the Crossing Day tile, with the reserve across the water. The phase-1 3×3 block is therefore **cols 3–5, rows
  3–5** (it holds both the camp and the Crossing Day tile).
- **No fast travel.** Every trip is driven.
- **A game hour lasts 10 real minutes** (6× real time; setting `RealMinutesPerGameDay` = 240). Doc 12 §3 lists what
  this means in real time and distance.
