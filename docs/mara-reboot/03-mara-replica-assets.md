# 03 — 1:1 Mara Replica: Assets, Sources & Texturing Workflow

**Direction (from Shiv, 2026-12-19):** the game is a **life simulator of a safari guide** set in a **1:1 replica of the Maasai Mara**. This supersedes the "getting home" pitches in [02](./02-game-directions.md); their best ideas (light as pressure, wind and scent on foot) carry over as the walking-safari and breakdown moments. Gameplay reference: [`docs/mara-gdd/07-safari-guide-gameplay.md`](../mara-gdd/07-safari-guide-gameplay.md).

> **How to read the licence column:** **Verified** = read on the source's own page on 2026-12-19 (URL given). **Check** = not confirmed. Read the listing or licence yourself before buying or shipping. Prices are Fab "From" prices on that date and change often.

---

## 1. What "1:1" means in practice

| Layer | 1:1? | Approach |
|-------|------|----------|
| **Terrain shape** (hills, escarpment, river valleys) | **Yes** | Real elevation data at 30 m, upsampled and hand-detailed (§2) |
| **Rivers, roads, landmarks** | **Yes** | Traced from open map data: Mara River, Talek River, Sand River, Oloololo (Siria) Escarpment, the main tracks and crossing points |
| **Vegetation pattern** (where plains, thickets and riverine forest are) | **Yes, as masks** | Painted from satellite imagery, then filled procedurally with PCG |
| **Every tree and rock** | **No** | Impossible and unnecessary: procedural placement *following* the real masks reads as real |
| **Lodges, camps, villages** | **No: fictional** | A fictional lodge in a fictional conservancy inside the real geography. Avoids trademark issues and respects real communities' privacy |

**Scale.** The National Reserve is about 1,500 km² (roughly 40 × 40 km), and the surrounding conservancies about double that. Unreal 5's **World Partition** and **Large World Coordinates** can hold a world this size, but filling all of it at hero quality is a multi-year art job.
**Plan:** model the whole reserve's terrain 1:1 at low density, and bring **one 8 × 8 km "home conservancy" area** (lodge, a river section with a crossing, a kopje, plains) to full quality first. Expand outward from there.

---

## 2. Real geography data

| Data | Source | Licence / cost | Status |
|------|--------|----------------|--------|
| **Elevation (30 m)** | Copernicus DEM GLO-30, https://dataspace.copernicus.eu/ (COP-DEM collection page) | Free with registration. Public distribution must carry the notice "© DLR e.V. 2010-2014 and © Airbus Defence and Space GmbH 2014-2018 provided under COPERNICUS by the European Union and ESA; all rights reserved"; modified data needs the "produced using Copernicus WorldDEM-30" wording | **Verified** free access and attribution. **Check** commercial-use terms in the linked ESA licence PDF (it couldn't be read automatically). The page also says the data "will be maintained until 2026": download it now |
| **Rivers, roads, place names** | OpenStreetMap, https://www.openstreetmap.org | ODbL: free, needs attribution; share-alike applies to the *map database*, not your game art | **Check**: standard ODbL, not re-read today |
| **Satellite imagery for vegetation masks** | Copernicus Sentinel-2 (10 m colour) via the same Copernicus Data Space | Free with registration | **Check** the licence wording before use |
| **Streaming real-world terrain in-editor (previs)** | Cesium for Unreal, https://cesium.com/platform/cesium-for-unreal/ | Plugin is "free and open source"; Cesium ion content is an optional subscription | **Verified** plugin is free. **Check** before shipping anything using Google Photorealistic 3D Tiles: the terms weren't on that page, and treat them as reference-only until confirmed |

**Pipeline:** download the DEM tile covering roughly 1.2°S–1.7°S, 34.8°E–35.4°E → crop and reproject in QGIS (free) → upsample and add erosion detail in Gaea or World Machine → export a 16-bit PNG/RAW heightmap → import as an Unreal Landscape at true scale (World Partition on). Rivers become Unreal Water splines traced over the OSM lines.

---

## 3. 3D assets: where to get the best

### 3a. Ground, rock, grass, trees: scan-based, mostly free

| Asset | Source | Licence / cost | Status |
|-------|--------|----------------|--------|
| Soil, mud, rock, gravel, bark textures; HDRI skies | **Poly Haven**, https://polyhaven.com | **CC0**: free, commercial use allowed, no attribution required | **Verified** (polyhaven.com/license) |
| Scanned rocks, ground surfaces, grass/plants, debris | **Quixel Megascans on Fab**, https://www.fab.com | Fab Standard License: commercial use allowed, any compatible tool (**verified**, fab.com/eula) | **Check** whether Megascans are free and on what terms: Fab's help/blog pages returned 404 today. Look at the Megascans listing's own price/licence before relying on it |
| Acacia (*Vachellia tortilis*), whistling thorn, fig, sausage tree | Fab marketplace (search "acacia"), or build in Blender with Geometry Nodes | Varies per listing | **Check**: no specific listing verified. Savannah species are thin on the marketplaces, so expect to model the hero acacia yourself |
| Red-oat grass (*Themeda*) meadow | Megascans grass + your own Blender grass clumps | — | Build it: it's the single most important visual asset |

### 3b. Wildlife: buy a base, then upgrade the heroes

From a Fab search for "african animals" (first page only). **None of these were opened, so species lists and rig quality are unconfirmed:**

| Listing (Fab) | Seller | From price | Title claims | Status |
|---------------|--------|-----------|--------------|--------|
| African Savanna Animals: Animated Rigged 3D Models (30 Animals) | RDColorStudios | $44.99 | Rigged + animated | **Check** species and quality |
| African Predator Animals: Animated Rigged (8 Animals) | RDColorStudios | $19.99 | Rigged + animated | **Check**: likely the cats |
| African Herbivore Animals: Animated Rigged (19 Animals) | RDColorStudios | $29.99 | Rigged + animated | **Check** |
| African Animals | JUNNICHI SUKO | $119.99 | Not stated | **Check** |
| African Animal Pack | RifatBilalov | $199.99 | Not stated | **Check** |
| Animal Bundle / 125 Animated Animals | KasitStudio | $54.99 | Animated | **Check** |
| African_Buffalo | 4toonstudio.com | $49.99 | Single species | **Check** |

**Before buying any pack, check:**
1. The species list includes lion, cheetah, leopard, elephant, wildebeest, plains zebra (not Grévy's), giraffe (Masai), buffalo and hippo.
2. Triangle count and LODs, and real fur (groom or high-quality cards) vs a painted hide.
3. The animation list covers walk, trot, run, idle, eat, rest, alert, plus attack and death for predators.
4. The skeleton is retargetable in Unreal's IK Retargeter.
5. The licence allows use in a commercial game.

**Recommended approach:**
- **Base herds** (wildebeest, zebra, gazelle): use a purchased pack as-is. They're seen in hundreds at a distance, so mid-quality is fine.
- **Hero animals** (lion, leopard, cheetah, elephant): use the bought model as a starting mesh, then re-texture and re-groom it in Blender (§4). For truly top-end realism, commission scans or sculpts later. Photoreal close-up animals are what sell a safari game, and no cheap pack reaches that bar.
- **Animation quality:** for hero animals, consider motion-capture-based quadruped animation libraries. **Check** availability: none verified here.

### 3c. Safari vehicle
- Model an **unbranded** open-sided 4×4 game-drive vehicle in Blender. Real manufacturer shapes and logos need a licence.
- Texture it with Poly Haven / Megascans metal, canvas and rubber materials, plus dust and mud layers in Substance Painter.

---

## 4. Ultra-realistic texturing workflow (Blender → Unreal)

The realistic look comes mostly from **scanned PBR textures and good lighting**, not hand painting.

### Step 1: Start from scanned texture sets
Every set needs at least **Base Color (albedo), Normal, Roughness** and, for ground and rock, **Displacement/Height** (AO optional). Sources: Poly Haven (CC0), Megascans on Fab (check terms, §3a).

### Step 2: Wire every map in Blender (Principled BSDF)
| Map | Node setup | Colour space |
|-----|-----------|--------------|
| Base Color | Image Texture → Base Color | **sRGB** |
| Roughness | Image Texture → Roughness | **Non-Color** |
| Normal | Image Texture → **Normal Map** node → Normal | **Non-Color** |
| Displacement | Image Texture → **Displacement** node → Material Output *Displacement*; Material settings → Displacement = "Displacement and Bump" (Cycles) | **Non-Color** |
| AO (optional) | Multiply over Base Color at low strength, or keep it for Unreal | Non-Color |

Common mistakes that make things look fake: roughness left as sRGB, normal map plugged straight into Normal without the Normal Map node, and textures tiling at the wrong real-world scale (a 2 m rock texture on a 20 m cliff).

### Step 3: Judge the look under real light
- Render in **Cycles** with a real-world **HDRI** (Poly Haven has savannah and sunset skies). Flat or default lighting makes even great textures look fake.
- Test under two HDRIs: harsh midday and golden hour. The Mara is seen in both.

### Step 4: Add wear and variation so nothing repeats
- **Ground and rock:** blend two or three texture sets with a noise or vertex-colour mask; add dust on top-facing surfaces and darker damp edges at the base.
- **Animals:** use **Substance Painter** (paid, Adobe) or Blender texture painting: dust and red soil on the legs, mud on the belly, scars, wet fur around the mouth, and individual markings (no two zebras' stripes match).
- **Fur:** Blender hair curves → export as an Alembic groom to Unreal's Groom system for hero animals, cards for the herds.

### Step 5: Bring it into Unreal
- Export meshes as **FBX** (or USD); textures as PNG/TGA, keeping roughness and normal in **linear** (uncheck sRGB in Unreal's texture settings).
- Rebuild the material in Unreal (or use **Substrate**); turn on **Nanite** for rocks, trees and props, and **Virtual Textures** for big terrain sets.
- Ground, rock and grass come **straight from Megascans/Poly Haven into Unreal**. Blender is for **animals and hero props** (vehicle, lodge, hero acacias).

---

## 5. Suggested split of work

| Who / tool | Makes |
|------------|-------|
| Real data + QGIS + Gaea | Terrain, rivers, vegetation masks (1:1) |
| Unreal (Megascans, Poly Haven, PCG) | Ground materials, rocks, grass, scattered vegetation |
| Blender + Substance Painter | Hero acacias, safari vehicle, lodge, re-textured hero animals, grooms |
| Bought packs (after checking) | Herd animals and base animations |
| Later / commissioned | Scanned or sculpted hero predators and elephants, mocap animation |

**Budget snapshot (only what was priced today):** a pack such as RDColorStudios' African Savanna set is about $45, and the heroes will need extra work on top. Poly Haven costs $0. Megascans, Substance Painter and Gaea: check current pricing.
