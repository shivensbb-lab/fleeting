# 21. The build's opening: staged milestones, Unreal 5.9 and animation (Dec 22, 2026)

Shiv sent a fifth video (youtu.be/q7wakk1XapE) on Dec 21 and asked that it be used "in the beginning", for
animations and Unreal 5.9. Its transcript was read with vidIQ on Dec 22. It is a 24-hour challenge in which two AI
coding agents each build a small open-world driving game in Unreal Engine 5.9 with Blender, Mixamo animations and
AI 3D, image and sound generators. This doc turns what worked (and what went wrong) into the opening steps of the
Mara build. It runs before doc 05's week-by-week order and wraps it in stage gates. Everything here is free; the
video's paid tools are swapped in section 6.

## 1. Engine version: Unreal Engine 5.9
- Use **UE 5.9** (released Dec 10, 2026, per Epic's release post and forum thread) and only 5.9 from now on.
  This answers doc 10's "note which Unreal version" line.
- Plugins must match it exactly. Before installing, check that NVIDIA's DLSS plugin (doc 06) has a 5.9 build. If it
  doesn't yet, build without DLSS until it does, and keep hardware ray tracing on.
- What 5.9 adds that the Mara can use (per Epic's 5.9 post; features marked experimental may change or break):
  - **Unreal MCP (experimental):** launches with the editor and keeps an agent session connected across editor
    restarts, with viewport screenshots and toolsets for building, profiling and play testing. Use it, or the
    remote Python route in doc 20 section 4, so Claude can run and look at the real game.
  - **Wider Python API:** now covers animation, Sequencer, PCG, Niagara, materials, physics, audio and UI, so more of
    the setup can be scripted and re-run (doc 20's session-init script is the first of these).
  - **Guided Animation / GaiA (experimental):** AI-assisted animation in Sequencer from a text prompt, a drawn
    spline or key poses, then refined by hand. First generator: NVIDIA Kimodo. Use it for people (guide, rangers,
    guests) in cutscenes. Check the generator's licence before shipping anything made with it.
  - **MetaHuman markerless motion capture (free on Fab):** video mocap for human bodies, better on plain backgrounds.
    Shiv can film himself doing guide moves (pointing, lifting binoculars, opening the roof hatch).
  - **Dynamic Wind (experimental):** foliage that reacts to wind drag and push volumes on the GPU, sized for open
    worlds. A strong fit for red oat grass and acacias, and for grass flattening behind the vehicle.
  - **Retain Polygons on skeletal mesh import:** keeps quads from Blender, which helps when fixing animal skin weights.
  - **Gaussian splats (experimental):** not needed now; noted for real-photo captures later.


### 1b. Moving Shiv's PC from 5.8 to 5.9 (added Dec 23)
On Dec 22 the session on Shiv's PC found no 5.9 installed, so it set up a MaraGame project on **5.8** in
`Documents\Unreal Projects\MaraGame`, next to the `fleeting` folder. It has since put lion and giraffe work in that
project's `SourceArt`. The same day the Mara session added `unreal/Make-MaraGame.bat`, which makes a 5.9 project in
that same place. Three things in `make_project.py` matter here:
- It picks the **newest Unreal 5 installed**, so with only 5.8 installed it would make another 5.8 project.
- It writes the engine version into the `.uproject` once and **never changes it on a refresh**.
- It **won't write into a folder it didn't make** (no `.made_by_mara` file), so today it would stop at the 5.8 project.
  That protects the PC session's work.

Steps, in order:
1. **Install 5.9:** Epic Games Launcher, Unreal Engine, Library, the + next to Engine Versions, pick 5.9. Keep 5.8
   for now. ✔ check: the Library shows 5.9 next to 5.8.
2. **Visual Studio Community 2026** (free) with *Game development with C++* and *Desktop development with C++*, and
   Windows SDK 10.0.26100 (doc 10). On 18.10 or newer also add the **MSVC v14.50** toolset under Individual
   components: Epic says 5.9 doesn't support 14.51. ✔ check: VS opens and shows the workloads.
3. **Keep the 5.8 project:** rename `MaraGame` to `MaraGame-58`. Nothing is deleted.
4. **Make the 5.9 project:** double-click `fleeting\unreal\Make-MaraGame.bat`. ✔ check: it prints
   "Unreal Engine 5.9", builds with no errors, and the editor opens the test map with the Kifaru.
5. **Bring the work across:** copy `MaraGame-58\SourceArt` (the Blender files and pictures) into the new
   `MaraGame\SourceArt`, and re-import from there. Anything made inside Unreal 5.8 can be moved with Unreal's
   Migrate, since 5.9 opens 5.8 assets (not the other way round).
6. **Only once 5.9 works:** delete `MaraGame-58` and remove 5.8 in the Launcher if the disk space is wanted.

This is the script's first run in real Unreal (it was only tested against a stand-in), so the first errors, if any,
come from step 4. The DLSS check in section 1 still applies.

## 2. Build in stages, with a play test after each
The video's builds that went best were built in small stages, each played before the next. The Mara does the same.
Shiv reviews each stage on his PC before the next one starts. A stage passes only if it plays without errors in the
log, runs smoothly at 1440p on the RTX 5070 Ti, and doc 19/20's look checks pass for its showcase shot.

| Stage | What it holds | Play test |
|---|---|---|
| 1. Drive and one animal | A small test map. The Kifaru LX drivable with its rig, wheels and camera. One rigged animal (the test zebra first) with idle, walk and trot. The guide getting in and out, seated, using binoculars. | Drive, stop by the zebra, watch it react, get out and back in. Record 60 s. |
| 2. One area of the Mara | Doc 05 weeks 1-2: the hero tile on real terrain, tracks, scatter, sky and day-night, Dynamic Wind on grass. | Drive the tile at dawn, noon and dusk. Postcard shot passes the critics. |
| 3. One playable loop | Doc 05 weeks 3-5: Crossing Day as one drive: find animals, position well, follow park rules, guests react, end-of-drive review. | Play one full drive start to finish. |
| 4. Polish | Doc 05 week 6, then the next area. | 3-minute capture for feedback. |

## 3. People animations: free first
- **Mixamo (free with an Adobe account, royalty-free for games):** guide, rangers and guests: idle, walk, talk,
  point, sit, climb. Retarget to the project's human skeleton with Unreal's IK Retargeter.
- **Check the weak spots early (stage 1):** in the video, getting in and out of the vehicle and hand poses looked
  worst. Make the get-in/get-out and seated hand-on-wheel animations, plus binocular hold, in stage 1 and judge
  them up close before anything else is built around them.
- Gaps that Mixamo doesn't cover: MetaHuman markerless mocap from Shiv's own clips, then GaiA for cutscene moves.

## 4. Animals stay on our Blender pipeline
Mixamo, MetaHuman mocap and GaiA are built for human bodies. Animal meshes, shared skeletons, rigs and motion still
come from the Blender Python pipeline (docs 13, 17, 20): TRELLIS or Hunyuan3D, UniRig, `mara_rig_check.py`, then
MoCapAnything V2 on stock footage first (doc 20 section 6). Stage 1 uses the existing test zebra so animal work and
engine work can be checked together on day one.

## 5. Game-ready models from the start
The video stressed that heavy models made the builds lag. So every model enters Unreal game-ready:
- low/mid-poly game mesh plus LODs (the high-detail sculpt is baked into normal maps, not shipped);
- herds use the mid-mesh with baked vertex animation at distance (doc 09's AnimToTexture plan), full skeletal actors
  only near the camera;
- texture sizes set before import; Nanite on static scenery and foliage, not on animals (skinned Nanite is not
  production-ready);
- check frame time with Unreal's profiler (stat unit, Unreal Insights) at each stage gate, not at the end.

## 6. Paid tools in the video, and the free swap
| In the video | Free swap for the Mara |
|---|---|
| Higgsfield / Tripo (AI 3D models) | TRELLIS or Hunyuan3D, already chosen (doc 13) |
| Seedream (AI images, concept art) | Blender renders of our own scenes; free image tools only with Shiv's yes for anything paid |
| Mirelo (AI sound effects) | Freesound (keep only CC0 or CC-BY, credit each; skip "non-commercial" sounds) and the free Sonniss GDC bundles (royalty-free) |
| Paid subscriptions of any kind | None. Anything else that costs money is flagged with a free swap first |

## 7. How the build brief is written
- One agent in the video made a poor build because its brief carried limits nobody meant. Write each stage's brief
  with the goal, the bar and the play test, and only real limits: Shiv's standing rules (free tools, every animal its
  own model, ultra realistic, local-only video generation) and this stage's scope.
- The other agent generated hundreds of models and spent heavily. Cap asset generation per stage: stage 1 is one
  vehicle, one animal and the guide; new models wait for the stage that needs them.

Sources: Epic's Unreal Engine 5.9 release post and the 5.9 release forum thread (Dec 10, 2026); the video's
transcript (read with vidIQ, Dec 22).
