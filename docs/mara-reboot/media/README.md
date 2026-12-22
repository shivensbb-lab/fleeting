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

- `concept_aerial.jpg`, `concept_deck.jpg`, `concept_night.jpg` (1600×900): **concept blockouts of Ridge Camp on
  the river** (real Blender 5.3.1, Cycles on the CPU, in the sandbox). The camp from the air at golden hour, the
  view from the deck at sunset, and the lantern-lit boardwalk at night, on Crossing Day with the real sun position.
  They show layout and mood only. The riverbank is procedural and the animals are grey boxes, and Unreal's lighting,
  ray tracing and DLSS are not judged here. What they show and how to remake them: doc 17.
- `animal_scale_sheet.svg` / `.jpg`: **all 36 species to scale** next to a 1.8 m person and the guide vehicle,
  drawn from `DT_SpeciesBehaviour.csv` by `mara/sim/scale_sheet.py` (doc 17 §4).
- `kifaru-lx-hero.jpg`, `-side`, `-rear`, `-cab`, `-rows`, `-driver` (1280×720): **the Kifaru LX, version 3**, built by
  code with `mara/tools/blender/build_kifaru.py` and rendered in Cycles. A real model, not yet textured for Unreal. The
  sky and ground are Poly Haven's *Rolling Hills* and *Red Laterite Soil Stones* (CC0), a backdrop only. What's left: doc 13 §3.
