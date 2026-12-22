# 17: Concept art (blockouts)

First look at Ridge Camp on the river, and every animal to scale. These are **blockouts**: the layout, the scale, the
light direction and the mood. They are not final art and not a test of the game's lighting.

Everything here was made with free tools in the sandbox: Blender 5.3.1 (Cycles on the CPU) and a Python script for
the scale sheet. No paid image APIs, no downloads, and no one else's art.

## 1. Ridge Camp from the air, golden hour

![Ridge Camp from the air](media/concept_aerial.jpg)

17:36 on 14 August (Crossing Day), sun 16° up in the west-north-west. The camp sits on the north bank:
- 15 tents (Shiv, 2026-12-20): tents 1–6 to the west of the main area, 7–12 to the east;
- the two family tents (13–14) and the honeymoon tent (15) at the quiet end;
- the boardwalk runs along the bank between them (doc 14 §2).

Across the river are open plains with a few acacias and a plains herd. That view is the reason the camp faces south.

## 2. From the viewing deck at sunset

![From the deck](media/concept_deck.jpg)

18:06, sun 9° up. This is what guests see at sundowners: hippos in the river below the deck, and long acacia shadows
across the far bank. The deck is the platform in the foreground.

## 3. The askari walk at night

![Night boardwalk](media/concept_night.jpg)

21:48, no moon to speak of. Lanterns along the boardwalk, a tent lit from inside, and the riverine trees as
silhouettes. The night incidents in doc 16 §4 (a hippo grazing on the path, an elephant beside the honeymoon tent) happen in this
light. The askari walks you to your tent.

## 4. Every animal to scale

![Animal scale sheet](media/animal_scale_sheet.jpg)

All 36 species at shoulder height (birds at standing height), each next to a 1.8 m person, with the guide vehicle in
the top row. Sizes come straight from `DT_SpeciesBehaviour.csv` (doc 15). The shapes are simple family silhouettes
for checking size and proportion; the look comes from the models (doc 13). The vector version is
`media/animal_scale_sheet.svg`.

Use it when a generated model comes in: scale it to its row's shoulder height before rigging. Anything that looks
wrong next to its neighbours is either the model or the table. Check against a field guide before changing the
table.

## 5. What these are and aren't

- **The riverbank is procedural.** It's shaped like the river near camp (33 m wide, about 2.2 m deep, from the
  river-map bake), but it isn't the real DEM. The real terrain is in the demo (`media/demo_drive.mp4`) and comes to
  Unreal from the terrain tools (docs 11 and 12).
- **Animals are grey boxes**: an elephant, a giraffe, hippos and a plains herd, to show scale and placement only.
- **Lighting, ray tracing and DLSS are not judged here.** Cycles on a CPU is not Lumen. Shiv's "ray tracing and
  DLSS" check happens in Unreal on his PC (doc 06), with the same rules:
  - compare the same view, time of day and seed before and after a change;
  - confirm that hardware RT is really running.
- **The sun is right.** Each shot's sun comes from `world_sim.sun_position` for that date, time and camp location,
  so the Unreal shots can match it later.

## 6. Make them again

```
blender -b --factory-startup -P mara/tools/blender/concept_ridge_camp.py -- OUT_DIR --samples 48 --res 1600x900
python3 mara/sim/scale_sheet.py
```

`--shots aerial,deck,night` picks shots. One run of all three takes about 6 minutes at 1600×900 on 4 CPU cores; on an RTX card it switches to OptiX by itself.
Exposure is set automatically for the day shots and fixed for the night. `test_scale_sheet.py` checks that the SVG
matches the table.

## 7. Painted concepts: not planned

These blockouts, then Unreal screenshots, are the concept art. Reference for the animals comes from free stock
pictures and footage first, with generation in Open Generative AI only where stock can't be found (doc 18, Shiv 2026-12-20).

## 8. Standing rule: Cycles, and ultra-realistic models (Shiv, 2026-12-20)

**Shiv: "we're rendering in cycles which is the most premium way to render, also all blender models should be ultra
realistic."**

**Every Blender render uses Cycles**, never EEVEE or Workbench: these concept shots, model turntables and the
look-checks of each animal. The bakes in `prep_animal.py` already run in Cycles. On the PC, use the RTX card
(`Preferences → System → OptiX`), with 128–512 samples and the OptiX or OIDN denoiser for finished stills. The
sandbox can only use the CPU at 48 samples, so its renders are previews.

**What Cycles does and doesn't cover:** Cycles is Blender's path tracer, so it's the right tool for stills,
turntables and baking texture maps. **It does not render the game.** The game's picture comes from Unreal: Lumen with
hardware ray tracing, plus DLSS (doc 06). A model has to look real in both. Check it in a Cycles turntable first, then
in Unreal under the same sun, time of day and seed.

**The photoreal standard for every model.** Shiv: *"Claude does all of this."* The work is **run by Claude through
Blender Python on Shiv's PC**, not done by hand, and stays free: Blender, the free local generators in doc 13, CC0
maps from Poly Haven and ambientCG, and the CC0/CC-BY references from doc 18. No paid apps.

| Part | Target | How Claude does it (scripted, free) |
|---|---|---|
| Base mesh | Real proportions from the scale sheet (§4) and the species ranges (doc 15) | **Animals: one TRELLIS model per species** (Shiv, 2026-12-22; doc 13 §0), cleaned and corrected by script to its measurements and reference views. Families in `DT_AnimClipSets` still share a skeleton and its clips. **Vehicle, tents and camp buildings: built by code in Blender** from real dimensions, with bevels, seams and separate moving parts |
| Surface detail | Skin folds, wrinkles, scars, muscle under the skin | Multires subdivision plus **displacement by script**, from maps derived from the reference photos and CC0 skin, leather and hide maps (Poly Haven, ambientCG). Baked down to normal and AO maps by `prep_animal.py`; the game mesh stays at 30–80k triangles |
| Textures | Full PBR: colour (de-lit), normal, roughness, AO. 4096² per animal, 8192² only where a close-up needs it | **Markings painted by script from Shiv's stock photos**: projected from the doc 18 views onto the UVs, blended, then de-lit (the de-light gate in `prep_animal.py`) |
| Fur and hair | Real strands where the animal has them: manes, tail tufts, eartips, ossicone tufts | **Blender hair curves groomed by script** (density, length and direction from the reference) → Alembic → **Unreal Groom**. Strands only on the close LODs, cards further out |
| Eyes, mouth, hooves, claws | Wet eyes with a cornea, teeth and gums, worn hooves | Shared per-family parts placed by script |
| LODs and export | LOD0–LOD3, FBX/Alembic for Unreal | By script, with the `prep_animal.py` and `rig_animal.py` gates |
| Check | A Cycles turntable side by side with the reference photo, then the same in Unreal | Rendered by script; **Shiv looks and approves each species** |

**Where Shiv still has to look:** Claude's scripts pass measurable gates (size, shape error, leftover light in the
colour, triangle counts, rig coverage), but "does this look like a real lion" can't be scored by a script. Every
species gets a side-by-side (Cycles turntable next to the reference photo) for **Shiv to approve or send back** with a
note. The tricky ones are the markings (stripes, rosettes, the wild dog's patches), the faces, and the fur, which most
often need a second pass.

**What can't be promised:**
- Free image-to-3D gives a starting shape, not a finished photoreal animal. The scripted reshape, displacement,
  painting and groom add the realism; how close each one gets is decided at Shiv's review.
- Real-time hair costs frame time. Strand grooms run only on the close LODs, cards and textures further away. The fps
  target in doc 06 decides how much fur each LOD gets.
- The blockouts in §1–4 stay grey boxes until the real models exist. Then the shots get rendered again in Cycles with
  them.
