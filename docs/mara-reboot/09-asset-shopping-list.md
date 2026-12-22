# 09: Asset shopping list for "Crossing Day"

Everything the first-hour script (doc 08) puts on screen or in the speakers, and where each thing comes from.
**Nothing has been bought, downloaded or licensed.** Prices are the Fab "From" prices recorded in doc 03 on
2026-12-19 and will have changed. Re-check every one on the listing itself.

**Which exact listings to look at: doc 13, the model shortlist (free first; Shiv's limit is $10 per model, only where nothing free works). The budget table below predates that rule.**

Legend: **FREE** = free source, still read the licence · **BUILD** = make it yourself (Blender/Unreal) · **BUY?** =
candidate purchase, verify first · **LATER** = not needed for the slice.

## 1. Priority order (what to sort out first)

| # | Item | Why it comes first |
|---|---|---|
| 1 | Engine + free plugins (Water, Chaos Vehicle, PCG, Mass, StateTree, DLSS) | Nothing runs without them; all free |
| 2 | Ground, rock, grass materials | 80% of every frame is the ground |
| 3 | Herd animals (wildebeest, zebra) | The crossing is the whole point of the slice |
| 4 | Lion pride + crocodile | Beats 4 and 6 |
| 5 | Safari vehicle | You're inside it for the whole hour |
| 6 | Audio ambience | Cheap and makes the biggest jump in "being there" |
| 7 | Everything else | Grows with the slice |

## 2. The list

### Engine and tools

| Item | Type | Source | Verify before using |
|---|---|---|---|
| Unreal Engine 5 (latest 5.x Shiv's plugins support) | FREE | Epic Games Launcher | Royalty terms in the EULA (free until revenue threshold); pick ONE engine version and stick to it, because the DLSS plugin must match |
| NVIDIA DLSS plugin (SR, RR, Frame Gen, Reflex) | FREE | developer.nvidia.com (or Fab) | Version matches the engine exactly; read the licence and attribution terms **yourself** (not accepted on your behalf) |
| Water, Chaos Vehicles, PCG, Mass, StateTree, Niagara | FREE | Built into UE (Edit → Plugins) | Just enable them |
| Blender | FREE | blender.org | — |
| Visual Studio 2022 Community | FREE | visualstudio.microsoft.com | Community licence fits an individual/small team; install the "Game development with C++" workload |
| Substance Painter | BUY? | Adobe | **LATER**: Blender texture painting is enough for the slice |
| Gaea (terrain) | BUY? | QuadSpinner | **Not needed**: our real DEM pipeline already makes the heightmap |

### Ground, plants, sky

| Item | Type | Source | Verify |
|---|---|---|---|
| Red soil, black cotton mud, murram track, gravel, rocks | FREE | Poly Haven (CC0) | Licence verified in doc 03 |
| Scanned grass/plants/rocks | FREE? | Megascans on Fab | **Whether it's still free and on what terms**: not confirmed (doc 03 §3a) |
| Red-oat grass (*Themeda triandra*) clumps | BUILD | Blender: hair/geometry nodes, from reference photos | Must have the reddish seed heads of August |
| Hero acacias (*Vachellia tortilis*), croton bushes, sausage tree, riverine fig | BUILD (or BUY? if a good listing appears) | Blender | Any listing: species match, Nanite-ready, wind |
| HDRI skies (dawn, morning) | FREE | Poly Haven | Only for look-dev; in game the sky rig (`mara_sky_rig.py`) does it |

### Animals (by beat)

> **Superseded (Shiv, 2026-12-22; doc 13 §0):** TRELLIS makes every species, so no animal pack is bought and no species
> stands in for another. The "Needs" column still applies; ignore the "Plan" column.

| Species | Beat | Needs | Plan | Verify |
|---|---|---|---|---|
| Wildebeest (×2,000) | 5–6 | Walk, run, jump, swim, LODs, cheap | BUY? herd pack (e.g. RDColorStudios Savanna 30 pack, ~$44.99; Herbivores 19, ~$29.99) | Includes **blue/white-bearded wildebeest**; swim or wade cycle (most packs lack it; we may need to make one); low-tri LODs for Mass |
| Plains zebra (×300) | 5–6 | Same | Same pack | **Plains**, not Grévy's (narrow stripes = wrong) |
| Lion pride (9, with cubs) | 4 | Rest, groom, suckle, walk; close-up quality | BUY? predator pack (~$19.99) as base, then re-groom in Blender | Cubs included? Rest/suckling poses? Retargetable skeleton |
| Nile crocodile | 6 | Lurk, lunge, death roll | BUY? | Rarely in African packs; search separately. Without it, the crossing loses its drama |
| Leopard | 8 | Lie on a branch, eat, climb down | BUY? (in the predator pack?) | Tree poses; the branch interaction will need hand animation |
| Topi | 3 | Stand on a termite mound | BUY? | Often missing; a hartebeest re-texture is an acceptable stand-in |
| Impala (as a kill) | 8 | Carcass pose | BUY? or from the herbivore pack | — |
| Vervet monkey, fish eagle, dung beetle | 6, 8 | Small ambience | LATER, or simple stand-ins | — |

**Before buying any pack (doc 03's five checks):** species list · tri count and LODs · fur quality ·
animation list · retargetable skeleton · commercial-game licence. Ask the seller for a species list if the page
doesn't show one. **Buy the smallest pack that covers wildebeest + zebra first**; that's the one thing the slice
can't fake.

### People

| Item | Type | Source | Verify |
|---|---|---|---|
| Guide, tracker, guests, ranger, rival guide | FREE | MetaHuman (Epic) | MetaHuman licence terms for use in UE; making real-looking Kenyan/Maasai faces respectfully: use the creator's range, not caricature |
| Shúkà, beadwork, guide uniform, ranger uniform | BUILD | Marvelous Designer or Blender cloth → UE | Cultural review of the Maasai clothing and beadwork (GDD 06 R7); the uniform must not copy any real authority's insignia |

### Vehicles and props

| Item | Type | Verify |
|---|---|---|
| Kifaru LX open-sided 4×4 (unbranded) | BUILD | No real maker's grille, badges or exact body shape (licence). Doors, roof hatch, bean bags, radio, cool box modelled |
| Pop-top van (Kamau's) | BUILD (simpler) | Same rule |
| Ranger patrol vehicle | BUILD | No real KWS/county insignia |
| Spare tyre, jack, pump, tools for the tyre minigame | BUILD / FREE | — |
| Camp yard, fuel bunker, breakfast deck | BUILD | Fictional camp ("Ridge Camp" is a placeholder); no real camp's architecture copied |
| The full lodge: 15 tents, main area, pool, back of house (doc 14) | BUILD | Blender shapes, Poly Haven / Megascans materials and props, MetaHuman staff and guests; all free |

### Effects

| Item | Type | Notes |
|---|---|---|
| Crossing water: splashes, churned mud, drift | BUILD | Niagara + the Water plugin's river; the hardest effect in the slice: give it a week |
| Dust from herds and the car | BUILD | Niagara |
| Heat haze, morning mist on the river | BUILD | Material + fog volumes |

### Audio

| Item | Type | Source | Verify |
|---|---|---|---|
| Dawn chorus, river, wind in grass, wildebeest herd, lion calls, croc splash, fish eagle | BUY? / FREE | Sound libraries (e.g. Freesound filtered to CC0) | Licence per file. Freesound mixes CC0, CC-BY and **non-commercial** licences: use CC0/CC-BY only, keep a credits list |
| Engine, gravel, radio squelch, tyre pump | FREE / record | Record your own where possible | — |
| Voice: English, Swahili, Maa lines | LATER (record) | Native-speaking actors | Maa lines checked by a consultant first (doc 08) |
| Music | LATER | Commission | Not needed for the slice |

## 3. Rough budget for the slice

| Bucket | Low | High | Note |
|---|---|---|---|
| Animal packs | $50 | $200 | One herd pack + one predator pack; crocodile separately |
| Sounds | $0 | $100 | CC0 first |
| Tools | $0 | $0 | All free for the slice |
| **Total** | **~$50** | **~$300** | Prices unverified (see top); **nothing bought** |

## 4. Never buy

- Packs that rip real camps, real vehicle brands or real people.
- "Free" assets with no stated licence.
- Anything you can't see the species/animation list for.
