# 10: Day-one checklist (back at the PC)

Shiv's PC: RTX 5070 Ti, Ryzen 7 7800X3D, 1440p 240 Hz. Do these in order; times are rough. Each step ends with a
**✔ check** so you know it worked before moving on. Nothing here needs buying.

## Before you start (5 min)

- [ ] Free disk: **≥ 250 GB on an SSD** (engine ~60 GB, VS ~30 GB, project and caches grow fast).
- [ ] Note which **Unreal version** you'll use, and use only that one from now on (the DLSS plugin must match it).

## 1. Install (≈ 1.5–2 h, mostly downloads)

- [ ] **NVIDIA driver**: update via the NVIDIA App. ✔ check: driver date is current.
- [ ] **Epic Games Launcher → Unreal Engine 5.x**. In *Options*, tick "Editor symbols for debugging" (helps with crashes).
- [ ] **Visual Studio 2022 Community** with the *Game development with C++* workload (plus the Windows SDK it suggests).
  ✔ check: VS opens; `Tools → Get Tools and Features` shows the workload.
- [ ] **Git + Git LFS** (`git lfs install`). ✔ check: `git lfs version` prints a version.
- [ ] **Python 3.11+** (for the repo's tests and terrain tools). ✔ check: `python --version`.
- [ ] **Blender**: Shiv has the newest (assumed 5.3.x, the same as the sandbox tests; the scripts need 4.2+). ✔ check:
  `Help → About` shows the version; tell Claude if it isn't 5.3.x. Then set `MARA_BLENDER` to blender.exe's path so
  `test_all.sh` runs the Blender checks too.
- [ ] **Hunyuan3D 2.1 in your ComfyUI** (Tencent's, not Microsoft's: Microsoft's is TRELLIS; doc 13 §14).
  1. **Licence:** fine in the UAE; not covered in the EU/UK/South Korea; a separate licence above 1M monthly users.
  2. **Custom node:** in ComfyUI Manager, install **ComfyUI-Hunyuan3d-2-1** by visualbruno, the one Tencent's own
     README lists (github.com/visualbruno/ComfyUI-Hunyuan3d-2-1). Not kijai's Hunyuan3DWrapper, which is for the older
     2.0.
  3. **Models:** only from tencent/Hunyuan3D-2.1 on Hugging Face. The node's README says which files go where.
  4. **VRAM on the 5070 Ti (16 GB):** shape needs ~10 GB (fits). Tencent's texture step needs ~21 GB. Try it once with
     low-VRAM/offload on and the smaller view and texture sizes. If it runs out of memory, use shape only and colour in
     Blender (projection paint from reference photos).
  5. The texture step needs a compiled rasterizer: use the prebuilt wheel matching your ComfyUI's Python, Torch and
     CUDA if the node offers one.
  ✔ check: a wildebeest from a reference photo you may use, opened in Blender, then run through
  `mara/tools/blender/prep_animal.py` (report says `"passed": true`). No accounts needed.
- [ ] **Optional, motion from video: MoCapAnything V2** (MIT, code and weights released; doc 13 §13). Turns a video
  plus our rig into skeleton animation (BVH) for four-legged animals and birds.
  - Install only from the repo its CVPR 2026 project page links (animotionlab.github.io/MoCapAnything), in its own
    Python environment.
  - **Check first:** the linked GitHub currently shows a different owner name; Claude verifies it before you install.
  ✔ check: the zebra walk from a clip you're allowed to use comes out as a BVH that plays on the zebra-family rig
  in Blender.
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

## 3. Make the Unreal project (30 min)

- [ ] Launcher → New project → **Games → Blank → C++**, name `MaraGame`, **outside** the `fleeting` folder (it gets
  its own repo; see `unreal/ProjectTemplate/README.md`). Starter content off, ray tracing on.
- [ ] Copy in `unreal/ProjectTemplate/` (`.gitignore`, `.gitattributes`, `Config/DefaultEngine.ini`).
- [ ] `git init` in `MaraGame`, `git lfs install`, first commit.
  ✔ check: the editor opens; *Project Settings → Rendering* shows **Hardware Ray Tracing** on and **Lumen**.

## 4. Add MaraCore and compile (30–60 min)

Follow `unreal/Source/MaraCore/README.md`, steps 1–5 (copy the folder, add the module to `.uproject` and the two
`Target.cs` files, regenerate project files, build *Development Editor*).

- [ ] ✔ check: the build succeeds and the editor opens.
- [ ] **If it doesn't compile:** it has never been through Unreal's build tool, so small fixes are expected. Copy the
  **first** error from the Output window into a local Claude Code session in the project folder; it can fix it in
  place.

## 5. Plugins (15 min)

- [ ] *Edit → Plugins*: enable **Water, Chaos Vehicles, PCG, Mass Entity/Mass Gameplay, StateTree, Python Editor Script
  Plugin**, then restart.
- [ ] **DLSS**: follow doc 06 §3. Download it **yourself** from NVIDIA, read its licence, and copy it into
  `MaraGame/Plugins/`. ✔ check: *Project Settings → Plugins → NVIDIA DLSS* exists.

## 6. Data and terrain (45 min)

- [ ] Import every `mara/data/*.csv` as a DataTable with its row struct (`DT_Fauna` → `FMaraFaunaRow`, etc.).
  Set them in *Project Settings → Game → MARA*. ✔ check: no import warnings about unknown columns.
  (That includes `DT_Career`, `DT_Areas`, `DT_Territories`, `DT_WorldEvents`, `DT_EventEffects` and `DT_SpeciesVisuals`; the open-world grid origin can wait until the tiled Landscape exists,
  doc 12 §7.)
- [ ] **Landscape → Import from file**: `mara/terrain/mara_home_slice_height_r16.png` (2017², 16-bit) with the scale in
  `mara/terrain/mara_home_slice_unreal_import.json` (XY 386.845, Z 20.48). ✔ check: the Talek joins the Mara at the north-east;
  the east rise is visible.
- [ ] Copy `unreal/Scripts/*.py` to `Content/Python/` and run `mara_import_rivers.py` (*Tools → Execute Python
  Script*). It has never been run, so check the result: ✔ the river splines sit in the valley lines. If they're
  offset, tell Claude the offset; the fix is in the script's coordinate conversion.
- [ ] Run `mara_sky_rig.py` for the August sky.

## 7. First look and performance (30 min)

- [ ] Drop a player start at the east rise lookout, press Play.
- [ ] Console: `stat fps`, `stat unit`, then turn on DLSS Quality + Ray Reconstruction + Frame Gen (doc 06 §4b).
  ✔ check: write down **base fps (Frame Gen off)** and **output fps**. The target is a base ≥ 60 at 1440p.
- [ ] Screenshot it (the empty map is fine).

## 8. Report back (5 min)

Send Claude:
1. The engine version you installed.
2. Whether MaraCore compiled (plus the first error if not).
3. The fps numbers from step 7.
4. The screenshot.
5. Whether you want to buy the herd pack next (doc 09: verify first).

That's enough to start the 6-week slice plan in doc 05: week 1 is the ground and the drive.

## If you only have one hour

Do steps **1 (start the downloads) → 2 → 3**, and leave the downloads running. Everything else can wait.
