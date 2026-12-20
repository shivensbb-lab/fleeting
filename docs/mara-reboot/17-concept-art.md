# 17: Concept art (blockouts)

First look at Ridge Camp on the river, and every animal to scale. These are **blockouts**: the layout, the scale, the
light direction and the mood. They are not final art and not a test of the game's lighting.

Everything here was made with free tools in the sandbox: Blender 5.3.1 (Cycles on the CPU) and a Python script for
the scale sheet. No paid image APIs, no downloads, and no one else's art.

## 1. Ridge Camp from the air, golden hour

![Ridge Camp from the air](media/concept_aerial.jpg)

17:36 on 14 August (Crossing Day), sun 16° up in the west-north-west. The camp sits on the north bank:
- tents 1–4 to the west of the main area, 5–8 to the east;
- the two family tents and the honeymoon tent at the quiet end;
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

`--shots aerial,deck,night` picks shots. One run of all three takes about 6 minutes at 1600×900 on 4 CPU cores.
Exposure is set automatically for the day shots and fixed for the night. `test_scale_sheet.py` checks that the SVG
matches the table.

## 7. Painted concepts (later, on Shiv's PC)

Once there's a GPU, these blockouts can be the base for painted concepts. Use local ComfyUI with a depth or line
ControlNet from these renders, so the layout stays as designed. Rules:
- **Only models whose licence allows commercial use.** SDXL-based models are fine. Flux.1 [dev] is not: its licence
  is non-commercial.
- **No paid image APIs** (CLAUDE.md).
- No real camp's look, logo or name, and no real people.
- Paintings are mood references for Shiv's sign-off, not game assets. The game's look comes from Unreal.
