# One-click animal prep and rig (free route: Blender only)

Shiv's call (2026-12-19): **free tools only, all in Blender** (already on his PC). This folder turns a generated
(TRELLIS, or Hunyuan3D as fallback) or sculpted high-poly animal into an Unreal-ready game mesh with one command. The quality gates come from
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
- **`--forward` was silently ignored until 2026-12-19** (fixed): the glTF importer leaves objects in quaternion
  rotation mode, where setting `rotation_euler` does nothing. The script now rotates the mesh data. `check_prep.sh`
  now asserts the stand-in comes out long along Y with its head at -Y, and the rig gates below catch a sideways mesh.

## Rig: the family skeleton (`rig_animal.py`)

```
blender -b -P mara/tools/blender/rig_animal.py -- --mesh Prepped/Zebra/SM_Zebra.fbx --species PlainsZebra ^
    --out Rigged/Zebra
```

The species picks its family from `rig_families.json` (doc 13 §8). For example, zebra, wildebeest, topi,
hartebeest and eland share `horse_type`, so they share one skeleton and one set of clips. Steps:

1. **Template.** Add the family's Rigify metarig (horse, cat, wolf, bird or basic quadruped; Rigify ships with
   Blender) and turn it to face -Y like the mesh.
2. **Fit.** Scale to the mesh's length and height and sit it on the ground. Move each leg onto the matching foot.
   Centre every leg joint below the belly in the mesh's leg at that height. Move any joint still outside the skin
   back inside: centre-line joints go to the middle, left/right joints just inside and on their own side.
3. **Game skeleton.** A copy of the fitted metarig with face, mane and feather detail bones removed (`strip_bones`;
   for example, horse 70 → 48 bones, cat → 95, wolf → 109, bird → 56). Every bone deforms, the template's names are
   kept, and the armature is named `Armature` so Unreal doesn't add an extra root bone.
4. **Skin.** Automatic weights (bone heat), at most 4 bones per vertex, normalised.
5. **Export.** `SK_<Name>.fbx` (deform bones only, no leaf bones) and `<Name>_rig.blend`, which keeps the full
   metarig: generate a Rigify control rig from it to animate in Blender. Also writes `rig_report.json`.

Gates, which must all pass:
- mesh faces -Y;
- ≥ 90% of bone midpoints inside the body;
- the legs are found and fitted;
- every vertex is weighted, with ≤ 4 influences;
- bending a hind leg 35° moves the hoof (> 5% of height) and not the head (< 1%);
- the FBX re-imports as one armature + one skinned mesh;
- bone names match the template.

Test zebra: 48 bones, 96% inside, the bent leg moves the hoof 0.26 m and the head 0 m, in 1.3 s. The lion, hyena and
secretarybird templates also pass on that mesh. The baboon template (basic quadruped) correctly fails the "inside"
gate on a zebra body.

**Check every real species by eye** in Blender: knees, hocks and shoulders where the real joints are. If you move
joints, re-run with `--metarig-blend <Name>_rig.blend` to keep them. In Unreal, import the first species of a family
as a Skeletal Mesh. For the others, pick that Skeleton asset so they share clips.

## More quality from free tools (after the script)

1. **Fix the colour in Blender Texture Paint** where the generator smeared (eyes, hooves, mane).
2. **Detail in Unreal, not the texture:** a tiling hide/fur micro-normal per family on top of the baked normal.
   It keeps animals sharp at close range without 8K maps.
3. **Fur and manes:** Blender hair curves → Alembic → Unreal Groom (strands near camera, cards at distance).
4. **Hero joints:** after `rig_animal.py`, paint weights by hand where the auto weights pinch (shoulders, hocks,
   neck base) and add corrective shape keys if a pose still collapses.

## Tests

- `test_texture_ops.py` (plain numpy, runs anywhere): de-light removes painted light and keeps stripes, leaves
  clean maps alone, divides out AO, respects strength; ORM, DirectX normal and dilation.
- `test_rig_families.py` (plain Python): every species in `DT_SpeciesVisuals` is in exactly one rig family, the
  metarigs are real Rigify ones, and one-off families hold one species.
- `test_realism_checks.py` (plain numpy): the realism-loop helpers in `realism_checks.py` (doc 19 §3b): clipped
  pixels, moving regions on quarter-res frames (render noise ignored), the two-critic pass rule, weakest part first.
- `check_prep.sh` (real Blender): builds a stand-in zebra (overlapping parts, painted light) with
  `make_test_animal.py`, runs the prep, rigs the result with `rig_animal.py` and checks both reports.
- `mara/tools/test_all.sh` step 6 runs all of them. On Shiv's PC set
  `MARA_BLENDER="C:/Program Files/Blender Foundation/Blender 4.x/blender.exe"` (his version) to include the Blender run.

## Concept blockouts (`concept_ridge_camp.py`)

Not part of the animal pipeline. It renders Ridge Camp on the river from simple shapes, for layout and mood:
the camp from the air, the deck at sunset and the boardwalk at night, on Crossing Day with the real sun position.

```
blender -b --factory-startup -P mara/tools/blender/concept_ridge_camp.py -- OUT_DIR [--samples 48] [--res 1600x900] [--shots aerial,deck,night]
```

It takes about 6 minutes for all three on 4 CPU cores. What the renders are and aren't: `docs/mara-reboot/17-concept-art.md`.

## The elephant's own rig

`rig_animal.py --species Elephant` uses `rig_elephant.py` instead of the general fit, with `animal_parts.py` finding the
trunk, tail, ears and tusks on the mesh. `check_elephant.sh BLENDER WORK_DIR` tests it on two stand-ins from
`make_test_elephant.py` (trunk hanging, trunk tip curled) and checks that an animal with no trunk is refused. Joint
heights are typical elephant proportions: check the knees, wrists and shoulders by eye on the real model.

## The Kifaru LX

`build_kifaru.py -- --out DIR [--render]` builds MARA's safari 4x4 from code: `KifaruLX.blend`, `SM_KifaruLX.fbx` and a
report with pass/fail gates. Dimensions and seat positions are constants at the top of the file; the cabin is in
`kifaru_interior.py` and the outside fittings in `kifaru_exterior.py`. Run `python fetch_lookdev.py` once for the
photographed sky and ground in the pictures (free, CC0); without it the pictures use a plain stage. Add `--gpu` to render on an NVIDIA card. `check_kifaru.sh`
runs it and re-imports the FBX to check the moving parts and their pivots.
