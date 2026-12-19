# Recordings

- `test_run.mp4` (24 s, 1086×864): a screen recording of the one-command sandbox test, `bash mara/tools/test_all.sh`,
  running in a terminal at its real speed and ending in `ALL CHECKS PASSED`. It shows the **sandbox test** (Python
  tests, test-vector freshness, C++/Python parity, Unreal files compiled against the stub engine), **not the game
  running in Unreal**. `test_run.log` is the same output as text.
- Re-record any time: `python3 mara/tools/record_test_run.py` (needs ffmpeg and Pillow). The commit it tested is in
  the video's title bar.

- `demo_drive.mp4` (45 s, 1280×720): **placeholder models running on the real sim.** A stand-in for the Unreal build,
  made without a GPU: a morning drive on day 2 (15 Aug, seed 154) from Ridge Camp, across the Talek drift, past the
  Three Brothers, to a river-crossing gathering. Terrain and rivers are the real Mara heightmap; the sun, every animal
  group, its members and their Full/Mid LOD, and the crossing event come from the MARA Python models. Only the shapes
  are placeholders. How it's made and how to open the interactive version: `mara/tools/demo/README.md`.

- `prep_test_zebra.png`: **the one-click Blender prep on a test animal** (real Blender 5.3.1 in the sandbox). Left: a
  stand-in "generated" zebra (149k tris, overlapping parts, light painted into its colours). Right: the 20k-tri game
  mesh the script made, with the painted light removed (0.35 → 0.003). Below: the three Unreal maps it writes.
  How it works: `mara/tools/blender/README.md`.
- `rig_test_zebra.png`: **the one-click rig on the same test animal** (real Blender 5.3.1 in the sandbox). The
  horse-type family skeleton (48 bones, in red) fitted inside the see-through game mesh: side view (top left), front
  view (top right), and below with one hind leg bent 35° and the neck lowered. The skinned mesh follows the bones.
  How it works: `mara/tools/blender/README.md`.
