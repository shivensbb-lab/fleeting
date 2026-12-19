# One-click animal prep (free route: Blender only)

Shiv's call (2026-12-19): **free tools only, all in Blender** (already on his PC). This folder turns a generated
(Hunyuan3D) or sculpted high-poly animal into an Unreal-ready game mesh with one command. The quality gates come from
the game-dev skills (`create-game-assets` 3D pipeline, `game-visuals`, `performance-optimization`).

```
blender -b -P mara/tools/blender/prep_animal.py -- --in Zebra_sculpt.glb --out Prepped/Zebra --name Zebra ^
    --height-m 1.45 --forward +x --tris 45000 --tex 4096
```

(`^` continues the line in Windows cmd; use `\` in Git Bash.) Inputs: `.glb .gltf .fbx .obj .ply`. Needs Blender
4.2 or newer; tested on 5.3.1.

## What it does

| Step | How | Why |
|---|---|---|
| Clean | merge doubles, drop loose verts, fix normals | generator meshes come dirty |
| Scale + face | real height in metres (`--height-m`), turn to face Blender −Y, origin on the ground | imports into Unreal facing +Y at true size |
| Game mesh | watertight voxel shell, then QuadriFlow quads **if the shape survives**, else decimate + re-pair into quads | budget 30–80k tris per hero animal |
| UVs | Smart UV Project on a smoothed copy, islands evened to one texel density, tight concave packing | fewer seams, less wasted texture |
| Bake | Cycles, from the high-poly: colour (no lighting), tangent normal, world normal, AO. Ray distance set from the measured gap between the meshes | detail lives in the maps, not the polygons |
| **De-light** | fits brightness against surface direction (per pattern class, so stripes aren't mistaken for light) and divides the painted light out; AO cavities too (`texture_ops.py`) | generators paint light into the colour; Lumen would light it twice. This is the biggest free texture fix |
| Unreal maps | `T_<Name>_BaseColor` (sRGB), `T_<Name>_Normal` (**DirectX**, green already flipped), `T_<Name>_ORM` (R = AO, G = roughness, B = metallic; sRGB off) | the material wires up directly |
| Export | `SM_<Name>.fbx`, plus `<Name>_prep.blend` for touch-ups | |
| Check | reads the FBX back and writes `prep_report.json` | exit code 1 if any gate fails |

## Gates (all must pass)

- `tris_in_budget`: 60% of `--tris` up to `--max-tris` (80k).
- `shape_kept`: two-way gap to the high-poly is at most 0.3% of height (99th percentile) and 1% (99.9th). This
  catches collapsed legs, tails and ears.
- `manifold`, `uv_coverage_ok` (≥ 45%), `texel_density_ok` (≥ `--min-texel`, default 512 px/m).
- `lighting_removed`: painted light left ≤ 0.05.
- `baked_texels`, `fbx_reimports` (one mesh, same triangles, has UVs), `height_ok` (within 2%).

## What we found testing it (Blender 5.3.1)

- **QuadriFlow is unreliable on animals.** It refused many clean, manifold shells with "needs to be manifold".
  When it did run, it starved thin parts: legs got 2% of the faces for 15% of the surface, and came out as twisted
  ribbons. The script measures every QuadriFlow result and only keeps one that holds the shape. On the test animal
  none did, so it used decimate + quads (shape error 1 mm).
- Hero species still deserve a **hand retopo pass** on the legs and shoulders (clean loops for skinning) in Blender.
  The script's mesh is the starting point and the stand-in until then.
- De-light caveat: many antelopes really are darker on the back (countershading). Compare with photos and lower
  `--delight-strength` for those species.

## More quality from free tools (after the script)

1. **Fix the colour in Blender Texture Paint** where the generator smeared (eyes, hooves, mane).
2. **Detail in Unreal, not the texture:** a tiling hide/fur micro-normal per family on top of the baked normal.
   It keeps animals sharp at close range without 8K maps.
3. **Fur and manes:** Blender hair curves → Alembic → Unreal Groom (strands near camera, cards at distance).
4. **Rig next:** Rigify with the shared family skeletons (doc 13 §8). Rigging isn't part of this script.

## Tests

- `test_texture_ops.py` (plain numpy, runs anywhere): de-light removes painted light and keeps stripes, leaves
  clean maps alone, divides out AO, respects strength; ORM, DirectX normal and dilation.
- `check_prep.sh` (real Blender): builds a stand-in zebra (overlapping parts, painted light) with
  `make_test_animal.py`, runs the prep and checks the report.
- `mara/tools/test_all.sh` step 6 runs both. On Shiv's PC set
  `MARA_BLENDER="C:/Program Files/Blender Foundation/Blender 4.x/blender.exe"` (his version) to include the Blender run.
