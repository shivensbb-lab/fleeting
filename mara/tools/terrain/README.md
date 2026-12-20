# Mara terrain pipeline

`build_mara_terrain.py` turns real elevation data for the Maasai Mara into files Unreal can import directly.
It ran in the cloud session. Unreal has not been opened with these files yet, so treat the import numbers as a
first pass to check in the editor.

## What's already built (in `mara/terrain/`)

| File | What it is |
|---|---|
| `mara_home_slice_height_r16.png` | **Hero area**: 7.8 × 7.8 km at 2017 × 2017 (3.87 m/px). Covers the Mara River crossing stretch and the Talek confluence, at about 35.009–35.081°E, 1.424–1.496°S. |
| `mara_home_slice_rivers_mask.png` | River mask for the hero area, drawn from smoothed centrelines (Mara ≈ 33 m wide, Talek ≈ 29 m). Gullies are faint. |
| `mara_home_slice_river_splines.json` | 6 river centrelines in Landscape-local cm, with width and catchment, for Water-plugin river splines |
| `mara_home_slice_slope_mask.png` | Slope 0–35°. Use it for rock/erosion layers and for PCG exclusion. |
| `mara_full_height_r16.png` | **Whole reserve and Mara Triangle blockout**: 69.8 × 69.8 km at 1009² (69 m/px). Use it for distant terrain and the world map. |
| `mara_home_slice_river_maps.png` | **River flow, depth and foam** for the hero area (`bake_river_maps.py`, below). RGBA, linear: R/G flow (128 = still, ±3 m/s), B depth (0–4 m), A foam |
| `mara_home_slice_river_maps.json` | Its encoding, per-river hydraulics (Mara: 2.2 m deep at bankfull, median 1.3 m/s) and per-spline-point velocity and depth for the Water plugin |
| `mara_full_*` | The same masks and splines for the full area (42 river splines). River maps: JSON only (69 m/px is too coarse for a river texture) |
| `*_preview.png` | Hillshade previews with rivers, for people to look at |
| `*_unreal_import.json` | Exact Landscape import numbers for each heightmap |

To regenerate at full resolution (for example the whole reserve at 4033², about 17 m/px):

```bash
pip install -r requirements.txt
python build_mara_terrain.py --out out --size 4033 --slice-center 35.045 -1.46 --slice-km 8 --slice-size 2017
```

On first run it downloads 4 tiles (about 145 MB) from the public `copernicus-dem-30m` AWS bucket. No account is needed.

## Import into Unreal (UE 5.4+)

1. Landscape mode → **Manage → New → Import from File**, then pick `mara_home_slice_height_r16.png`.
2. Copy the values from `mara_home_slice_unreal_import.json`:
   - **Scale**: X = Y = **386.845**, Z = **20.48**
   - **Resolution**: 2017 × 2017 (the PNG's own size; let Unreal suggest components, e.g. 63 quads × 2 sections × 16×16 components)
   - **Location**: 0, 0, 0. The heightmap's mid-grey sits at Z = 0, which is **1,525 m above sea level** in the real world.
3. Full map: scale X = Y = **6928.571**, Z = **170.838**. Its mid-grey is 1,814 m. For the two to line up, offset the hero
   landscape by the difference between their `utm_origin_top_left_m` values (in cm) and by (1525.2 − 1813.7) m in Z.
4. Rivers: run `unreal/Scripts/mara_import_rivers.py` (Water plugin on, Landscape created with Edit Layers). It makes
   one **Water Body River** per entry in `*_river_splines.json` and places its spline points from `points_cm`
   (X east, Y south, local to the Landscape actor), with width from `width_m`. Pass
   `maps_json=".../mara_home_slice_river_maps.json"` to also set per-point depth and velocity. The script has not been
   run in Unreal yet, so check the first river by eye.
5. Paint layers: drive the auto-material with `rivers_mask` (riverine forest/mud) and `slope_mask` (rock, erosion).
   PCG graphs can sample the same textures.

## Open-world grid (doc 11)

`--world-tiles` builds the whole map as a 9 × 9 grid of 2017 px tiles at 3.868 m/px (7.8 km each, the same as the
hero tile, which is cell `3,4`). Tiles are placed exactly in UTM and cropped on the source pixel grid, and all of
them share one height encoding (1350–2280 m). Neighbouring edges are therefore identical, and Unreal can import
`mara_world_x*_y*_height_r16.png` as **one** tiled Landscape. Their river splines are already in that Landscape's
local space: run `mara_import_rivers.build(..., clear=False)` for each tile after the first.

```bash
python build_mara_terrain.py --out ./out --world-tiles 3,2 4,2 5,2 3,3 4,3 5,3 3,4 4,4 5,4   # 3x3 phase 1 (camp + Crossing Day)
python build_mara_terrain.py --out ./out --world-tiles all                                    # all 81 (~160 MB)
```

Rivers that cross a tile edge are split into one spline per tile.

## Known limits (read before sculpting)

- **It's a surface model, not bare earth.** Copernicus GLO-30 includes tree canopy and buildings. The riverine forest
  along the Mara shows up as a raised band a few metres high beside the channel. Flatten it in Gaea or with Unreal's
  smooth/flatten tools, then put the trees back as real foliage.
- **30 m source data.** It gives the real shape of the land (the Oloololo/Siria escarpment, the Mara and Talek valleys,
  the lugga network), but not crossing banks, termite mounds or croton thickets. Add those with Gaea erosion and by hand.
  The hero tile is upsampled to 3.87 m/px.
- **Rivers are traced from the terrain** (D8 flow accumulation on a 90 m grid covering the Mau headwaters), not from a
  surveyed map. The trace finds the Talek joining the Mara at about 35.064°E, 1.434°S, and the Sand River joining near the
  Tanzanian border at about 35.016°E, 1.553°S, which agrees with published maps. Meander detail is approximate. Check the
  splines against satellite imagery before final sculpting.
- The reserve boundary, roads, camps and named crossing points are **not** included. OSM data (ODbL) can add them later;
  the OpenStreetMap Overpass API was unreachable from the cloud session.

## Licence

The elevation data is Copernicus GLO-30. Keep this attribution with the files and in the game's credits:

> Contains modified Copernicus DEM data (GLO-30). Produced using Copernicus WorldDEM-30 © DLR e.V. 2010-2014 and
> © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved.

GLO-30 is distributed free of charge for public use. I could not open the licence PDF from the cloud session, so
**confirm that the terms allow commercial redistribution before a commercial release**. They can be found on ESA's
Copernicus DEM page and the AWS open-data registry entry. Shipping derived terrain (not the raw tiles) is the usual
case, but check it.

## River maps: flow, depth and foam (`bake_river_maps.py`)

Shiv pointed at **Waterways** (github.com/Arnklit/Waterways) for rivers. Checked 2026-12-19: it's an add-on for
**Godot 3**, not Unreal (MIT, v0.2.1, last change August 2022), so it can't run in MARA. Its good idea carries over:
bake flow and foam maps from the river's curve, so water runs faster mid-channel and on steep stretches and foams at
the banks. Unreal's Water plugin stays the base (river splines, carving, buoyancy, ray-traced reflections). It
gives each river one speed per spline point, so this script bakes the rest from the same splines:

```
python mara/tools/terrain/bake_river_maps.py mara/terrain/mara_home_slice
```

- **Depth:** 0.27 × width^0.6 at bankfull, as a parabolic channel. Mara 33 m wide → 2.2 m.
- **Speed:** Manning's equation from the bed slope fitted over ±1 km, capped at 2.4 m/s mean because 30 m DEM steps
  fake drops. It's 1.25 × (1 − u⁴) of the mean across the channel, where u is the distance from the centre over the
  half width. Mara: median 1.3 m/s.
- **Foam:**
  - at the banks of fast water;
  - on riffles, where the bed slope is above 0.4% (full at 1.2%);
  - where rivers meet.
  About 11% of the hero-area river foams.
- **Seasons:** the bake is bankfull. At runtime, scale depth by the weather sim's river stage and speed by
  stage^(2/3) instead of re-baking.

In Unreal:
- **Texture import:** compression *Masks*, sRGB off, same UVs as the Landscape (one pixel per vertex).
- **River material:** pan two normal-map samples along the flow vector, half a cycle apart, and blend them (the
  standard flow-map trick, the same one Waterways uses). Fade foam in from A and murk from B; the Mara is brown and
  silty, so keep it fairly opaque.
- **Gameplay** reads the same map: crossing depth and current for the vehicle, wildebeest and crocs.
- **Check:** per the `game-visuals` rule, compare the same crossing, time of day and seed before and after. Check that
  reflections are ray-traced (hardware RT on) and not screen-space: pan the camera and watch that bank reflections
  don't vanish at the screen edge.

Tests: `test_bake_river_maps.py`, run by `test_all.sh` step 1. It covers:
- flow follows the river and is fastest mid-channel;
- dry outside the banks;
- steeper means faster and foamier;
- realistic Mara speed;
- confluence foam;
- encode/decode round trip;
- the real hero slice bakes.

