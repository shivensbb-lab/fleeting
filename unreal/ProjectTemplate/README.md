# Unreal project starter files

**`unreal/Make-MaraGame.bat` does all of this by itself** (`unreal/make_project.py`; doc 10 step 3). This page is for doing
it by hand.

Copy these into the root of the Unreal project once it exists (for example `MaraGame/`, in its own repo; this
web-app repo is not the place for gigabytes of `.uasset`s):

| File | Why |
|---|---|
| `.gitignore` | Keeps Binaries/Intermediate/Saved/DerivedDataCache out of git |
| `Config/DefaultEngine.ini` | Ray tracing (Lumen HWRT), Nanite, VSM, DX12 and TSR fallback; see docs/mara-reboot/06 |
| `.gitattributes` | Sends `.uasset`/`.umap`/`.blend`/textures through Git LFS and marks binary assets *lockable*, so two people can't edit one map at once |

Then copy these from this repo into the new project:

- `unreal/Source/MaraCore/Public/MaraDataRows.h` goes into `Source/MaraCore/Public/` (the DataTable row structs)
- `mara/data/*.csv`: import each one as a DataTable with the matching row struct (`DT_Fauna` uses `FMaraFaunaRow`, and so on)
- `unreal/Scripts/*.py` goes into `Content/Python/` (the sky rig and river import)
- `mara/terrain/*`: heightmaps and masks for the Landscape (see `mara/tools/terrain/README.md`)
