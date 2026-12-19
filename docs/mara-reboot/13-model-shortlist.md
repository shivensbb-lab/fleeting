# 13: Model shortlist: free first (animals, vehicle, camp, people)

Shiv's rule: **free models only; at most $10 for one model, and only where nothing free works.** Listings were read
on **2026-12-19**. **Nothing has been bought, downloaded, signed up for or licensed.** Re-check every page before
using it; licences and prices change.

Legend: **FREE** = free with a licence that allows a commercial game · **PAID ≤ $10** = only if the free option
fails · **GAP** = no acceptable free or ≤ $10 option found yet.

**Attribution:** most free models here are **CC BY 4.0**: free for commercial games, but the author must be credited.
Every one used goes into a credits list (title, author, link, licence) shown in the game's credits. Don't use
**NonCommercial (NC)**, **NoDerivatives (ND)** or "editorial" models at all.

Once a model is in, it goes into `mara/data/DT_SpeciesVisuals.csv` and the spawner (doc 12 §6.4) draws it.

## 1. Animals (first)

| Species | Pick | Type | What's in it | Check before using |
|---|---|---|---|---|
| **Elephant** | [Animal Animator – free African elephant](https://animalanimator.com/the-ultimate-african-elephant-for-animal-animators/) (rig repo: animalanimator.github.io/african-elephant-rig-blender) | **FREE**, CC BY 4.0 | 107-joint rig (16-segment trunk), 5 clips: idle, walk, run (amble), **eating**, threat/charge. GLB + .blend. 85.7k tris | Site buttons say "free for members": use the **GitHub** download if it needs no account (no sign-ups). Its FAQ on using the animations is cut off: confirm commercial use. 85.7k tris is heavy: generate LODs in Unreal |
| **Nile crocodile** | Animal Animator – Nile crocodile (listed as free on the site) | **FREE?** | Not opened yet | Open its page and confirm the licence is CC BY |
| | Fallback: [Crocodile by Fion Noir (Sketchfab)](https://sketchfab.com/3d-models/crocodile-8a3407ddaad040d6899c7a0fb51868dd) | **FREE**, CC BY 4.0 | Rigged and animated (clips not named), 5.6k tris: a good Mid-tier croc | Says it's "based on the Mydealz croc": check that base model's licence too |
| | Fallback: [Crocodile rigged (Blender) by Brijesh_khaped](https://sketchfab.com/3d-models/crocodile-rigged-blender-0dc0283f0a7047f6b49044cce2fd648b) | **FREE**, CC BY 4.0 | Rigged, 36.5k tris, no animations | Animate swim and lunge in Blender |
| **Giraffe** | Animal Animator – Reticulated giraffe ("free download") | **FREE?** | Not opened yet | Reticulated ≠ **Maasai** giraffe: re-texture the patches (jagged, vine-leaf). Confirm licence |
| **Spotted hyena** | Animal Animator – "Animated Spotted Hyena" | **?** | Not opened; the listing didn't say free | If not free: KasitStudio *Spotted Hyena* (below) |
| **Zebra** | [Zebra by Alexa Kruckenberg (Sketchfab)](https://sketchfab.com/3d-models/zebra-063ceb75b220463fa2dde8df4154ba2e) | **FREE**, CC BY 4.0 | Sculpted, textured, **not rigged**, 127.8k tris (made for 3D printing) | Needs retopology to ~10k tris, a Rigify quadruped rig and walk/run/graze clips in Blender. Plains-zebra stripes: check against photos |
| **Rhino** | [Animated grey rhino running loop (Sketchfab)](https://sketchfab.com/3d-models/animated-3d-grey-rhino-running-loop-2345603eec5e4e54a293c39833684525) | **FREE**, CC BY 4.0 | One running loop, 32.4k tris | Likely a white rhino (square lip); the Mara's are **black** rhino (hooked lip). Low priority |
| **Lion** | none free (only static statues or non-commercial) | **PAID ≤ $10** | [KasitStudio Lion Pack](https://www.fab.com/listings/594f755c-9b23-46e3-bd7d-44c5249f44ea), **$6.99**: male + female, 12 clips incl. lying, sleep, eat, drink; LOD0–3 | The one buy that's really needed: lions are the main sightings. Fab licence shown only at checkout: confirm commercial use. No cubs |
| **Hyena (fallback)** | | **PAID ≤ $10** | [KasitStudio Spotted Hyena](https://www.fab.com/listings/3610a3f4-8f62-4a7b-a7ce-3ac3ef943b71), **$5.99**: 13 clips incl. eat, rest, sleep, sneak; LOD0–3 | Only if the Animal Animator hyena isn't free |
| **Leopard** | none free found | **PAID ≤ $10?** | KasitStudio Leopard Pack (same 12 clips as the lion, spotted variant). Price not visible on the page we read | Buy only if it's $10 or less |
| **Wildebeest** | none free found | **GAP** | Every rigged wildebeest found was paid (cheapest pack $28.99, over the limit) | Build from the zebra base in Blender (same horse-like body): remodel the head, horns, mane and beard (white-bearded), share the rig and clips. Or keep checking Fab's free filter |
| **Hippo** | none free found | **GAP** | The $4.99 Fab hippo is Blender-only, particle fur, no LODs: not game-ready | Keep looking (hippos need swim/submerged clips). A sculpt-and-rig job in Blender otherwise |
| **Cheetah, topi, gazelle, birds** | none free found | **GAP** | | Later; search Fab's free filter and Animal Animator's request list |

**If everything free works out, the total spend is $6.99 (the lions).** Worst case with the fallbacks: lion $6.99 +
hyena $5.99 + leopard (if ≤ $10) ≈ **$13–23**, each item ≤ $10.

**Not allowed under the new rule** (from the first shortlist): the $28.99 savanna pack, the $119.99 and $199.99
African packs, the $89.99 Animalia lions, the $10.99 crocodile family (99¢ over), the $27.99 4×4. The free horse demo
on Sketchfab is **NonCommercial**, so it's out.

## 2. Ground, plants, sky (free)

| Source | Type | Use | Check |
|---|---|---|---|
| **Quixel Megascans on Fab** | **FREE** (news reports in Nov 2026 say the whole library was made free again "for good") | Scanned rocks, grass, ground, dead wood, termite mounds; Megaplants for trees (UE 5.7+) | We couldn't open the article or Fab here: confirm on Fab that each asset shows **Free** and read the licence |
| **Poly Haven** | **FREE**, CC0 | Red soil, black cotton mud, murram, gravel, HDRI skies | Already verified (doc 03) |
| Red-oat grass, acacias, croton | BUILD | Blender geometry nodes from photos | — |

## 3. The Kifaru LX (our invented open-sided 4×4)

| Pick | Type | What's in it | Plan / check |
|---|---|---|---|
| [4x4 Overland SUV Off-Road Adventure Vehicle](https://www.fab.com/listings/0fa99b41-bcc8-4d1a-9aad-4dd302fd429b) (Jermesa Studio) | **FREE** (Fab) | Unbranded boxy 4×4, 39k tris, **interior modelled** (seats, dash, wheel, pedals), detached named parts with pivots. .blend/.fbx/.glb | Not rigged for Unreal: set it up as a **Chaos Vehicle** ourselves (wheels are already separate). Convert in Blender: cut the roof, add tiered seats, canvas roof, pop-up hatch. Licence field showed "-": read Fab's licence when claiming it |
| Free CC0 jeep on OpenGameArt | FREE, CC0 | Older game jeep with a mounted gun | Page couldn't be read; fallback only (remove the gun) |

The $135 safari car and anything named after a real maker are **out** (editorial-only / real brand).

## 4. The camp (Ridge Camp, on the river)

| Pick | Type | Use |
|---|---|---|
| **Build the tents in Blender** | FREE | Canvas box on a raised deck, fly sheet, veranda: simple shapes |
| Poly Haven + Megascans materials | FREE | Canvas, wood, rope, metal, stone |
| Megascans props (barrels, crates, logs) | FREE | Camp clutter |
| ArTRazZeR *Camping & Survival Props* bundle | PAID ≤ $10 ("from $9.99") | **Not needed**: only if the free props fall short |

## 5. People

| Source | Type | Use | Check |
|---|---|---|---|
| **MetaHuman** (Epic) | **FREE** | The guide, tracker, guests, rangers, other guides | Its licence page needs an Epic sign-in, so we couldn't read it here. Read it yourself in the launcher. Kenyan and Maasai faces made with care (GDD 06 R7) |
| Clothing (shúkà, beadwork, uniforms) | BUILD | Blender cloth | Cultural review; no real authority's insignia |

## 6. Before using any model (the checklist)

1. **Licence allows a commercial game:** CC0, CC BY, or a Fab/Megascans licence that says so. No NC, ND or editorial.
2. **Credit it:** add title, author, link and licence to the credits list the day you import it.
3. **No sign-ups or payments** without Shiv saying so. At most $10 per model, only where the free option failed.
4. **Species right for the Mara:** white-bearded wildebeest, plains zebra, Maasai giraffe, black rhino, Nile croc.
5. **Make it game-ready:** LODs (Unreal can generate them), a rig, the clips the spawner needs (idle, walk, lie, eat;
   swim for water animals).
6. **Import one, check it in the editor**, then do the rest of that species.
