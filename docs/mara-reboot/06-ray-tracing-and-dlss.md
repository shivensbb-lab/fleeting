# 06: Ray tracing and DLSS

Shiv wants hardware ray tracing and DLSS. This doc covers the project settings, the plugin install on his
Windows PC, which GPUs get what, and a frame budget for a real-scale Mara with dense grass.

**Not verified here:** none of this has been run in Unreal (the cloud session can't). Console-variable names and
menu paths match UE 5.4–5.6 and the NVIDIA DLSS plugin as I know them, but they move between versions. Check each
one in the editor (or in the plugin's own PDF guide) the first time, and fix this doc if anything has been renamed.

## 1. What we turn on and why

| Feature | What it gives the Mara | Cost |
|---|---|---|
| **Lumen with hardware ray tracing (HWRT)** | Correct bounce light under acacias and in luggas, light leaking through grass, accurate sky light at dawn | The core cost; scales with how much geometry is in the ray-tracing scene |
| **Lumen Far Field** | GI and reflections on hills and tree lines 5–15 km away (the Mara is all horizon) | Moderate |
| **Lumen hit-lighting reflections** | Real reflections in the Mara River, waterholes, wet mud, vehicle paint and glass, and the guests' sunglasses in cinematics | High; Epic+ only |
| **Virtual Shadow Maps** (not RT shadows) | Sharp, stable shadows from millions of grass blades and leaves. VSM handles Nanite foliage far better than ray-traced shadows | Moderate |
| **DLSS Super Resolution** | Renders at about 50–67% resolution and upscales. This pays for the ray tracing | Negative (saves time) |
| **DLSS Ray Reconstruction** | Replaces Lumen's denoisers with an AI denoiser: less smearing on moving animals and grass at night | Small; RTX only |
| **DLSS Frame Generation** | Generates extra frames for smooth panning across herds (RTX 40 series and up; multi-frame on RTX 50) | Adds latency, so pair it with Reflex |
| **NVIDIA Reflex** | Cuts input latency; needed with Frame Generation | ~0 |

Ray-traced shadows are **off by design**. With dense masked or WPO foliage they cost a lot and still flicker. VSM plus
Lumen gives a better result here. Turn RT shadows on only for the hero vehicle and the lodge interior in cinematics if
the art direction needs it.

## 2. Project settings

The ready-made config is `unreal/ProjectTemplate/Config/DefaultEngine.ini`. Merge its sections into the new project's
`Config/DefaultEngine.ini` before first launch (shader compile happens once). The same settings in the editor:

1. **Project Settings → Platforms → Windows → Default RHI = DirectX 12.** Ray tracing and Nanite need DX12/SM6.
2. **Project Settings → Engine → Rendering:**
   - *Hardware Ray Tracing:* **Support Hardware Ray Tracing** ✔. *Support Compute Skin Cache* ✔ (required, so
     animals and guests appear in ray tracing).
   - *Global Illumination:* **Dynamic GI = Lumen**. *Reflections:* **Lumen**.
   - *Lumen:* **Use Hardware Ray Tracing when available** ✔, Ray Lighting Mode = **Hit Lighting for Reflections**
     (Epic scalability only, see §4).
   - *Shadows:* **Shadow Map Method = Virtual Shadow Maps**.
   - *Default Settings:* Anti-Aliasing = **TSR** (the fallback for non-NVIDIA GPUs; DLSS takes over when active).
   - *Mesh Distance Fields* ✔ (still used by Lumen's software path and by foliage/AO fallbacks).
3. Restart the editor and let shaders compile (expect 30–90 minutes the first time).

### Keeping grass out of the ray-tracing scene

This is the setting that matters most for a 1:1 Mara. Millions of grass instances in the ray-tracing acceleration
structure will sink any GPU.

- **Short grass (PCG / Landscape Grass):** turn off *Visible in Ray Tracing* on the grass components. Lumen still lights
  it through the surface cache and screen traces. It just doesn't occlude rays.
- **Tall grass, bushes, croton thickets within ~60 m:** keep them in ray tracing, but use the simplified ray-tracing
  proxy (Nanite fallback mesh at a low triangle %). Cull them by distance (`r.RayTracing.Culling` with a radius, see §4).
- **Trees (acacia, fig, sausage tree, euphorbia):** keep them in. Their shadows and GI are what make the reference
  photos look right.
- **Animals, vehicle, people:** in (skin cache), cut off at about 150 m.
- **World Position Offset (wind):** ray-traced WPO is expensive. Allow it only on trees within ~40 m
  (`r.RayTracing.Geometry.SupportsWPO` / per-component *Evaluate WPO in Ray Tracing*). Everything else ray-traces its
  rest pose; at those distances the difference isn't visible.

## 3. Install the NVIDIA DLSS plugin on Shiv's PC

1. Update the NVIDIA driver (GeForce/NVIDIA App → Drivers). DLSS 4 features need a recent driver.
2. Get the **NVIDIA DLSS plugin for Unreal Engine** that matches the engine version exactly (e.g. 5.5). It's free, from
   NVIDIA's developer site (*developer.nvidia.com → RTX → DLSS → Unreal Engine plugin*) or from Fab if it's listed for
   your engine version. Using the wrong engine version's plugin will fail to load.
3. Unzip it and copy the plugin folders (`DLSS`, `DLSSMoviePipelineSupport`, `StreamlineCore`, `StreamlineDLSSG`,
   `StreamlineReflex`, plus `NIS` if included) into **`<Project>/Plugins/`** rather than the engine folder, so the
   plugin is committed with the project and every machine gets it.
4. Open the project → **Edit → Plugins**, search "DLSS" and "Streamline", enable them all, and restart.
5. Check: **Project Settings → Plugins → NVIDIA DLSS** should exist. In the viewport's *Show* menu (or the Output Log)
   you should see DLSS as the upscaler when the console has `r.NGX.DLSS.Enable 1`.
6. The plugin ships with a PDF guide. Read the "Quick Start" page once; it lists the exact console variables for that
   version.

The plugin is free, but its licence terms (attribution, the "NVIDIA DLSS" logo in credits, the redistributable DLLs)
come with the download. Read them before shipping. Nothing has been downloaded or accepted on Shiv's behalf.

### Console variables we'll drive from the graphics menu

These are the names in recent plugin versions; confirm them against the plugin PDF.

| Setting | Variable | Values |
|---|---|---|
| DLSS on/off | `r.NGX.DLSS.Enable` | 0 / 1 |
| DLSS quality | set through the plugin's Blueprint library (*Set DLSS Mode*), which sets the screen percentage | DLAA, Quality (~67%), Balanced (~58%), Performance (50%), Ultra Performance (33%) |
| Ray Reconstruction | `r.NGX.DLSS.DenoiserMode` | 0 off / 1 DLSS-RR |
| Frame Generation | `r.Streamline.DLSSG.Enable` | 0 / 1 (RTX 40+); multi-frame count in newer versions |
| Reflex | `t.Streamline.Reflex.Enable` | 0 / 1 (forced on with Frame Generation) |

On non-NVIDIA GPUs the graphics menu hides these and offers **TSR** (built in). AMD FSR and Intel XeSS also have free
Unreal plugins and can be added later the same way.

## 4. GPU tiers and the frame budget

What each card gets. These are targets to profile against, not promises:

| Tier | Example GPUs | Lumen | Upscaler | Target |
|---|---|---|---|---|
| **Minimum** | GTX 1070 / RX 5700 / RTX 2060 | Software Lumen (no HWRT), Far Field off | TSR / DLSS Performance (2060) | 1080p, 30 fps, High-→Medium foliage density |
| **Recommended** | RTX 3070 / 4060 Ti | HWRT, surface-cache reflections | DLSS Quality → Balanced | 1440p, 60 fps |
| **High** | RTX 4070 Ti / 4080 | HWRT + Far Field, hit-lighting reflections | DLSS Quality + Ray Reconstruction + Frame Gen | 1440p–4K, 60 → 100+ fps |
| **Ultra / cinematic** | RTX 4090 / 5080 / 5090 | Everything, hit lighting, higher ray budgets | DLAA or Quality + RR + (multi-)Frame Gen | 4K, 60 → 120+ fps |

The game's systems (animals, herds, AI, vehicle physics) have to fit the **Minimum** tier's CPU budget, so the
simulation never depends on the GPU tier.

### Frame budget: Recommended tier, 1440p output, DLSS Balanced (~835p internal), 60 fps

The hardest shot for the budget is a golden-hour drive along the river: herds of about 2,000 wildebeest within
1.5 km, tall grass, riverine forest, water.

| Pass | GPU ms (16.6 total) | Notes |
|---|---|---|
| Nanite + base pass (terrain, grass, trees) | 4.0 | Grass is the biggest item: PCG density and cull distances are the knobs |
| Virtual Shadow Maps | 2.2 | Sun only; cache static pages; grass shadows cut off at ~40 m |
| Lumen HWRT GI | 3.0 | Grass excluded from RT; Far Field off at this tier |
| Lumen reflections (surface cache) | 1.2 | Hit lighting only at High+ |
| Water (river, single layer water) | 0.8 | |
| Sky atmosphere, clouds, volumetric fog | 1.2 | Dust/golden haze |
| Skeletal animals + VAT herds | 0.9 | ≤ 150 skeletal, rest VAT/impostor (GDD §2.4) |
| Translucency, Niagara (dust, insects) | 0.8 | |
| DLSS upscale + post | 1.3 | Upscale ~0.6 ms on a 3070-class card at this size |
| **Headroom** | **1.2** | Spikes from streaming, crossings |

At 4K/High (RTX 4080 class, DLSS Quality ≈ 1440p internal) the same table roughly scales ×1.8 before Frame
Generation. Frame Generation then doubles the displayed rate but not the input rate, so we balance for a real 60 and
let Frame Gen take it to 100–120.

### Scalability presets (DefaultScalability.ini later)

| Group | Medium | High | Epic |
|---|---|---|---|
| `r.Lumen.HardwareRayTracing` | 0 (software) | 1 | 1 |
| `r.LumenScene.FarField` | 0 | 0 | 1 |
| Lumen reflections lighting mode | surface cache | surface cache | hit lighting |
| RT culling radius (`r.RayTracing.Culling.Radius`) | n/a | 6,000 cm | 15,000 cm |
| Grass density (our PCG param) | 0.5 | 0.8 | 1.0 |
| Grass cull distance | 60 m | 90 m | 140 m |

## 4b. Shiv's PC: RTX 5070 Ti + Ryzen 7 7800X3D (the target dev machine)

This sits in the **High** tier: roughly RTX 4070 Ti Super to 4080 raster and RT performance, **16 GB VRAM**, and
Blackwell's **DLSS 4 Multi Frame Generation** (up to 4× displayed frames). The 7800X3D's large cache suits the CPU-heavy
parts of this game (Mass herds, StateTree AI, PCG at runtime), so the GPU is the limit, not the CPU.

**Target profile ("Mara Epic RT", the look we'll design around):**

| Setting | Value |
|---|---|
| Output | 4K (or 1440p ultrawide/high-refresh) |
| DLSS Super Resolution | **Performance** at 4K (1080p internal) or **Quality** at 1440p (~960p internal) |
| Ray Reconstruction | On |
| Lumen | Hardware RT + **Far Field** on; reflections with **hit lighting** |
| Shadows | Virtual Shadow Maps (no RT shadows) |
| Frame Generation | **Multi Frame Gen 3×** (4× on a 240 Hz+ monitor); Reflex on (forced) |
| Real (base) frame rate target | **60 fps** before Frame Gen, so input feels right and generated frames look clean |
| Displayed frame rate | ~170–230 fps with 3–4× MFG |
| Streaming pools | Texture pool 6 GB; Nanite streaming pool 1 GB (fits in 16 GB with headroom for RT structures) |

Frame Generation multiplies frames but **not responsiveness**, and its artefacts show more when the base rate is low.
So every budget below is for the **real** 60 fps, and Frame Gen is a bonus on top. Never tune the base rate down to 30
and rely on MFG.

### Frame budget: RTX 5070 Ti, 4K output, DLSS Performance (1080p internal), base 60 fps

Same benchmark shot: the river at golden hour, about 2,000 wildebeest within 1.5 km, tall grass, riverine forest.

| Pass | GPU ms (16.6 total) | Notes |
|---|---|---|
| Nanite + base pass (terrain, grass, trees) | 4.2 | Full grass density (1.0), 140 m grass cull |
| Virtual Shadow Maps | 2.2 | Sun; static page caching |
| Lumen HWRT GI + Far Field | 3.2 | Grass excluded from RT; tall grass and bushes within 60 m included |
| Lumen reflections (hit lighting) | 1.6 | River, mud, vehicle; this is the "wow" cost |
| Water | 0.8 | |
| Sky, clouds, volumetric fog | 1.2 | |
| Skeletal animals + VAT herds | 0.9 | |
| Translucency, Niagara | 0.7 | Dust, insects, splash at crossings |
| DLSS SR + Ray Reconstruction + post | 1.4 | RR replaces Lumen's denoisers, so part of its cost comes back from Lumen |
| Frame Generation (runs alongside) | ~0.8 extra | Optical-flow/AI pass per generated frame; counted outside the 60 fps base |
| **Headroom** | **0.4** | Tight: if the benchmark misses, drop Far Field first, then go to hit lighting off |

### Default for Shiv's monitor: 1440p at 240 Hz

| Profile | Base (real) fps | DLSS | Frame Gen | Displayed | Use |
|---|---|---|---|---|---|
| **Mara Epic RT (default)** | 60 | Quality (~960p internal) + Ray Reconstruction | **4×** | ~237 (capped by Reflex/G-Sync just under 240) | Driving, sightings, photo mode. Best image |
| **Mara Fast RT** | 80 | Balanced (~835p) + RR; Far Field off | **3×** | ~237 | If 4× shows artefacts on fast pans (herds stampeding, crossings), or for lower input lag |

- Turn on **G-Sync** (or G-Sync Compatible) in the NVIDIA Control Panel. With Reflex on, the frame rate caps itself
  just under 240 Hz so it never tears or jumps out of the G-Sync range.
- Leave **V-Sync** off in game and on in the NVIDIA Control Panel (the usual G-Sync setup).
- The 4K numbers above remain the "showcase" mode for trailers (Movie Render Queue renders offline anyway).

At 1440p DLSS Quality the internal resolution is a little lower than this (~960p), so the same settings leave ~2 ms
more headroom. That's the safer default for development, with 4K as the showcase mode.

What to watch on this card:
- **VRAM:** 16 GB is comfortable but not unlimited. Ray-tracing acceleration structures for a big foliage scene can
  take 1.5–3 GB. Keep an eye on `stat memory` / `rhi.DumpMemory` and the RT culling radius.
- **Shader compile time:** the 7800X3D has 8 cores, so the first ray-tracing shader compile will take a while.
  Leave it overnight the first time and keep the DDC (DerivedDataCache) on an SSD.

## 5. How we prove it

1. In the first week of the slice (05 §6), build the "river at golden hour" benchmark shot on the hero tile and save it
   as a Level Sequence camera flythrough.
2. Measure with `stat gpu`, `stat unit`, `ProfileGPU` and **Unreal Insights**, and **NVIDIA Nsight** for ray-tracing
   cost. Record numbers per tier in this doc.
3. Rule: anything that pushes the Recommended tier past 16.6 ms in that shot needs a cheaper version before it merges.

## 6. What we need from Shiv

- ~~Which GPU is in your PC?~~ Answered: **RTX 5070 Ti + Ryzen 7 7800X3D** (see §4b).
- ~~Monitor?~~ Answered: **1440p, 240 Hz**. Default is 1440p DLSS Quality + 4× Multi Frame Gen on a real 60 fps.
- Download the DLSS plugin for your exact Unreal version yourself (it involves accepting NVIDIA's licence). Use a
  plugin version with **DLSS 4 / Multi Frame Generation** support, or the 5070 Ti only gets 2× Frame Gen.
