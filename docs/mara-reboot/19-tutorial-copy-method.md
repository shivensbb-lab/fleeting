# 19. The tutorial-copy method: ultra-realistic MARA from two reference tutorials

Shiv sent two videos (2026-12-21) as the model for how MARA reaches photoreal:

- **youtu.be/Udahf4a0UwQ**: Claude copies a long Blender forest tutorial step by step and gets a photoreal Cycles
  render.
- **youtu.be/yRNXk6fORFM**: the same forest and a car are moved into a UE5 C++ game that runs at 60 fps.

This doc turns their steps into MARA's steps. It sits on top of the rules already in place: hardware ray tracing and
DLSS (doc 06), Cycles for every Blender render and ultra-realistic models (doc 17 §8), the `game-visuals` skill at the
core of anything visual, and the sandbox-first test rule (`CLAUDE.md`). Everything here is free. Nothing is bought,
no account is made for Shiv, and licences are his to accept.

> **What Claude could and couldn't see.** The cloud session can't watch YouTube, so this plan is built from Shiv's
> summary of the two videos. On the PC day, Claude reads both full transcripts and pulls reference frames (from the
> videos Shiv opens and pauses, or YouTube's own transcript panel), then checks this doc against them and fixes any
> step that differs. Frames from those videos are for side-by-side comparison only; none go into the game.

## 1. Pick the two tutorials to copy 1:1

The method works because the reference is long and exact: every step has a frame to match. We copy two:

| | What we need | How we pick |
|---|---|---|
| **A. Blender** | A long (1 h+) photoreal **savanna, grassland or dry-bush** landscape tutorial in Cycles: terrain, grass and tree scatter, rocks, HDRI or sky, camera. | Free to watch, uses free assets (or ones we can swap for CC0), Blender 4.2+, shows its node trees on screen. |
| **B. Unreal** | A UE5 **open-world vehicle** tutorial: landscape, Chaos Vehicle, foliage, a drivable car at 60 fps. | Uses the **Vehicle Template** and C++ (or can be followed in C++), UE 5.4+, shows its settings on screen. |

**Shiv's part:** Claude proposes 2–3 candidates for each on the PC day (it can search there and read transcripts),
with a one-line reason each. Shiv picks one A and one B. Until then, the forest video above is A and the UE5 port
video is B.

Claude then plans from the **full transcript plus one reference frame per step**, saved locally in
`mara/reference/tutorials/<A|B>/` (git-ignored: they're the creator's frames, not ours).

## 2. Where the assets come from

- **Organic assets (grass, bushes, trees, rocks, ground):** free community packs. In order of preference:
  1. **Poly Haven** (CC0): HDRIs, ground and rock scans, some plants.
  2. **ambientCG** (CC0): ground, bark and rock materials.
  3. **Quixel Megascans on Fab**, only items marked **free**, and only after Shiv has read and accepted Fab's licence
     himself. Their licence allows use in Unreal projects; Claude checks the exact terms on the PC before any import.
  4. Free creator packs whose licence is CC0 or CC-BY (credit kept in `mara/data/reference_credits.csv`).
  Grasses and trees that only exist in East Africa (red oat grass, whistling thorn, balanites, desert date, croton
  thickets) are built by Claude in Blender from reference photos (doc 18), using the free scanned bark and leaf
  textures above.
- **Animals:** Shiv's rules stay (no famous animal names, nothing paid without his yes). Prefer free **CC0 or CC-BY
  scanned or sculpted models** where a good one exists (check Poly Haven, Sketchfab's CC0/CC-BY filter, Smithsonian
  Open Access 3D). The fallback is TRELLIS on the PC, then Hunyuan3D, and every animal is finished by the doc 17 §8
  pipeline (multires detail, markings, groom, LODs) before Shiv approves its Cycles turntable.
- **Claude does the rest in code:** terrain, river banks, scatter, tracks, lighting, camera, vehicle rig, Unreal
  setup.

## 3. Blender: build the scene in the tutorial's order

Each step is a Python script under `mara/tools/blender/scene/` (one file per step, re-runnable, seeded), run by
Claude on the PC through Blender's command line.

1. **Terrain and river banks.** Import the mara_full DEM tile around the hero cell (the same heights as Unreal,
   `mara/terrain/`), add the Mara's cut banks, sand bars and the crossing ramps with displacement from CC0 ground
   scans. Real scale: 1 Blender unit = 1 m.
2. **HDRI and sky at the real sun angle.** The sun direction comes from `world_sim.sun_position(day, hour)` (the same
   function the game uses), so a "7:10 am, 15 August" still has the sun where the game will have it. Nishita sky or a
   matching CC0 HDRI from Poly Haven for the sky dome, plus a sun lamp for sharp shadows.
3. **Our own scatter script** in place of a paid scatter add-on. It places grass, bushes, trees, rocks and termite
   mounds from density maps (slope, distance to river, distance to tracks, a noise mask), writes every instance's
   transform to a JSON file, and is seeded so it gives the same result every run. The same density rules later drive
   Unreal's PCG graph, so both engines agree.
4. **Dirt tracks cut in.** The routes from `DT_MapRoutes.csv` (doc 12 §5.1) plus the guide tracks become flattened,
   compacted strips with tyre ruts, a grass ridge in the middle and darker damp patches; the scatter script keeps
   plants off them.
5. **Rocks and termite mounds.** Kopje boulders and the tall, ochre mounds of the Mara, from CC0 rock scans and a
   scripted mound mesh with displacement.

**After every step: a small Cycles test.** Claude renders a low-sample preview (about 640×360, 32–64 samples,
denoised) from the same camera as the tutorial's matching frame, puts the two side by side, and writes what's off
(colour, density, scale, light). It fixes that before the next step. These loops run in **sub-agents** so the main
session keeps the plan and the history. A step isn't done until its preview holds up next to the reference.

## 4. The vehicle rig, in code

The Kifaru LX (fictional, doc 07) is rigged by a script, and its **bone names match the UE5 Vehicle Template's
skeleton**, so Chaos Vehicle's wheel setup and the template's animation work unchanged. Claude reads the exact bone
names from the template project on the PC (the skeleton asset) and doesn't guess them. The rig gets: root, chassis,
four wheel bones at the hub centres, suspension travel matching `MaraVehicle`'s settings, and the steering bones
for the front wheels.

## 5. Stills: preview, fix list, then the full renders

1. A **preview pass** of every planned shot (low samples).
2. A **fix list** from comparing each preview with its reference frame and with doc 18's stock photos.
3. The **full stills** only after the list is cleared: Cycles on the RTX 5070 Ti with **OptiX** (doc 10 §1),
   **Persistent Data** on (Render Properties → Performance → Final Render), so the scene stays in memory between
   frames, 128–512 samples plus the denoiser.

## 6. Unreal: set up like tutorial B

- **Install:** Epic Games Launcher → Unreal Engine (doc 10 §1). Shiv does the Windows admin prompt and the Epic
  sign-in himself.
- **Project:** a **Vehicle Template** project in **C++** to read the template's skeleton, physics asset and wheel
  setup, while `MaraGame` (doc 10 §3) stays the real project. Game logic goes in C++ (`MaraCore`), not Blueprints;
  Blueprints only for asset wiring.
- **Python Remote Execution** on (Project Settings → Plugins → Python → *Enable Remote Execution*), so Claude can
  drive the editor from scripts.
- **"Use Less CPU when in Background" off** (Editor Preferences → General → Performance), so the editor keeps running
  at full speed while Claude works in another window.

## 7. Move the Blender scene into Unreal

- **Export every plant mesh plus the instance transforms** from the scatter JSON. Unreal's script places them as
  instanced foliage or PCG points, scaling positions **×100** (Blender metres to Unreal centimetres; the meshes
  themselves are exported in metres with FBX scale fixed to match).
- **The same sky:** the same sun direction from `world_sim.sun_position`, applied through `mara_sky_rig.py`, so the
  game's frame and the Cycles frame can be compared directly.
- **Ray tracing and DLSS stay on** (doc 06): Lumen with hardware ray tracing (checked with the RHI, the settings and
  a GPU capture, not only a checkbox), DLSS with Ray Reconstruction.

## 8. Driving that doesn't break

- **Box collision for the ground** under the tracks. The Nanite fallback mesh is coarser than the rendered ground,
  and wheels drop through ruts if the collision comes from it, so tracks get simple box or heightfield collision.
- **A lower centre of mass** on the Kifaru LX so it doesn't roll on banks (set in `MaraVehicle`'s physics, checked
  on the steepest crossing ramp).
- **Auto-reset**: if the vehicle is upside down or stuck for a few seconds, it resets to the last safe spot on the
  track (in the game this becomes the "stuck" radio line and a tow, doc 07).
- **Autopilot test drives**: a C++ test driver follows each route in `DT_MapRoutes.csv` at speed and logs every crash
  or stop with its cause (fell through, rolled, stuck, hit a tree), position and speed. Claude fixes the causes and
  re-runs until a full loop is clean.

## 9. Make the world look endless

- **Dense edge plants along the tracks** (taller grass, bushes) so the view along a track looks full even where the
  scatter thins out further away.
- **A far tree band** on the horizon: low-cost tree cards in a ring, so the plain ends in a line of trees, not a cut.
- **A dark ground plane plus fog under the horizon**, so no gap or void shows below the landscape's edge.

## 10. Ship it the real way

- **Package and test the real EXE** (Development, then Shipping), not only Play-In-Editor. Check the fps with DLSS on
  as in doc 10 §7.
- **Mark Python-added level packages dirty before saving**: actors added by a Python script aren't always flagged as
  changed, so the script marks the level's package dirty and then saves, or the work is lost.

## 11. Polish order

1. **Demo-mode recording**: a fixed camera route and time of day, recorded the same way every time, so changes can be
   compared shot for shot.
2. Then **sound** (doc 07's soundscape), **light** (the `game-visuals` checks) and **depth of field** last.

## 12. What this changes, and what it doesn't

- **Same rules:** no real camp or car brands, no famous animal names, no paid image APIs, no YouTube rips in the game,
  no Muapi cloud route, and no `game-loop`, `prototype-fast` or `game-jam` skills. MARA's design stays Shiv's: the
  tutorials set the **method and the quality bar**, not the content.
- **New:** the step-by-step copy of a reference tutorial with a Cycles check per step, the scatter script shared by
  Blender and PCG, the vehicle rig with template bone names, and the driving checks in §8.
- **PC steps** are in doc 10 §1 (*Copy the two reference tutorials*) and §3 (*Vehicle Template and editor settings*).
