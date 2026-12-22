# 19. The tutorial-copy method: ultra-realistic MARA from reference tutorials

Shiv sent these videos (2026-12-21) as the model for how MARA reaches photoreal. The third is the **main step
list**; the first two support it, and the fourth sets how every step is judged (§3b, the realism loop):

- **youtu.be/OCg2_6XpITg (main)**: the full Blender landscape workflow the first video copied: terrain, ground
  material, an asset library, layered scatter, masks, lighting, tracks, props, a vehicle and the camera. §3 follows it
  step by step, adapted to the Mara.
- **youtu.be/Udahf4a0UwQ (support)**: Claude copies that Blender tutorial 1:1 and gets a photoreal Cycles render. It
  gives us the *method*: one step at a time, each checked against the tutorial's frame.
- **youtu.be/yRNXk6fORFM (support)**: the same forest and car moved into a UE5 C++ game at 60 fps. It gives us the
  Unreal half (§6–§10).

This doc turns their steps into MARA's steps. It sits on top of the rules already in place: hardware ray tracing and
DLSS (doc 06), Cycles for every Blender render and ultra-realistic models (doc 17 §8), the `game-visuals` skill at the
core of anything visual, and the sandbox-first test rule (`CLAUDE.md`). Everything here is free: where the tutorial
uses a paid add-on, a free tool takes its place (table in §3). Nothing is bought, no account is made for Shiv, and
licences are his to accept.

> **What Claude could and couldn't see.** The cloud session can't watch YouTube, so this plan is built from Shiv's
> summary of the videos. On the PC day, Claude reads the full transcripts and pulls reference frames (from the
> videos Shiv opens and pauses, or YouTube's own transcript panel), then checks this doc against them and fixes any
> step that differs. Frames from those videos are for side-by-side comparison only; none go into the game.

## 1. The references we copy 1:1

The method works because the reference is long and exact: every step has a frame to match.

| | Reference | Used for |
|---|---|---|
| **A. Blender (main)** | youtu.be/OCg2_6XpITg | The step list in §3, frame by frame. |
| **A′. Blender, copied** | youtu.be/Udahf4a0UwQ | How Claude copies A: the per-step Cycles check, the fix loop. |
| **B. Unreal** | youtu.be/yRNXk6fORFM | The move to UE5 C++: §6–§10. |
| **C. Realism loop** | youtu.be/Gh84DAzNap0 | How each step and shot is judged and fixed: §3b. |

Shiv calls A final, so there's no tutorial hunt. If a savanna-specific detail is missing from A (red oat grass in
wind, acacia canopies), Claude may suggest one short extra reference for that detail only, and Shiv decides.

Claude plans from the **full transcript plus one reference frame per step**, saved locally in
`mara/reference/tutorials/<A|A2|B|C>/` (git-ignored: they're the creator's frames, not ours).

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
- **Animals:** Shiv's rules stay (no famous animal names, nothing paid without his yes). **TRELLIS makes every
  species** (Shiv, 2026-12-22; doc 13 §0), with Hunyuan3D only if TRELLIS won't run. Free CC0/CC-BY scans are shape
  references, not the model. Every animal is finished by the doc 17 §8 pipeline (multires detail, markings, groom,
  LODs) before Shiv approves its Cycles turntable.
- **Hard-edged assets** (Kifaru LX, tents, camp buildings): **built by code in Blender** (doc 13 §0).
- **Claude does the rest in code:** terrain, river banks, scatter, tracks, lighting, camera, vehicle rig, Unreal
  setup.

## 3. Blender: the main step list (tutorial A, adapted to the Mara)

Each step is a Python script under `mara/tools/blender/scene/` (one file per step, re-runnable, seeded), run by
Claude on the PC through Blender's command line. Real scale: 1 Blender unit = 1 m.

**Free swaps for the tutorial's paid add-ons**

| Tutorial uses | MARA uses (free) |
|---|---|
| Quad Remesher | Blender's built-in **Remesh** modifier, or **Instant Meshes** (free, open source) |
| Geo-Scatter | **Our own scatter**: Geometry Nodes, driven by a Python script that also writes the instance list |
| Bool Tool | **Bool Tool** is free (Blender's own extension), or a plain Boolean modifier |

1. **Terrain.** As in A: a subdivided disc, remeshed, then a **Displace** modifier with a *Clouds* texture for gentle
   rolls, applied. *Mara:* the disc is cut from the mara_full DEM around the shot (the same heights as Unreal,
   `mara/terrain/`), so the big shape is real; Clouds only adds the small, soft rolls of the plains on top, at low
   strength. Cut banks, sand bars and crossing ramps on the Mara river are sculpted in by script where the shot needs
   them.
2. **Ground material.** Node Wrangler (built in) loads a CC0 ground scan's colour, normal and displacement maps
   (Poly Haven or ambientCG: dry red-brown soil, black cotton soil for the plains). Material displacement set to
   **Displacement and Bump**; a **Hue/Saturation** node warms it (saturation ~1.2); **roughness 1** for dry soil.
3. **Asset library.** All free assets (§2) go into a MARA library in Blender's **Asset Browser**, one catalogue each
   for trees, shrubs, grasses, rocks and debris, so the scatter and Claude's scripts pull from one place.
4. **Scatter, in layers.** Each layer is low density, aligned to the ground normal blended toward vertical (~0.85),
   random yaw, little tilt, scale variation, and a noise pattern so plants clump like real ones. Layers, in A's order,
   with Mara species:
   1. Big trees: **balanites** and **acacia** (umbrella thorn), sparse, mostly along drainage lines.
   2. Young trees in the gaps.
   3. Large shrubs: **croton** thickets and **whistling thorn**.
   4. Small shrubs, **placed by hand** (Claude places them by script at chosen spots, Shiv can move them).
   5. Ground plants: **red oat grass** as the main cover, with forbs.
   6. Debris lying flat: fallen branches, rocks, **dung** and the odd **bone**.
   Viewport shows placeholders (bounds or point clouds) for speed; renders use the full meshes. The scatter writes
   every instance's transform to a JSON file and is seeded so it gives the same result every run. The same rules
   later drive Unreal's PCG graph (§7), so both engines agree.
5. **Masks.** A **curve area** clears the camp and other open patches; a **weight-painted vertex group** (painted by
   script from the track and camp positions) fades the density toward tracks and the camp, so the plants thin out
   naturally instead of stopping at a hard edge.
6. **Light.** As in A:
   - An HDRI (CC0, Poly Haven, picked for an East African dry-season sky) **shifted down** so its ground half hides
     below the horizon. Gamma and Hue/Saturation nodes, strength ~2.25.
   - A **Light Path → Is Camera Ray** mix in the world shader, so the sky seen by the camera and the light it throws
     on the scene are tuned separately.
   - A **sun lamp matched to the HDRI**, with a warm tint. *Mara:* the sun's direction comes from
     `world_sim.sun_position(day, hour)` (the same function the game uses), and the HDRI is turned to match it, so a
     "7:10 am, 15 August" still has the sun where the game will have it.
   - **Filmic with the High Contrast look**, exposure raised. (Blender 4+ defaults to AgX; Filmic is still there. We
     follow A and compare both once.)
7. **Tracks.** A curve outlines each track. *Mara:* the curves come from `DT_MapRoutes.csv` (doc 12 §5.1) plus the
   guide tracks. The curve becomes a mesh, is extruded, then **Boolean intersected** with a copy of the terrain so
   the track hugs the ground. Two textures (dry soil and gravel, CC0) are mixed by a **vertex-painted colour
   attribute**: the wheel ruts are worn and bare, the middle keeps a ridge of grass.
8. **Props.** Simple props (signposts, the camp's boardwalk, a ranger post's railings, firewood) from planes with
   **Bevel** and **Array** modifiers, **Smart UV Project**, CC0 wood and metal materials. Ridge Camp's tents and
   buildings follow doc 14.
9. **Vehicle.** The Kifaru LX (fictional, doc 07), body and wheels as separate parts. As in A, it faces **−Y** in
   Blender (the FBX export sets the axes so it faces forward in Unreal). It **follows the track curve**, with ground
   sensors keeping each wheel on the surface; steering and wheel spin are **baked**; **motion blur** on for renders.
   We use **our own rig** (§4), with bones matching the UE5 Vehicle Template, not the tutorial's add-on rig.
10. **Camera.** Parented to the vehicle for drive shots (the guest's view from the raised seats, and the chase view);
    a **fisheye** lens for action shots, normal lenses (35–85 mm) for stills next to the doc 18 references.

**After every step: a small Cycles test.** Claude renders a low-sample preview (about 640×360, 32–64 samples,
denoised) from the same camera as the tutorial's matching frame, puts the two side by side, and writes what's off
(colour, density, scale, light). It fixes that before the next step. These loops run in **sub-agents** so the main
session keeps the plan and the history. A step isn't done until its preview holds up next to the reference.

## 3b. The realism loop (video 4)

Shiv's fourth video (**youtu.be/Gh84DAzNap0**) compares two ways of pushing a render: 100 rounds of "make it more
realistic", which stalls and flips settings back and forth, against **one** round that first sets a quality bar, uses
critics and researches when stuck, which comes out far better. We copy the *method*. The video's results used a
third-party skill pack reached through an MCP server; MARA doesn't add it or depend on it. The loop runs with Claude's
own sub-agents, the free tools in this doc and the helper `mara/tools/blender/realism_checks.py` (tested in
`test_all.sh`).

The loop wraps every step of §3 and every finished shot:

1. **Quality bar first.** Before building a scene, Claude writes down what *real* looks like for each part (grass,
   acacia, soil, river water, dust, sky, fur, eyes), from real Mara photos (doc 18), and scores each part out of 10
   against them. The **weakest part is fixed first** (`weakest_first`). The written bar is kept with the scene script
   so the next round starts from it, not from memory.
2. **Two fresh critics.** Two new sub-agents, who haven't seen the build, score every shot out of 10 beside its
   reference photos, and each says whether a stranger would call it CG. The target for a finished still is
   **8.5/10** (Shiv can raise it). A shot passes only when both critics reach the target and neither says CG
   (`shot_passes`).
3. **Stuck after one fix → research, then rebuild.** If a problem survives one fix, stop tweaking. Claude looks up how
   professional Blender artists build that thing, then rebuilds it that way. Examples:
   - **River water** is a solid surface with ripples at three sizes (big swells, mid ripples, fine chop), so the sun
     glitters on it. The Mara's brown, silty water also gets volume absorption for its colour.
   - **Rocks and kopje boulders** are built from flat-faced blocks that are chipped and eroded, not from deformed
     balls.
4. **Real atmosphere.** Mist and dust are **volumetric** (a volume that scatters light, with volume shadows on), never
   glowing "light-ray" cards. Each volume is shaped by **2–3 noise layers** that move with the wind: dawn mist lying
   over the Mara river, and dust behind herds and behind the Kifaru LX. Unreal gets the same with volumetric fog and
   local fog volumes, lit by Lumen.
5. **Watch the lights.** A light that's too bright turns haze into a flat colour wash. Volumes are checked at the
   shot's real exposure, and a washed-out sky is a light problem, not a fog problem.
6. **Speed, one setting at a time.** When a frame is slow, change **one** render setting per test and time it, so the
   cause is found rather than guessed. In the video, capping shadow memory took one frame from 361 s to 14.6 s, and
   turning off see-through (transparent) shadows where they weren't needed took another from 325 s to 4.2 s. For
   MARA's Cycles stills the usual suspects are transparent bounces on grass cards, volume step size, light-tree and
   caustics settings, and texture memory. Each change is logged with its before and after time.
7. **Stuck after a few rounds → start the shot again.** A shot that won't reach the target after about three rounds is
   rebuilt from scratch with a new camera, not patched further.
8. **Nothing stands still.** In every moving shot, compare the first and last frame. The aim is **12+ separately
   moving things**: grass in the wind, dust, herds, birds, clouds and their shadows, heat shimmer, the car, water.
   Motion is checked on **quarter-res** frames so render noise doesn't count (`moving_regions`).
9. **No blown-out whites.** **Zero clipped pixels** in close-ups (`clipped_fraction` must be 0): fur, eyes, white
   tents and the sky near the sun keep their detail.
10. **Sound effects can be made in code.** Wind, insects, footsteps and engine layers can be synthesised by script (free,
    no samples needed) to sit under the shots until recorded or CC0 sounds replace them. The audio-design skill
    reviews them.

## 4. The vehicle rig, in code

The Kifaru LX (fictional, doc 07) is modelled by code in Blender (doc 13 §0) and rigged by a script, and its **bone names match the UE5 Vehicle Template's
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
- **New:** tutorial A as the main Blender step list, copied step by step with a Cycles check per step, free swaps for
  its paid add-ons, the layered scatter shared by Blender and PCG, the vehicle rig with template bone names, and the driving checks in §8.
- **PC steps** are in doc 10 §1 (*Copy the two reference tutorials*) and §3 (*Vehicle Template and editor settings*).
