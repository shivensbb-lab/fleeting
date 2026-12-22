# 10: Day-one checklist (back at the PC)

Shiv's PC: RTX 5070 Ti, Ryzen 7 7800X3D, 1440p 240 Hz. Do these in order; times are rough. Each step ends with a
**✔ check** so you know it worked before moving on. Nothing here needs buying.

## Before you start (5 min)

- [ ] Free disk: **≥ 250 GB on an SSD** (engine ~60 GB, VS ~30 GB, project and caches grow fast).
- [ ] Note which **Unreal version** you'll use, and use only that one from now on (the DLSS plugin must match it).

## 1. Install (≈ 1.5–2 h, mostly downloads)

- [ ] **NVIDIA driver**: update via the NVIDIA App. ✔ check: driver date is current.
- [ ] **Epic Games Launcher → Unreal Engine 5.9**. In *Options*, tick "Editor symbols for debugging" (helps with crashes).
- [ ] **Visual Studio Community** (free), which Unreal needs to compile the game code. For UE 5.9 Epic lists **VS 2026
  (18.0+)** or VS 2022 (17.14+); checked 2026-12-22 on Epic's Visual Studio setup page. In the installer tick *Game
  development with C++*, *Desktop development with C++* and *.NET desktop development*, with a Windows SDK 10.0.26100.
  - **On VS 2026 18.10 or newer**, also tick, under *Individual components*, the **MSVC v14.50** C++ x64/x86 toolset:
    Epic says 14.51 is not supported.
  ✔ check: VS opens; `Tools → Get Tools and Features` shows the workloads.
- [ ] **Git + Git LFS** (`git lfs install`). ✔ check: `git lfs version` prints a version.
- [ ] **Python 3.11+** (for the repo's tests and terrain tools). ✔ check: `python --version`.
- [ ] **Blender**: Shiv has the newest (assumed 5.3.x, the same as the sandbox tests; the scripts need 4.2+). ✔ check:
  `Help → About` shows the version; tell Claude if it isn't 5.3.x. Then set `MARA_BLENDER` to blender.exe's path so
  `test_all.sh` runs the Blender checks too.
- [ ] **TRELLIS, your model generator** (Microsoft's; you've already run it on this PC, so it works on the 5070 Ti;
  doc 13 §14).
  1. **Which one is it?** Tell Claude whether you have TRELLIS v1 or TRELLIS.2, and whether it runs inside
     ComfyUI (native TRELLIS.2 nodes or visualbruno's ComfyUI-Trellis2) or as Microsoft's own repo.
  2. **Run one animal** with the settings you used before.
  3. **Shape only for the game.** Don't use its textured-GLB export: that bakes with nvdiffrast, whose licence allows
     only non-commercial use. `prep_animal.py` bakes the maps in Blender instead.
  ✔ check: a wildebeest from a reference photo you may use, opened in Blender, run through
  `mara/tools/blender/prep_animal.py` (`"passed": true`), then `rig_animal.py` (`"passed": true`).
- [ ] **Only if that TRELLIS test fails: Hunyuan3D 2.1 in ComfyUI** (Tencent's).
  1. **Licence:** fine in the UAE; not covered in the EU/UK/South Korea; a separate licence above 1M monthly users.
  2. **Custom node:** in ComfyUI Manager, install **ComfyUI-Hunyuan3d-2-1** by visualbruno (not kijai's wrapper,
     which is for 2.0). Get models only from tencent/Hunyuan3D-2.1 on Hugging Face.
  3. **VRAM:** shape ~10 GB fits. The texture step needs ~21 GB, so use shape only and colour in Blender.
  ✔ check: same as above.
- [ ] **MoCapAnything V2, the animation generator** (MIT, free; doc 13 §15). It turns a video of a real animal plus
  our rig into animation (BVH) for four-legged animals and birds.
  - **Repo verified (2026-12-19):** github.com/animotionlab26/MocapAnything. The official project page links it,
    the MIT licence is in the name of Kehong Gong (the paper's first author), and the weights are
    huggingface.co/kehong/MoCapAnythingV2-weights (MIT). Install it in its own Python environment, with PyTorch 2.6 or
    newer (the repo tests 2.9.0): then its weight loading is safe by default.
  - **Swap one part before real use:** to cut the animal out of each frame it downloads **RMBG-1.4**, which BRIA
    licenses for non-commercial use only. Claude swaps it for **BiRefNet** (MIT) in your copy and checks a clip by
    eye. Don't use RMBG-1.4 for game animation. Truebones data is only for training, which we don't do.
  - Footage: only clips you shot, CC0/CC-BY, or licensed. No YouTube rips.
  - If it won't run: **Animal Animator** (free Blender add-on) for base walk/run cycles instead.
  ✔ check: a zebra walk from a clip you're allowed to use comes out as a BVH that plays on the zebra-family rig in
  Blender.
- [ ] **Cycles on the GPU, for every Blender render** (Shiv: Cycles and ultra-realistic models, doc 17 §8).
  In Blender, `Edit → Preferences → System → Cycles Render Devices → OptiX`, tick the RTX 5070 Ti. Every Blender
  render uses Cycles, and finished stills use 128–512 samples with the denoiser on.
  ✔ check: render the Ridge Camp concept (`concept_ridge_camp.py`, doc 17 §6) at 1600×900 with `--samples 256`. It
  should take minutes on the GPU, not the CPU's hour, and look clean.
- [ ] **Photoreal models, run by Claude** (doc 17 §8). **Animals:** every species from TRELLIS (doc 13 §0), then
  Claude drives Blender Python on this PC: clean-up to real measurements, scripted displacement, markings painted from your stock photos, scripted fur
  (Groom) and LODs. **Kifaru LX, tents and camp buildings:** built by code in Blender, not generated. Free CC0 maps come from Poly Haven and ambientCG. **Your part:** look at each species'
  Cycles turntable next to its reference photo, then approve it or say what's off.
  ✔ check: the zebra test animal (doc 18 §5) gets your yes.
- [ ] **Let Claude run the pipeline on your PC** (doc 13 §16).
  - Run Claude Code on the PC (Remote Control or a terminal in the `fleeting` folder). It drives Blender, ComfyUI,
    TRELLIS, MoCapAnything and Unreal from the command line, which is more reliable than computer use (screen
    clicking). Keep computer use as a last resort.
  - For live checks, add only the official MCP servers: Blender Lab's (Claude's Blender connector, Blender 5.1+ with
    its add-on) and Epic's Unreal MCP plugin (doc 01). Comfy-Org's comfy-mcp is optional.
  - Licences, sign-ups and purchases stay yours to accept.
  ✔ check: ask Claude to prep and rig one generated animal end to end; both reports say `"passed": true`.
- [ ] **Copy the reference tutorials** (doc 19). The main one is youtu.be/OCg2_6XpITg (the full Blender workflow);
  the other two support it. Claude reads the transcripts and builds the Blender scene in its order (terrain → ground
  material → asset library → layered scatter → masks → light → tracks → props → vehicle → camera), with a small
  Cycles test next to the tutorial's frame after every step. Free swaps for its paid add-ons: Remesh or Instant
  Meshes for Quad Remesher, our own scatter for Geo-Scatter, and the free Bool Tool. Assets: Poly Haven and ambientCG
  (CC0), and free Megascans on Fab only after **you** accept Fab's licence. Finished stills: OptiX plus **Persistent
  Data** on (Render Properties → Performance → Final Render).
  Every step and shot then goes through the **realism loop** (doc 19 §3b): a written quality bar, two fresh critic
  sub-agents scoring out of 10 (target 8.5, no "looks CG" vote), research and rebuild when a fix fails, zero clipped
  pixels in close-ups and 12+ moving things per moving shot.
  ✔ check: the terrain step's preview sits next to its reference frame and you agree it matches.
- [ ] **Doc 20 studio setup** (Toggle Studio methods, rewritten for the Mara; nothing extra to install). Make the
  `studio/` folder (BRIEF, BARS, SHOTS, ROUNDS, QUALITY, RESEARCH, DIRECTOR_NOTES), then prove the hardest still
  first: an elephant at 8–15 m in red oat grass at midday, with the Kifaru LX bonnet in frame. Score it with
  `mara_look_stats.py` against a real Mara photo plus doc 19's two critics (8.5 bar, doc 20 §5 caps).
  In Unreal, after step 5, run `unreal/Scripts/ue_mara_session_init.py` once per editor launch and read its report
  (never run yet: any `SKIPPED` line goes back to Claude). For animals: TRELLIS → UniRig (3 rigs) →
  `mara_rig_check.py` (take 90+) → MoCapAnything V2 (doc 20 §6). The move clips for mocap: real footage first, and
  where none exists, the matching prompt from `20-mocap-clip-prompts.md` in Open Generative on this PC (local Wan or
  MiniMax). Moving shots need 12+ moving things (doc 19 §3b; doc 20 §9 lists them).
  ✔ check: the hardest still and its numbers are in `studio/ROUNDS.md`.
- [ ] **The game-dev skills** (awesome-gamedev-agent-skills, free, Apache-2.0). In a terminal, with Claude Code
  installed (2.1.292 or later for the one-line form), run:

  ```bash
  claude plugin marketplace add gamedev-skills/awesome-gamedev-agent-skills
  claude plugin install unreal@awesome-gamedev-agent-skills
  claude plugin install disciplines@awesome-gamedev-agent-skills
  claude plugin install router@awesome-gamedev-agent-skills
  ```

  Use these plugin commands, **not** the README's `npx skills add ...`: that downloads and runs a separate npm tool,
  and installs all 82 skills (Godot, Unity, Roblox...), including `game-loop`, which edits on its own. Skip the
  `workflows` and `gamedev` (everything) bundles. Claude reviewed commit `47ad654` (2026-12-18). If `/plugin`
  shows a much newer version, ask Claude to re-check it for hooks or scripts before trusting it.
  The rule in `CLAUDE.md` then makes every Claude session use **everything the skills offer for all MARA work** and
  **run code in a sandbox first** (`test_all.sh`, then a real Unreal build). ✔ check: start Claude Code in the
  `fleeting` folder, run `/plugin` (you should see unreal, disciplines, router), then ask "what are the MARA rules?";
  it should name the skills, the sandbox-first rule and **`game-visuals` as the core skill for anything visual**
  (it comes with `disciplines`; nothing extra to install).

## 2. Get the repo and re-run the tests (10 min)

```bash
git clone https://github.com/shivensbb-lab/fleeting.git
cd fleeting
git checkout claude/maasai-mara-game-design-ugwqhm
pip install -r mara/tools/terrain/requirements.txt pytest
pytest mara            # ✔ expect all passed
```

The full sandbox check (Python, test vectors, C++ parity, stub-engine compile) is a bash script that needs `g++` and
`clang++`. The easiest way on Windows is WSL (Ubuntu): `sudo apt install g++ clang python3-pip`, install the same pip
packages, then `bash mara/tools/test_all.sh`. ✔ check: it ends with `ALL CHECKS PASSED`.

## 3. Make the Unreal project (one double-click, mostly waiting)

- [ ] In the `fleeting` folder, open `unreal` and double-click **`Make-MaraGame.bat`**. It makes `MaraGame` next to
  `fleeting`, builds the Kifaru with Blender, compiles the C++, and opens Unreal. Your `fleeting` folder isn't changed.
- [ ] When Unreal opens, the project sets itself up: all 21 data tables, the project settings, the Kifaru and a small
  test map with the August sky. ✔ check: `MaraGame/Saved/MaraSetup.txt` starts with "all done". Press Play and look
  around.
- [ ] **If the build fails:** send Claude `MaraGame/mara_build.log`. This code has never been through Unreal's own build
  tool, so a few small fixes are likely. After a fix, `git pull` and double-click the same file again.
- [ ] *Project Settings → Rendering* shows **Hardware Ray Tracing** on and **Lumen**.
- [ ] Also make a **Vehicle Template** project in C++ (Games → Vehicle → C++), named `VehicleRef`, only so Claude
  can read its skeleton bone names and wheel setup for the Kifaru LX rig (doc 19 §4). Nothing from it ships.
- [ ] Editor settings (doc 19 §6): *Editor Preferences → General → Performance*: turn **off** "Use Less CPU when in
  Background". *Project Settings → Plugins → Python*: tick **Enable Remote Execution**, so Claude can drive the editor.
- [ ] In `MaraGame`: `git init`, `git lfs install`, first commit.

Running the `.bat` again after a `git pull` refreshes the game code and data. It never touches your maps, assets, `Config`
or `MaraGame.uproject`.

## 4. By hand, only if step 3's file won't run

Follow `unreal/Source/MaraCore/README.md`, steps 1–5, and copy in `unreal/ProjectTemplate/`.

## 5. Plugins (15 min)

- [ ] *Edit → Plugins*: step 3 turned these on; check **Water, Chaos Vehicles, PCG, Mass Gameplay, StateTree, Python Editor
  Script Plugin**.
- [ ] **DLSS**: follow doc 06 §3. Download it **yourself** from NVIDIA, read its licence, and copy it into
  `MaraGame/Plugins/`. ✔ check: *Project Settings → Plugins → NVIDIA DLSS* exists.

## 6. Data and terrain (45 min)

- [x] The data tables: done by step 3. (The open-world grid origin waits for the tiled Landscape, doc 12 §7.)
- [ ] **Landscape → Import from file**: `mara/terrain/mara_home_slice_height_r16.png` (2017², 16-bit) with the scale in
  `mara/terrain/mara_home_slice_unreal_import.json` (XY 386.845, Z 20.48). ✔ check: the Talek joins the Mara at the north-east;
  the east rise is visible.
- [ ] Run `mara_import_rivers.py` from `Content/Python/` (*Tools → Execute Python
  Script*). It has never been run, so check the result: ✔ the river splines sit in the valley lines. If they're
  offset, tell Claude the offset; the fix is in the script's coordinate conversion.
- [ ] Run `mara_sky_rig.py` for the August sky.

## 7. First look and performance (30 min)

- [ ] Drop a player start at the east rise lookout, press Play.
- [ ] Console: `stat fps`, `stat unit`, then turn on DLSS Quality + Ray Reconstruction + Frame Gen (doc 06 §4b).
  ✔ check: write down **base fps (Frame Gen off)** and **output fps**. The target is a base ≥ 60 at 1440p.
- [ ] Screenshot it (the empty map is fine).
- [ ] Later, once the scene is in (doc 19 §8–10): run the **autopilot test drive** on every route and read its crash
  log, then **package the EXE** and check its fps too, not only Play-In-Editor.

## 8. Report back (5 min)

Send Claude:
1. The engine version you installed.
2. Whether MaraCore compiled (plus the first error if not).
3. The fps numbers from step 7.
4. The screenshot.
5. The first TRELLIS animal's Cycles turntable: approve it, or say what's off (doc 13 §0).

That's enough to start the 6-week slice plan in doc 05: week 1 is the ground and the drive.

## If you only have one hour

Do steps **1 (start the downloads) → 2 → 3**, and leave the downloads running. Everything else can wait.
