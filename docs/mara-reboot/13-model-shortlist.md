# 13: Model shortlist: free first (animals, vehicle, camp, people)

Shiv's rule: **free models only; at most $10 for one model, and only where nothing free works.** Listings were read
on **2026-12-19**. **Nothing has been bought, downloaded, signed up for or licensed.** Re-check every page before
using it; licences and prices change.

Legend: **FREE** = free with a licence that allows a commercial game · **PAID ≤ $10** = only if the free option
fails · **GAP** = no acceptable free or ≤ $10 option found yet.

**Attribution:** most free models here are **CC BY 4.0**: free for commercial games, but the author must be credited.
Every one used goes into a credits list (title, author, link, licence) shown in the game's credits. Don't use
**NonCommercial (NC)**, **NoDerivatives (ND)** or "editorial" models at all.

**Every species gets its own model** (Shiv, 2026-12-19), from an ant to a lion: no species borrows or re-colours
another's model. That's 36 species in `DT_Fauna` today, so 36 models, and every species added later brings its own.
`test_spawn_sim.py` enforces it once paths are filled in. Status per species: §8.

Once a model is in, it goes into `mara/data/DT_SpeciesVisuals.csv` and the spawner (doc 12 §6.4) draws it.

## 0. The modelling split (Shiv, 2026-12-22)

| What | How it's made |
|---|---|
| **Every animal species** (organic shapes) | **TRELLIS** on Shiv's PC, one model per species, then the Blender prep, detail, rig and LODs (§10, doc 17 §8) |
| **Hard-edged assets**: the Kifaru LX, the tents, the camp buildings | **Built by code in Blender**: Python scripts that place real dimensions, bevels, panel gaps, seams and separate moving parts. Not generated, not downloaded |

**Shiv approves each species from its Cycles turntable** next to the reference photo. No species goes into the game
without that yes.

**The elephant** (Shiv, 2026-12-22): the ready-made one is out. We build it ourselves like every other species, with
**its own rig and its own animations**, and nothing from the download is reused:
- **Model:** TRELLIS from reference photos (doc 18 §2), then the doc 17 §8 detail pass and Shiv's turntable approval.
- **Rig (script built and tested 2026-12-22):** its own skeleton, shared with no other species. `rig_animal.py
  --species Elephant` finds the trunk, ears, tusks and tail on the mesh and fits 62 bones: 12 in the trunk, 3 in each
  ear, 5 in the tail. Tusks move only with the skull. It checks that the trunk curls, an ear flaps and the tail swings
  without dragging the body. Tested on a rough stand-in elephant, not a real model yet. **The trunk and ears must stand
  clear of the legs and body in the reference photo**, or the script refuses the mesh.
- **Animations:** its own set of 19 clips (doc 15): 11 base clips plus EarFlap, TrunkSwing, DustBath, MudWallow, Trumpet,
  ShakeHead, PushTree and Suckle. Walks and body moves come from real footage through MoCapAnything V2. Ears, trunk and
  tail get their own layers on top, because motion capture from video may not follow a trunk well.

This replaces three earlier plans below: the downloaded elephant and crocodile (§1, §8, §9), the free Fab SUV as the
base for the Kifaru LX (§3), and one base mesh per body plan reshaped into each species (doc 17 §8). Where an older
section disagrees, this one wins. The listings stay as research. Sharing **skeletons and clips** inside a family is
still allowed.

## 1. Animals (first)

> **Superseded by §0:** all species come from TRELLIS. This table is kept as research.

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
| **Wildebeest** | none free found | **GAP** | Every rigged wildebeest found was paid (cheapest pack $28.99, over the limit) | **Its own model**: generate it with Hunyuan3D 2.1 (§7), not a re-worked zebra. Or keep checking Fab's free filter |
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

**Built by code in Blender** (§0): body, canvas roof, three raised rows, dash, separate wheels, and bones matching the
UE5 Vehicle Template (doc 19 §4). An invented design, with no real maker's grille, badges or body shape. The listings
below are research only.

**Version 3 is built (2026-12-22): Shiv asked for more detail inside, then outside too, and photorealism. For him to check:** `mara/tools/blender/build_kifaru.py` makes the whole
vehicle in seconds, so any change is an edit and a re-run. Pictures: `media/kifaru-lx-*.jpg`.

- 5.63 m long, 2.27 m wide over the mirrors, 2.65 m tall, 0.24 m ground clearance, about 930k triangles, over half of them inside.
- Right-hand drive, guide and spotter in front, then 2 + 2 + 3 guests, each row 15 cm higher than the one before.
- Separate parts that can move: four wheels, steering wheel, two doors, windscreen, roof hatch and the rolled side canvas.
- **Interior** (`kifaru_interior.py`): padded, stitched dash with oiled wood, working-scale dials, VHF set with hand
  microphone, switches, glovebox, field guide and binoculars; leather wheel with our rhino-horn badge; levers in boots,
  handbrake, flask, extinguisher; canvas and leather seats with belts, pockets and grab bars; fridge, charging console,
  first-aid kit, folded shukas, ribbed mats, trimmed doors with speakers, reading lamps.
- **Exterior** (`kifaru_exterior.py`): the same body shape, with real lamps (reflector, bulb, fluted glass), grille mesh
  and badge, bonnet louvres and hold-downs, chequer-plate wings, door hinges, handles and camp crest, rivets, lined step
  hole, fuel cap, tail lamps, spare carrier, tow hitch, canvas eyelets and cord, tyre lettering, mud round the wheels.
- **Pictures** are rendered in Cycles with a photographed sky and scanned red laterite from Poly Haven (CC0,
  `fetch_lookdev.py`, kept out of git). The grass and hills are only a backdrop, not the game's Mara.
- The rifle rack on the dash is empty and its own part, so it shows only when a ranger is aboard (doc 07).
- `check_kifaru.sh` also checks that the driver's legs fit, the steering wheel turns and the doors open without hitting
  anything inside. It checks the size, clearance, headroom, and that the front wheels turn 28 degrees and rise 7 cm
  without touching the bodywork.

**Still to do:** the closed side canvas for rain, textures baked for Unreal (the paint and
dust are Blender materials so far), the bones named like the Vehicle Template's (doc 19 §4, needs the PC), LODs, and a
check that it doesn't look too close to any real maker's 4x4.

| Pick | Type | What's in it | Plan / check |
|---|---|---|---|
| [4x4 Overland SUV Off-Road Adventure Vehicle](https://www.fab.com/listings/0fa99b41-bcc8-4d1a-9aad-4dd302fd429b) (Jermesa Studio) | **FREE** (Fab) | Unbranded boxy 4×4, 39k tris, **interior modelled** (seats, dash, wheel, pedals), detached named parts with pivots. .blend/.fbx/.glb | Not rigged for Unreal: set it up as a **Chaos Vehicle** ourselves (wheels are already separate). Convert in Blender: cut the roof, add tiered seats, canvas roof, pop-up hatch. Licence field showed "-": read Fab's licence when claiming it |
| Free CC0 jeep on OpenGameArt | FREE, CC0 | Older game jeep with a mounted gun | Page couldn't be read; fallback only (remove the gun) |

The $135 safari car and anything named after a real maker are **out** (editorial-only / real brand).

## 4. The camp (Ridge Camp, on the river)

Now a full walkable lodge (doc 14). Its asset list is in doc 14 §8; the picks below still apply.

| Pick | Type | Use |
|---|---|---|
| **Build the tents and camp buildings by code in Blender** (§0) | FREE | Canvas box on a raised deck, fly sheet, veranda, thatched main area: scripted from real dimensions |
| Poly Haven + Megascans materials | FREE | Canvas, wood, rope, metal, stone |
| Megascans props (barrels, crates, logs) | FREE | Camp clutter |
| ArTRazZeR *Camping & Survival Props* bundle | PAID ≤ $10 ("from $9.99") | **Not needed**: only if the free props fall short |

## 5. People

| Source | Type | Use | Check |
|---|---|---|---|
| **MetaHuman** (Epic) | **FREE** | The guide, tracker, guests, rangers, other guides | Its licence page needs an Epic sign-in, so we couldn't read it here. Read it yourself in the launcher. Kenyan and Maasai faces made with care (GDD 06 R7) |
| Clothing (shúkà, beadwork, uniforms) | BUILD | Blender cloth | Cultural review; no real authority's insignia |

## 7. AI model generators: fill the gaps for free (Shiv's idea)

Researched 2026-12-19 from the tools' own pages and model cards plus reviews. **Nothing installed or signed up for.**
Re-read each licence before using it; several sources disagree, as noted below.

| Tool | Runs | Cost | Licence for a commercial game | Fits the 5070 Ti (16 GB)? | Verdict |
|---|---|---|---|---|---|
| **Hunyuan3D 2.1** (Tencent), image → mesh + PBR textures | **Locally**, open weights | **Free** | Tencent Hunyuan 3D Community Licence: commercial use allowed **inside the Territory**, which excludes **the EU, the UK and South Korea** (the UAE is inside). Above 1M monthly users you must ask Tencent for a licence (checked in the 2.0 text, assumed for 2.1). Output files are yours | **Shape: yes** (~10 GB). **PBR texture: no** (~21 GB officially; 29 GB for both). Texture in Blender instead, or try the older Hunyuan3D 2.0 painter (non-PBR, ~16 GB with shape: unverified on his card) | **First choice.** Free, offline, his GPU. If MARA is ever sold in the EU/UK/Korea, the *tool's* licence doesn't cover use there: re-check with a lawyer before selling there |
| **TRELLIS.2** (Microsoft), image → mesh | Locally | Free | Weights MIT, but its pipeline uses NVIDIA **nvdiffrast/nvdiffrec**, whose licence is **research/evaluation only** (reported by CGWorld; another review says MIT is fine). DINOv3 part: Meta's own licence | **No**: the model card asks for a 24 GB GPU (community wrappers claim less, unverified) | **Skip** until the NVIDIA-library question is settled |
| **Meshy** (hosted) | Browser | Free tier (monthly credits) | Free-tier outputs are **CC BY 4.0** (credit "Model created with Meshy"), and they're **public** on the free plan. Paid (Pro) = private, no credit | n/a | **Fallback**, and the only free route to a **quadruped auto-rig + walk** plus a 127-clip quadruped animation library listed as free on every plan. But one Meshy help page says free plans can't download Meshy 6/7 models, and the API needs a paid plan. **Needs an account: Shiv's call** |
| **Tripo** (hosted) | Browser | Free tier | Tripo's own docs and terms say **Tripo keeps the IP of free-tier outputs**; its blog says CC BY. Contradictory | n/a | **Don't use the free tier** for MARA |
| **Rodin / Hyper3D** (hosted) | Browser | 10 free credits, pay per download | Unclear: no first-party terms found, and reviews disagree on whether the free tier allows commercial use | n/a | **Skip** unless its terms page says otherwise |

**What comes out, and the Blender cleanup it needs** (all generators):

1. **Dense, messy mesh** (often 100k–500k triangles, legs fused to the body, tail and ears merged). Fix:
   QuadriFlow remesh (built into Blender) or Instant Meshes (free), down to ~8–15k tris for Full LOD; Unreal makes the
   lower LODs.
2. **UVs and textures:** re-unwrap the low-poly mesh (Smart UV Project, or seams by hand) and **bake** colour and normal
   maps from the generated high-poly mesh. Lighting is often painted into the colour: flatten it (de-light) so Lumen
   lights it properly (`game-visuals` rule: check under the dawn and noon sun, same seed and route).
3. **No rig, no animation.** Rig with Blender's free **Rigify** quadruped metarig (or Meshy's auto-rig, if Shiv makes an
   account). The spawner needs idle, walk, lie, eat; hippos and crocs also swim. Re-use clips across similar bodies:
   each species still gets its **own model**, but skeletons and clips **may** be shared as a starting point (Shiv,
   2026-12-19): for example zebra → wildebeest, leopard → cheetah, re-tuned per species. **UniRig** (open-source
   auto-rigger from VAST/Tsinghua, handles animals) is worth a look, but its licence and training-data status weren't
   confirmed: check before using.
4. **Species accuracy:** generators guess. Use good **reference images you're allowed to use** (Shiv's own photos,
   CC0/CC BY photos, or images you made). Never a copyrighted photo or another game's model. Check against field guides
   (white-bearded wildebeest, Maasai giraffe, black rhino).
5. **Steam disclosure:** Steam asks games to disclose AI-generated content on the store page. Record which models were
   generated, with which tool and version, in the credits list.

### Generate vs download

> **Superseded by §0** (TRELLIS for every species; vehicle, tents and buildings by code). Kept as history.

| Species / asset | Plan |
|---|---|
| **Wildebeest** (GAP) | **Generate** its own model with Hunyuan3D 2.1 from 3–4 side/front references, then clean up and rig it |
| **Hippo** (GAP) | **Generate**, then rig (Rigify quadruped, short legs) and hand-key swim/submerge/yawn. Biggest job of the three |
| **Cheetah** (GAP) | **Generate** its own model (slimmer than the leopard: small head, tear lines, long legs) |
| Every other species (§8) | **Generate** its own model, Mid LOD first (far-off herds forgive a lot), close-up versions later |
| **Lion** ($6.99) | **Try generating first.** Keep the paid pack as the fallback if the generated lion fails up close (lions are the main sightings and need 12 good clips: the pack already has them). Total spend could drop to **$0** |
| Elephant, croc, zebra, rhino | **Download** the free CC BY models above (they come rigged or sculpted by hand: better than a generated mesh) |
| Kifaru LX, camp tents, props | **Download / build** as in §3–4. Generators are weak at clean hard-surface models; at most, use them to block out props |
| Ground, rocks, trees, grass | Megascans / Poly Haven (§2). Don't generate |

Sources: [Hunyuan3D 2.0 licence](https://huggingface.co/tencent/Hunyuan3D-2/blob/main/LICENSE) ·
[Hunyuan3D 2.1 README (VRAM)](https://huggingface.co/spaces/victor/Hunyuan3D-2.1/blob/main/README.md) ·
[TRELLIS.2 model card](https://huggingface.co/microsoft/TRELLIS.2-4B/blob/main/README.md) ·
[CGWorld on TRELLIS.2's NVIDIA dependencies](https://cgworld.jp/flashnews/01-202601-TRELLIS2.html) ·
[Meshy pricing and licence](https://docs.meshy.ai/en/webapp/pricing) ·
[Meshy free-plan downloads](https://intercom.help/meshy/en/articles/15696428-what-is-included-on-the-free-plan) ·
[Meshy quadruped animations](https://www.meshy.ai/animation-library/quadruped) ·
[Tripo pricing and IP](https://www.tripo3d.ai/product-doc/getting-started/pricing-credits) ·
[Rodin pricing](https://hyper3d.ai/pricing) · [UniRig](https://github.com/VAST-AI-Research/UniRig)

## 8. One model per species: the full list

36 species in `DT_Fauna`, so **36 separate models, all from TRELLIS** (§0, Shiv 2026-12-22). Where each one stands:

| Status | Species | Count |
|---|---|---|
| **Generate** (TRELLIS; were going to be downloads until §0) | Elephant, Nile crocodile | 2 |
| **Generate** (TRELLIS first, Hunyuan3D 2.1 fallback; §14) | Lion, Leopard, Giraffe, Spotted hyena (a paid Fab lion or hyena only if Shiv decides so after seeing a failed one), Plains zebra, Black rhino, Wildebeest, Hippo, Cheetah, African wild dog, Buffalo, Topi, Eland, Hartebeest, Waterbuck, Impala, Thomson's gazelle, Grant's gazelle, Warthog, Kirk's dik-dik, Klipspringer, Black-backed jackal, Bat-eared fox, Serval, Caracal, Honey badger, Olive baboon, Vervet monkey | 28 |
| **Generate** (birds: need their own flight/perch rigs) | Martial eagle, Secretarybird, Kori bustard, Grey crowned crane, Southern ground hornbill, Lilac-breasted roller | 6 |

Shared skeletons (allowed; each species keeps its own model): **horse-type** zebra → wildebeest, topi, hartebeest,
eland; **antelope** impala → gazelles, waterbuck, dik-dik, klipspringer; **big cat** lion/leopard → cheetah, serval,
caracal; **dog-type** hyena → wild dog, jackal, bat-eared fox; **primate** baboon → vervet; **bird** one ground-bird
rig (secretarybird, bustard, crane, hornbill) and one flier (eagle, roller); one-offs: elephant, giraffe, hippo,
rhino, buffalo, croc, warthog, honey badger.

Lookalikes are still separate models: Thomson's vs Grant's gazelle, topi vs hartebeest, jackal vs bat-eared fox,
serval vs caracal vs cheetah vs leopard. Small animals ("even an ant") aren't in `DT_Fauna` yet: if Shiv wants them
(ants, termites and their mounds, dung beetles, butterflies, lizards, frogs...), each becomes a new row with its own
model. Tiny ones can be cheap (a few hundred triangles, drawn only close to the camera), but each is still its own.

## 9. Pre-made models checked page by page (2026-12-19)

Pages read today; nothing downloaded, bought or signed up for. "Account" = a free sign-up is needed to download
(Shiv's call).

| Model | Licence (confirmed?) | Quality | Verdict |
|---|---|---|---|
| **Elephant**, Animal Animator ([rig page](https://animalanimator.github.io/african-elephant-rig-blender/)) | **CC BY 4.0, commercial use stated** ("films, games, classes and client work"). Credit line given | 85.7k tris, 8K colour + 4K normal/roughness PBR, 107-joint rig, 5 clips (idle, walk, run, eating, threat/charge), .blend + .glb, real scale | **Use it.** Download from the GitHub release (no account mentioned); the main site's button needs a free membership. Heavy: Unreal LODs |
| **Nile croc**, Animal Animator | **Not confirmed**: no licence named, just "Creative attribution required" | Rigged, 6 clips; tris and textures not stated | **Hold** until the licence is written down. Account needed |
| Croc, Fion Noir (Sketchfab) | CC BY 4.0 | 5.6k tris, "quick and dirty" rig + animation for a game concept, based on another croc model | **Mid LOD only**, and only if the base model's licence checks out |
| Croc, Brijesh_khaped (Sketchfab) | CC BY 4.0 | 36.5k tris, rigged, no animations, no description | **Usable base**: animate swim and lunge. Account needed |
| **Zebra**, Alexa Kruckenberg (Sketchfab) | CC BY 4.0 | 127.8k tris, made for 3D printing, tagged **stylized**, not rigged | **Weak for a photoreal game.** Generate the zebra with Hunyuan3D instead, or use this as a reference sculpt |
| **Rhino** running loop (Sketchfab) | CC BY 4.0 | 32.4k tris, one run loop, made for an AR app, a grey (likely white) rhino | **Weak**: wrong species, one clip. Generate a black rhino |
| **Giraffe**, Animal Animator (Sketchfab download) | **Not confirmed**: the page says to check Sketchfab's licence; not named | 58.9k tris, 8K colour PBR, 91 joints, 5 clips (ruminating idle, walk, gallop, browsing, kick). Made with AI (concept, mesh, auto-rig, then cleaned up) | **Promising** once Sketchfab shows a CC BY licence. Reticulated: re-paint to Maasai. Account needed |
| **Spotted hyena**, Animal Animator | **Not confirmed**: no licence named | Rigged, 5 clips; tris and textures not stated | **Hold**; use the Fab hyena or generate |
| **Lion**, KasitStudio (Fab, $6.99) | Fab Standard licence summary allows commercial games, no credit needed; the listing itself shows "License terms: -": confirm at checkout | Male 45.6k tris (incl. mane cards) / female 12.5k, LOD0–3, 4K PBR, Unreal ORM maps, Rigify cat rig, 12 clips incl. eat, drink, lie, sleep. No reviews yet; only Unity named, FBX works in Unreal | **Best quality of the lot.** Fallback if Hunyuan's lion falls short |
| **Hyena**, KasitStudio (Fab, $5.99) | Same as the lion | 58.9k tris LOD0, LOD0–3, 4K PBR, 205 bones, 13 clips incl. sneak, eat, rest, sleep | **Good** fallback; over the free rule, so only if Hunyuan fails |
| **Leopard**, KasitStudio (Fab) | Listing not found (the seller page didn't list products) | — | Need the listing link; generate in the meantime |

**Net result (2026-12-19, before §0):** only the **elephant** is confirmed free *and* good today. Croc has a usable free base. Giraffe and the
Animal Animator croc/hyena wait on a written licence. Zebra and rhino should move to **Hunyuan3D**. Sketchfab and
Animal Animator downloads need free accounts.

## 10. Prep after generating: sculpting vs the Blender pipeline (checked 2026-12-19)

Shiv's idea: prepare the generated models by **sculpting** instead of the full Blender cleanup, for the same quality
with less prep. Honest check of what sculpting can and can't do:

| Job | Can sculpting do it? | Why it matters for MARA |
|---|---|---|
| Fix the shape (fused legs, lumpy muscles, wrong head, horns, ears) | **Yes, it's the best tool for this** | Generators get anatomy roughly right; a sculpt pass makes a wildebeest read as a wildebeest |
| Add fine detail (skin folds, scars, hide texture) | **Yes** | Baked into the normal map, it's what sells photoreal up close |
| Low-poly game mesh (retopology) | **No** (only an auto-remesher, which full ZBrush and Blender have; the free ZBrushCoreMini doesn't) | Animals are skinned meshes. Unreal's Nanite for skinned meshes isn't production-ready yet (5.8 is the reported target), so a 300k-triangle raw sculpt × herds of 40 won't hold 1440p with ray tracing |
| UVs and texture bake | **No** | Needed for 4K PBR maps; generator textures also have lighting painted in, which looks wrong under Lumen |
| Rig and skin weights | **No** | The spawner needs walking, grazing, lying animals |
| Animation | **No** | Idle, walk, run, eat, lie per species (shared skeletons help) |

**Verdict:** sculpting **improves** quality, but it **doesn't replace** the other steps, so it adds a step rather than
removing one. Same quality with less prep isn't possible by sculpting alone. The way to get **less prep** is to
**automate** the steps sculpting can't do.

**Best free route:**

1. **Generate** in TRELLIS (Shiv has it installed; shape only, §14), or Hunyuan3D 2.1 if TRELLIS won't run.
2. **Sculpt** fixes in **Blender's Sculpt Mode** (free, as capable as most paid sculpting apps for this). Not
   ZBrushCoreMini: free, but no remesher and it exports only a decimated OBJ, capped at 750k polygons. Not full ZBrush
   or Nomad Sculpt: paid.
3. **One-click Blender script: built** (`mara/tools/blender/prep_animal.py`, README there):
   - game mesh (QuadriFlow quads only if the shape survives, else decimate + quads), UVs, bake colour/normal/AO;
   - a free de-lighter for the light generators paint into textures;
   - Unreal maps (DirectX normal, ORM), FBX, and a pass/fail report.
   Tested in real Blender 5.3.1 in the sandbox (test_all.sh step 6). Hero species still get a hand retopo pass on legs
   and shoulders.
4. **One-click rig script: built** (`mara/tools/blender/rig_animal.py`, families in `rig_families.json`):
   - the family's Rigify metarig, fitted to the mesh (legs onto the feet and centred in the legs, every joint inside
     the skin);
   - a game skeleton with face/mane detail bones stripped, the same bone names for every species in the family;
   - automatic weights (max 4 per vertex), a bent-leg test pose, `SK_<Name>.fbx` for Unreal and a pass/fail report.
   Tested on the stand-in zebra in real Blender 5.3.1 (test_all.sh step 6). Each real species still gets a by-eye
   joint check and weight touch-ups. Then the family's clips are adjusted per species (§13).
5. **Check in Unreal** at the same spot, time of day and seed as the placeholder demo (`game-visuals` rule).

Sources: [Nanite docs](https://dev.epicgames.com/documentation/unreal-engine/nanite-virtualized-geometry-in-unreal-engine) ·
[skinned Nanite status thread](https://forums.unrealengine.com/t/status-of-skinned-meshes-and-metahuman-and-nanite-support/2835575) ·
[UE 5.7 release](https://www.unrealengine.com/news/unreal-engine-5-7-is-now-available) ·
[ZBrushCoreMini comparison](https://maxon.net/en/zbrushcoremini-compare)

## 11. "Sculpta" instead of Blender? And can Claude animate? (checked 2026-12-19)

Shiv's idea: an open-source modeling and animating tool on GitHub called "Sculpta", used instead of Blender. No
project with exactly that name turned up. The close matches were read on GitHub (nothing installed):

| Tool | What it really is | Sculpt | Retopo | UV / bake | Rig + animate | Unreal export | Licence, maturity |
|---|---|---|---|---|---|---|---|
| **Sculta** ([wrong-nebula/sculta](https://github.com/wrong-nebula/sculta)) | Headless, code-driven geometry engine for AI agents (CAD-style: boxes, booleans, bevels), no viewport | No | No (only a plan) | UV unwrap only; no bake | No (handed to BoneDry) | GLB (no FBX) | GPL-3.0; about 1 month old, v0.4.7. **Red flag:** 32.6k stars on 662 commits from one account in a month |
| **BoneDry** ([wrong-nebula/bonedry](https://github.com/wrong-nebula/bonedry)), Sculta's animation half | Headless procedural rigging + animation engine: `quadruped_rig`, trot/gallop gaits, skinning, ragdoll, retarget | – | – | – | **Yes, procedural** (no hand-keyed clips) | GLB with skeleton + clips; a UE5 add-on is claimed, not verified | MIT/Apache-2.0; v0.2.0 (10 Dec 2026), 19 commits, one maintainer |
| **SculptForge** ([islandmed/SculptForge](https://github.com/islandmed/SculptForge)) | Desktop sculpting app (ZBrush-style) | **Yes** | **Yes** (quad remesh) | Bake normal/AO/displacement | No skeleton rigging (face blend shapes only) | FBX, glTF, "Send to Unreal" | GPL-3.0; v0.16.16, daily releases, one developer; builds not code-signed |

**Verdict:** none of them replaces Blender for this pipeline yet. Sculta can't sculpt, retopo or bake animals.
BoneDry is the interesting part for animation but is about two weeks old. SculptForge could cover steps 2–3 of §10
(sculpt, remesh, bake) but not the rig. Plan:

- **Blender stays the base** (free, mature, Rigify, one-click script, §10).
- **Trial on Shiv's PC, one animal (zebra):** SculptForge for sculpt + retopo + bake, against the Blender route. Use
  the same mesh and check both in Unreal at the same spot, time and seed. Keep the winner. Install only from the
  GitHub release, check the SHA-256, and don't use pipe-to-shell installers.
- **BoneDry as an experiment** for procedural gaits on the zebra family skeleton. Its GLB must import into Unreal
  cleanly before it gets any further.
- **Skip Sculta** for animals. The star count needs explaining before trusting it with anything.
- **If Shiv has the exact "Sculpta" link**, it gets the same check.

### Can Claude animate animals well? Honest answer

| Good at (code and maths) | Weaker at (needs an artist's eye or motion data) |
|---|---|
| Scripted rigging: Rigify / Blender Python, shared skeletons per family (§8) | Subtle acting: a lion's stalk and pounce, a giraffe splaying to drink, an elephant's trunk, an ear flick that feels alive |
| Procedural locomotion: leg phase offsets per gait, stride and cadence from body size, **IK foot planting** on the real terrain, spine bend on turns | Weight and timing that convinces a real guide (the hardest audience) |
| Unreal **Control Rig**, Animation Blueprints, blend spaces, state machines (graze → walk → trot → flee) | Judging motion live: I can't watch the game play. I can render frames or a video in the sandbox and look at them, and Shiv checks in Play-In-Editor |
| **Retargeting** one family's clips to each species (IK Retargeter), per-species tuning | Hand-keying a clip from scratch to a high standard |
| Layers that sell life: breathing, head look-at, tail and ear noise, herd spacing | |

**So:** base clips come from free clip sets on shared skeletons (Meshy's free quadruped set needs an account, so
it needs Shiv's OK first). Claude builds the procedural layer on top (IK feet, look-at, breathing, gait
blending, herd behaviour) and the retargeting to all 34 species. The few hero moments (lion hunt, croc strike,
river-crossing leap) get reference-based keyframe polish or motion data later. That gives believable herds
everywhere and the best quality where the camera lingers.

## 12. The best tool for each step, paid or free (checked 2026-12-19)

Shiv's question: what's the absolute best, open source or not? Several apps are fine if the result is AAA. Claude
manages the whole pipeline (SKILL.md standing rule). Tools were judged with the game-dev skills from his package
(`create-game-assets` and its 3D pipeline reference, `game-visuals`, `performance-optimization`). Their gates:
- clean topology with deformation loops at the joints;
- UVs with even texel density;
- **no lighting baked into the colour map**;
- 30–80k triangles per hero animal on PC, with LODs;
- a rig and clips checked **in the real engine**, never trusted from a render.

Prices are list prices found online (USD). They vary and need checking at checkout. **Nothing has been bought.**

| Step | Best (AAA studios) | Price | Best free | Gap if free |
|---|---|---|---|---|
| 1. Base mesh | Rodin Gen-2.5 or Meshy for hero detail. Hunyuan3D 2.1 local is close enough, because everything gets re-sculpted | Paid plans; Rodin's terms unclear (§7) | **Hunyuan3D 2.1** local, no account | Small. It's only a blockout. Its licence excludes EU/UK/South Korea: see §7 |
| 2. Sculpt + anatomy | **ZBrush** | ~$40/month or ~$400–480/year; no perpetual licence | Blender Sculpt Mode (SculptForge on trial, §11) | Medium: ZBrush is faster at fine skin and hide detail |
| 3. Retopology | **ZRemesher** (in ZBrush) or **Quad Remesher**, then hand fixes on legs and shoulders | Quad Remesher ~$110–140 perpetual | Blender QuadriFlow / Instant Meshes + hand fixes | Medium: more hand cleanup |
| 4. UVs | RizomUV | price not confirmed | Blender UV tools | Small |
| 5. Bake + texture | **Substance 3D Painter** (with **Marmoset Toolbag 5** for the cleanest bakes) | Painter $199.99 one-time on Steam (or $24.99/month); Toolbag $399 perpetual or $18.99/month | Blender bake + texture paint | **Large:** Painter's layered, smart materials are what make hide, mud and wet fur read as real |
| 6. Fur and manes | Ornatrix or Houdini grooms → Unreal **Groom** (strands near camera, cards at distance) | paid | **Blender hair curves → Alembic → Unreal Groom** | Small to medium |
| 7. Quadruped rig | **Maya + AdvancedSkeleton** (quadruped preset, direct Unreal export) | Maya Indie ~$330/year (Autodesk has a UAE Indie page; confirm eligibility) | **Blender + Auto-Rig Pro** ($50 full, quadruped, Unreal export), or Rigify (free) | Small with Auto-Rig Pro |
| 8a. Keyframe animation | **Maya** (MotionMaker AI makes quadruped base motion: dog/wolf, horse) + wildlife reference footage | in Maya | Blender + reference footage | Medium: Maya's animation tools are the industry standard |
| 8b. Motion data | No good licensable motion data for African species exists. Meshy's 127 free clips need an account; Truebones' terms are unchecked; Kirin/AiM3D (29,979 motions, 23 species) isn't released and has no licence yet | – | Meshy set (with Shiv's OK) | – |
| 8c. In-game motion | **Unreal** (free in engine): Control Rig full-body IK, foot placement on slopes, Motion Warping, Motion Matching (works on quadrupeds once the mesh's forward axis is fixed), plus Claude's procedural layer (§11) | free | same | none |
| 9. Final check | Unreal at the same spot, time and seed as the demo (`game-visuals` rule) | – | – | – |

### Recommended pipeline (best result, several apps)

**Hunyuan3D 2.1** blockout → **ZBrush** sculpt + ZRemesher → hand fixes and UVs in **Blender** → **Marmoset** bake →
**Substance Painter** textures → **Blender** grooms → Unreal Groom → **Maya + AdvancedSkeleton** rig →
**Maya** hero clips from reference footage → **Unreal** Control Rig, IK and Motion Matching, with Claude's
procedural layer on top.

- **Cost:** about $1,100–1,600 in year one (ZBrush + Maya Indie per year, plus one-off Painter, Quad Remesher,
  Marmoset).
- **Best value (most of the quality for about $250):** Blender for everything, plus **Substance Painter** ($200) and
  **Auto-Rig Pro** ($50). Painter is the single biggest jump in realism per dollar.

**Honest limits.** Paid apps don't make AAA on their own; skilled hands do.
- **Claude can automate:** retopo, UV, bake, export and rig set-up (Blender and Maya Python), import and checks in
  Unreal, retargeting to all 34 species, and the procedural motion.
- **Needs a human artist:** the sculpt brushwork and the hero keyframe acting (Shiv, or a hired artist later).

**Decided (Shiv, 2026-12-19): the free route, all in Blender** (already installed). The paid column above is for
reference only. The one-click prep script is built and tested: `mara/tools/blender/` (§10 step 3).

Sources: [AI generator comparisons](https://agentpedia.codes/blog/best-ai-3d-model-generators-meshy-tripo-hunyuan3d-2026) ·
[software prices](https://www.kiosk-library.com/3d-software-prices/) ·
[Substance Painter options](https://artblast.co/substance-painter-free/) ·
[Quad Remesher licences](https://exoside.com/quadremesher/quadremesher-buy/) ·
[Auto-Rig Pro](https://superhivemarket.com/products/auto-rig-pro/faq) ·
[AdvancedSkeleton](https://www.animationstudios.com.au/index.html) ·
[Maya Indie (UAE)](https://www.autodesk.com/ae/campaigns/me-indie/maya-indie) ·
[MotionMaker quadruped test](https://www.sehatdiri.com/2026/08/motionmaker-ai-biped-quadruped-maya.html) ·
[quadruped motion matching thread](https://forums.unrealengine.com/t/quadruped-support-for-motion-matching/1334623) ·
[Kirin / AiM3D](https://kirin-ani.github.io/) ·
[Meshy animation library](https://www.meshy.ai/animation-library)

## 13. Animation: is there a free generator? (checked 2026-12-19)

**The split (Shiv agreed):** Claude doesn't hand-keyframe animal acting.
- **Claude owns the systems:** shared skeletons, IK feet on the real terrain, walk/trot/run blending, turning,
  breathing, ears and tails, and retargeting clips across all species.
- **Base clips come from a free generator** where one is good enough.

Judged with the game-dev skills: the motion has to play on our rig **in the engine** (not just look good in a
demo), loop cleanly, and keep volume and proportions. The licence has to cover a sold game.

| Tool | What it does | Animals / birds | Licence for a sold game | Runs on | Fit |
|---|---|---|---|---|---|
| **MoCapAnything V2** (CVPR 2026, [project](https://animotionlab.github.io/MoCapAnything/)) | **Video + our rigged model → skeleton animation (BVH)**, for any skeleton | Yes: quadrupeds, birds (eagle, parrot, ostrich), even snakes | **MIT** code and weights. Exceptions: its background-remover (BRIA RMBG-1.4, own terms) and Truebones training data (not shipped) | Local GPU (VRAM not stated; free online demo exists); Blender for custom rigs | **Best fit: the "wildlife video → motion" Shiv wanted** |
| **Animal Animator** (Blender extension, v0.1, GPL-3) | Procedural cycles on Rigify rigs: basic quadruped, bird, cat, horse, wolf | Yes, generic | GPL (the tool); the animation you make is yours | Blender, free | Good for quick base cycles. Page refused automated reading: check on the PC |
| **Meshy** animation library | 127 preset quadruped clips (dog, horse, deer, leopard...) | Some | CC BY, but needs an account | Web | Only with Shiv's OK (sign-up) |
| **Cascadeur** | Physics-assisted keyframing, quadruped auto-posing (alpha) | Yes | **Free tier is non-commercial**; Indie is paid | Desktop | Out (free route) |
| **BoneDry** (§11) | Procedural quadruped rig and gaits | Generic | MIT/Apache | Headless | Experiment only (two weeks old) |
| Text-to-motion research (QuadFM, Quad-Imaginarium, Kirin/AiM3D) | Type "zebra trotting" → motion | Yes | Not released, or no licence yet | – | Watch; can't use yet |

**Plan for all 36 species (free route):**
1. **Per skeleton family** (§8), make the core clips once: idle, walk, trot, run, graze/eat, lie down, drink, and
   alarm/flee. Birds: walk, peck, take-off, flap, glide, land.
   - **MoCapAnything** from wildlife footage on the family rig.
   - **Animal Animator** or Claude's procedural cycles where footage is missing.
2. **Claude retargets** each family's clips to every species in it, tuned to body size: stride, cadence, head carriage.
3. **Claude's systems on top in Unreal** (Control Rig IK feet, gait blending, look-at, breathing, ears, tail). Most of
   what a herd looks like comes from this layer.
4. **Hero moments** (lion hunt, croc strike, crossing leap) get footage-based clips first. Hand polish only where an
   artist is available.

**Footage rights:** use only video Shiv shoots himself, CC0/CC-BY clips (e.g. Wikimedia Commons, credited) or
licensed footage. No YouTube rips.

## 14. Generator: TRELLIS first, Hunyuan3D 2.1 as fallback (updated 2026-12-19)

**Shiv's call (2026-12-19):** he already has **TRELLIS** (Microsoft's) installed and wants to use it, even if it's
slower. TRELLIS makes **all 36 species** (§0, confirmed 2026-12-22). **Hunyuan3D 2.1** (Tencent's) is the fallback if
TRELLIS won't run on his PC.

| | **TRELLIS** (v1 or TRELLIS.2) | **Hunyuan3D 2.1** (fallback) |
|---|---|---|
| Licence of the tool | **MIT**, code and weights (both versions) | Tencent community licence: fine in the UAE, not covered in EU/UK/South Korea, separate licence above 1M monthly users |
| **Catch for a sold game** | Its texture-baking export uses **nvdiffrast**, whose licence (§3.3, read 2026-12-19) says use is "non-commercially… for research or evaluation purposes only and not for any direct or indirect monetary gain" | Check whether its paint stage uses nvdiffrast too before relying on it |
| VRAM | v1: "at least 16 GB" (tested on A100/A6000). TRELLIS.2: Microsoft says 24 GB; community low-VRAM / GGUF builds run lower resolutions (512³–1024³) on 16 GB | Shape ~10 GB (fits); texture ~21 GB |
| Windows | Not official (Linux; WSL works). Runs in ComfyUI: **TRELLIS.2 is now native in ComfyUI**, and visualbruno's ComfyUI-Trellis2 ships Windows wheels | ComfyUI node ComfyUI-Hunyuan3d-2-1 (visualbruno) |
| Quality | Strong detail; TRELLIS.2 gives full PBR | Good shapes; detail needs the Blender sculpt pass |

**How we use TRELLIS safely:**
1. **Take only the shape** (mesh, plus vertex colour if the export gives it without the baking step).
2. **Don't use its textured-GLB export,** which bakes with nvdiffrast. Our Blender prep script bakes the maps
   instead (Cycles, free for commercial use), then de-lights them.
3. **Colour:** project reference photos in Blender, or use TRELLIS's own colours only where no nvdiffrast step made
   them.
4. Claude checks on his install which steps call nvdiffrast before the first real animal. This is a reading of the
   licences, not legal advice; get one written check before release.

**Day one (doc 10):** Shiv has already used TRELLIS on this PC, so it runs on his 16 GB card.
- Check which version it is (v1 or TRELLIS.2, ComfyUI or standalone).
- Run one animal through prep and rig.
- Hunyuan3D 2.1 only if that test fails.

Sources: [TRELLIS repo](https://github.com/microsoft/TRELLIS) · [TRELLIS.2-4B card](https://huggingface.co/microsoft/trellis.2-4b) ·
[nvdiffrast licence](https://github.com/NVlabs/nvdiffrast/blob/main/LICENSE.txt) ·
[ComfyUI TRELLIS.2 tutorial](https://docs.comfy.org/tutorials/3d/trellis2) ·
[ComfyUI-Trellis2 (visualbruno)](https://github.com/visualbruno/ComfyUI-Trellis2)

**Reference pictures and footage (free stock first, Open Generative AI only as the fallback; views, pose, what each species must show, licences):** doc 18.

## 15. Which animation generator are we using? (plain answer)

**MoCapAnything V2.** It's a free AI animator (MIT): it turns a video of a real animal into motion on our rig. If it
won't run on his PC, the fallback is **Animal Animator**, a free Blender add-on that makes walk/run cycles on Rigify
rigs. Nothing paid, nothing hand-keyed by Claude.

**Which clips, per species and family, and what footage to feed it:** doc 15 (animal behaviour sheets).

| Step | Who/what | Status |
|---|---|---|
| Skeleton per family | `rig_animal.py` (Rigify) | **Built and tested** |
| Base clips (idle, walk, trot, run, graze, lie, drink, flee; birds: walk, peck, take-off, flap, glide, land) | **MoCapAnything V2** from footage we may use; fallback **Animal Animator** | To install on Shiv's PC. Repo verified (see below); swap RMBG-1.4 for BiRefNet first |
| Fit clips to each species, loops, root motion | Claude (Blender scripts) | Next |
| Life on top: turning, slopes, head-look, herds, reactions | Claude (Unreal systems: Control Rig, IK, Mass) | Later |
| Hero moments (a pounce, a river crossing) | MoCapAnything on a specific clip, then cleanup | Later |

**MoCapAnything V2 check (2026-12-19):**
- **Repo:** github.com/animotionlab26/MocapAnything is the real one. The official project page links it, the MIT
  licence is in the first author's name (Kehong Gong), and the weights (huggingface.co/kehong/MoCapAnythingV2-weights)
  are MIT. It's a clean reimplementation, not the paper's research code (its README says so).
- **Catch:** its video→animation path uses BRIA's **RMBG-1.4** to cut the animal out of each frame. RMBG-1.4's card
  says "source-available model for non-commercial use", so swap it for **BiRefNet** (MIT) before making game clips.
  Its other runtime downloads, DINOv2 and SAM 2.1, are Apache-2.0 (Meta). Truebones Zoo data is only for training.
- **Safety:** it loads weights with `torch.load`. On PyTorch 2.6+ that loads weights only by default, so install a
  new PyTorch and don't switch that off.

## 16. Can Claude run the pipeline on his PC? MCP vs command line (checked 2026-12-19)

**Best way: Claude Code running on his PC** (Remote Control, or a terminal there). It drives every tool from the
command line, which is faster and more reliable than clicking the screen. Official MCP servers are for looking at
scenes and making live edits. **Computer use (screen clicking) is the last resort.**

| Tool | Official MCP? | Command line (what Claude uses) |
|---|---|---|
| **Blender** | **Yes**: Blender Lab's MCP server (Claude's Blender connector, "Anthropic verified"; Blender 5.1+ with its add-on). The older community "blender-mcp" is a separate project | `blender -b -P mara/tools/blender/prep_animal.py …` and `rig_animal.py`: already built and tested |
| **ComfyUI** (runs TRELLIS / Hunyuan) | **Yes**: Comfy-Org's **comfy-mcp** (local, wraps comfy-cli; parts of its docs still call it early/testing) | ComfyUI's HTTP API or `comfy` CLI: queue a saved workflow per species |
| **TRELLIS** | No | Through ComfyUI (above) or its own Python example script |
| **MoCapAnything V2** | No | Its Python scripts: video + rig in, BVH out |
| **Unreal** | **Yes**: Epic's own **Unreal MCP** plugin (experimental, documented for UE 5.8; doc 01) | `UnrealEditor-Cmd` with Python scripts for imports, the build tools for compiling |

**Recommended set-up:**
- Claude Code on his PC, with the command lines above.
- Blender Lab's and Epic's MCP servers for live checks: look at a rig, move a joint, check a scene in the editor.
- comfy-mcp is optional; the ComfyUI API is enough.
- Only official servers, no random community MCPs.

**What Claude still never does on his PC:**
- accept a licence (NVIDIA, Tencent);
- sign up for anything or buy anything;
- push anywhere but the branch.

Sources: [Claude Blender connector](https://claude.com/connectors/blender) · [comfy-mcp](https://github.com/Comfy-Org/comfy-mcp) ·
[Comfy local agent docs](https://docs.comfy.org/agent-tools/local) ·
[Unreal MCP in Unreal Editor](https://dev.epicgames.com/documentation/unreal-engine/unreal-mcp-in-unreal-editor)

## 6. Before using any model (the checklist)

1. **Licence allows a commercial game:** CC0, CC BY, or a Fab/Megascans licence that says so. No NC, ND or editorial.
2. **Credit it:** add title, author, link and licence to the credits list the day you import it.
3. **No sign-ups or payments** without Shiv saying so (that includes Meshy/Tripo/Rodin accounts, §7). At most $10 per model, only where the free option failed.
4. **Species right for the Mara:** white-bearded wildebeest, plains zebra, Maasai giraffe, black rhino, Nile croc.
5. **Make it game-ready:** LODs (Unreal can generate them), a rig, the clips the spawner needs (idle, walk, lie, eat;
   swim for water animals).
6. **Import one, check it in the editor**, then do the rest of that species.
7. **Generated models (§7):** the tool's licence covers where MARA is used and sold; log tool + version + reference
   images in the credits list; disclose AI content on Steam.
