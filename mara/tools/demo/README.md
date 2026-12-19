# Placeholder demo: the sim, drawn with simple shapes

A **stand-in for the Unreal build**, for seeing the game's systems move before the real models are in. It runs in any
browser (phones too) with three.js, so it works where Unreal can't, like the cloud sandbox.

| Piece | What it is |
|---|---|
| `make_demo_data.py` | Runs the real models for one morning and writes `demo_data.js`. Nothing is made up for the demo: terrain = `mara_full_height_r16.png` (Copernicus DEM, 69 m/px, height ×2 on screen), rivers = `mara_full_river_splines.json`, sun = `world_sim.sun_position`, animal groups = `territory_sim.territory_state` and `group_size`, the crossing = `territory_sim.events_for_day` + `effects_sim` (herd sizes as in `MaraWildlifeSpawner`: GroupSizeMin × (1 + AttractWeight)), members = `spawn_sim.member_offsets`, LOD = `spawn_sim.assign_lods` stepped minute by minute with its hysteresis. |
| `index.html` | The viewer. Play/pause, scrub the clock, cameras *Follow*, *Crossing*, *Map*; drag to orbit, pinch or wheel to zoom. Round shapes = Full LOD (under 300 m, nearest 60), diamonds = Mid LOD (under 2 km), pins = groups the sim has placed but the spawner hasn't spawned. Shapes are drawn 3× real size. Trees are a hashed scatter standing in for the PCG graph (not from the sim). |
| `record_demo.js` | Renders `index.html?record=1` frame by frame in headless Chromium (software WebGL) and encodes `docs/mara-reboot/media/demo_drive.mp4` with ffmpeg (45 s, 30 fps, ~5 min). |

The scenario: seed 154, day 2 (15 Aug), rank 1, HomeConservancy + TalekCentral open. The sim rolls a
RiverCrossingGathering at 07:10 in cell (3,4); like the event handler (`MaraWildlifeSubsystem.h`), the demo snaps it
to the nearest main-river point. The Kifaru LX leaves Ridge Camp at 06:50, fords the Talek at the drift below camp
(camp is on the north bank, the crossing to the south), stops 70 m from the Three Brothers when the route passes them,
and parks 250 m from the crossing at 07:50. Driving speed and the route are demo choices, not the game's.

```
python3 mara/tools/demo/make_demo_data.py     # after any change to the models or tables (test_all.sh checks it)
node mara/tools/demo/record_demo.js           # re-record the video (needs Playwright's Chromium and ffmpeg)
```

Open `index.html` from a local web server (`python3 -m http.server` in this folder) or straight from disk; it loads
three.js r128 from cdnjs. Game time runs at 2.2 game minutes per second here; the real game runs 1 game minute per
10 s (doc 07).
