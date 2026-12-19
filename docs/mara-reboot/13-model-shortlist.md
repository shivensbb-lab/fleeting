# 13: Model shortlist (animals, vehicle, camp, people)

A shopping shortlist for Shiv, read from the listing pages on **2026-12-19**. **Nothing has been bought, downloaded,
signed up for or licensed.** Prices are the USD price on each page that day and will change. Every Fab page
showed "Select a license" with no terms visible, so **read the licence at checkout yourself**. Choose the tier that
fits you, confirm it covers a commercial PC game, and keep a copy.

Doc 09 is the wider asset list. This doc is the "which listing" answer. Once a model is bought, it goes into
`mara/data/DT_SpeciesVisuals.csv` (`FullActorClass` = the Blueprint, `MidMesh` = a vertex-animated static mesh) and
the spawner (doc 12 §6.4) picks it up.

## The quick answer: a starter basket (~$90)

| Need | Pick | Price | Why |
|---|---|---|---|
| Lion pride | KasitStudio *Lion Pack* (male + female) | $6.99 | Idle, walk, run, eat, drink, lie down, lying idle, sleep, stand up: exactly the resting/kill states the territories use |
| Crocodiles | KasitStudio *Crocodile Family* (4.5 m, 3 m, baby) | $10.99 | Has **swim** clips (idle, slow, fast, under-water idle) and a swim attack: the crossing needs them |
| Elephants | KasitStudio *African Elephant Family* (bull, cow, calf) | $9.99 | Correct species (*Loxodonta africana*), walk/run/drink |
| Hyena | KasitStudio *Spotted Hyena* | $5.99 | Eating, resting, sleeping, sneak: fits the clans on kills |
| Wildebeest, zebra + the rest of the plains | Romandy Development *Low Poly + Realistic Savanna Animals* (10 species) | $28.99 | Cheap herd animals with 4 LODs (down to ~800 tris), ideal for the Mid tier and big herds |
| Vehicle base for the Kifaru LX | Jermesa Studio *Adventure 4x4 Heavy Duty Off-Road SUV* | $27.99 | Unbranded, interior modelled, set up for **Chaos Vehicle** |
| **Total** | | **≈ $91** | Plus the leopard pack (price not shown on the page we could read) |

The KasitStudio models share a house style: Blender Rigify rigs, FBX game skeletons, LOD0–3 and Unreal ORM textures.
So four of the six purchases will look alike and import the same way.

## 1. Animals (first)

### Big cats

| Listing | Seller | Price | What's in it | Check before buying |
|---|---|---|---|---|
| [Lion Pack (male + female)](https://www.fab.com/listings/594f755c-9b23-46e3-bd7d-44c5249f44ea) | KasitStudio | $6.99 | 12 clips (24 fps, in place): idle, walk, run, jump, attack, eat, drink, sit down, lying idle, sleep, stand up. LOD0–3 (male 45.6k → 5.7k tris incl. mane cards; female 12.5k → 1.6k). Mane = hair cards. 4K textures | **No cubs**: the prides need them (scale the female for now, buy cubs later). Fab lists only Blender + FBX formats. No collision |
| [Animalia – Lion (male)](https://www.fab.com/listings/2345e80e-932e-4075-b1e2-01dd2828231a) / [(young)](https://www.fab.com/listings/3364d06b-665f-4e5c-b14d-87bde6255b55) | GiM | $89.99 each | 60 fps clips with and without root motion, sleeping and lying-breathing, ragdoll, LODs; card fur (gFur optional) | Upgrade path for close-ups. Clip list is only on gim.studio. Changelog says "UE 4.24 and up"; check it opens in your UE5 version |
| [Male Lion Animation – UE Character Asset](https://www.fab.com/listings/e51bda0b-9d86-4003-b33d-9f6e3418cad4) | VFX Grace | $499.99 | Groom (hair strands) mane, UE 5.4/5.5, 75k polys, control rig | **Only 4 clips** (lie, look around, run, walk). A cinematic hero asset, not a gameplay one. **Skip for now** |
| [Lion Male (Groom)](https://forums.unrealengine.com/t/nyi-nyi-tun-lion-male-groom/2727397) / [Big Cats Collection](https://forums.unrealengine.com/t/nyi-nyi-tun-big-cats-collection/2733587) | Nyi Nyi Tun | not shown | 46 clips, groom mane (Alembic), verified UE 5.7; collection has leopard and cheetah too | **No LODs**, custom skeleton; groom on every lion is heavy for 9-lion prides. Price on the Fab page |
| [Leopard Pack](https://forums.unrealengine.com/t/kasitstudio-leopard-pack-realistic-rigged-animated-leopards/2851148) | KasitStudio | not shown (on Fab) | Spotted / black / snow variants (use **spotted** only). Same 12 clips as the lion, incl. lying idle and sleep. LOD0 11.9k → 1.5k | **No climbing or branch poses**: the lugga leopard in a tree needs hand animation (doc 09) |
| Cheetah | none found yet | | The Romandy savanna pack has one (low detail); Nyi Nyi Tun collection has one | Search again before buying; cheetah is a hero sighting |

### Herds and big animals

| Listing | Seller | Price | What's in it | Check before buying |
|---|---|---|---|---|
| [Low Poly + Realistic Savanna Animals – Animated](https://www.fab.com/listings/d34eb080-35e1-4a45-8c76-5fbc1c4ff6a9) | Romandy Development | $28.99 | 10 species: lion, elephant, giraffe, zebra, white rhino, hippo, **blue wildebeest**, cheetah, spotted hyena, Nile crocodile. Walk, run, idle, eat, attack, death (in place). 4 LODs; realistic set 3.7k–6.8k tris | **Unreal project needs UE 5.8 or newer**: match your engine version first. No swim, no lying. *Blue* wildebeest: the Mara's are **white-bearded** (re-texture the beard). White rhino, but the Mara has **black** rhino |
| [African Animals (22 species)](https://www.fab.com/listings/a8e0d184-2d52-44d7-9e35-a1ae4fa45b1d) | JUNNICHI SUKO | $119.99 | Wildebeest, zebra, hippo, elephant, giraffe, impala, black rhino, lion, crocodile, plus birds (vulture, secretarybird, ostrich). **1,318 animations**, swimming clips exist; groom tails and lion mane; UE 5.6+ update | The higher-quality herd option, and the only one with **black rhino** and Mara birds. No LOD or tri counts on the page. Not on the Epic skeleton. Groom is Windows-only (fine for you) |
| [African Animal Pack (13)](https://fab.com/listings/a689c59f-23fe-41b3-8f80-fe5bd152df30) | RifatBilalov | $199.99 | Elephant, rhino, hippo, zebra, hyena, wildebeest, lion, lioness, leopard, cheetah, impala (+ tiger, jaguar: not African, unused). 4 LODs | No animation list in text (videos only), no skeleton or engine info. **Ask the seller** before paying this much |
| [African Elephant Family](https://www.fab.com/listings/1dc0a36e-3dd5-41c1-ad16-7952623661e2) | KasitStudio | $9.99 | Bull, cow, calf. 13 clips: idle, walks in 8 directions, run, attack, drink, death. LOD0 14.3k → 1.8k | No eating (browsing) clip. No collision |
| [Habitat XR – African Elephant (bull), 8K](https://forums.unrealengine.com/t/habitat-xr-animated-3d-model-african-elephant-bull-8k-textures/2679428) | Habitat XR | on Fab | Groom (curves), 8K textures, 4 LODs, full Blender rig. Page says "Standard License – commercial use permitted" | Only walk + idle; Blender-only (Unreal rig sold separately). Photo-mode hero, later |

### Water and scavengers

| Listing | Seller | Price | What's in it | Check before buying |
|---|---|---|---|---|
| [Crocodile Family](https://www.fab.com/listings/2880175c-9903-4601-a3be-de65843539e0) | KasitStudio | $10.99 | Male 4.5 m, female 3 m, baby. 12 clips incl. **swim idle, swim under, swim slow/fast, swim attack**, walk, bite. LOD0 21k → 2.6k | Species not named as Nile: check the scutes and colour against photos. No **death roll**: hand-animate for the crossing |
| [Realistic Crocodile – Rigged](https://www.fab.com/listings/60af60fe-53d8-4bcf-b302-939e100b5768) | GAMICO | $9.99 | Mesh + rig | Says "70+ animations", then says animations come "once I see some good response". **Skip** |
| [Spotted Hyena](https://www.fab.com/listings/3610a3f4-8f62-4a7b-a7ce-3ac3ef943b71) | KasitStudio | $5.99 | 13 clips: idle, walk, fast walk, run, sneak, eat, drink, resting, sleep, howl, bark. LOD0 59k → 6.4k (card fur) | LOD0 is heavy for a 30-strong clan: use LOD1+ at distance |
| [Animalia – Hippopotamus (young)](https://www.fab.com/listings/25d798d5-c2c8-4eaa-a03e-0f487e80f094) | GiM | $89.99 | Root and in-place clips, sleeping, LODs | **Young only**; the pods need adults. Clip list off-page (check for swim) |
| [Hippopotamus Rigged and Animated](https://www.fab.com/listings/13e869d3-203c-49f2-84f4-8904a3c7e3e8) | Fredesains | $4.99 | Walk, pace, eat, rest | Blender particle fur, ~60k tris, no LODs, Blender-only: **not game-ready**, skip |
| Hippo, adult with swim | none found on Fab | | Outside Fab there's a game-ready hippo with swim (~$60, built in UE 4.26) | Hippos spend the day in the water: swim/submerged clips are a must. Keep looking, or use the 22-species pack's hippo |

**Gaps (no good listing found):** wildebeest **swim/wade** for the crossing, croc **death roll**, lion **cubs**,
**topi**, **Thomson's gazelle**, **Maasai giraffe** pattern (packs have generic giraffes), vultures in numbers. Plan:
hand-animate the swim and death roll in Blender on the bought rigs, re-texture giraffe and wildebeest, and search again
for topi and gazelle.

## 2. The Kifaru LX (our invented open-sided safari 4×4)

| Listing | Seller | Price | Verdict |
|---|---|---|---|
| [Adventure 4x4 – Heavy Duty Off-Road SUV (Game Ready)](https://www.fab.com/listings/8d217d12-3e49-4199-9f76-0cce51fbab59) | Jermesa Studio | $27.99 | **Recommended base.** Unbranded, 44k tris, interior modelled, Unreal project with Chaos Vehicle set up (the page's rig wording is mixed: test-drive it first). Convert in Blender: cut the roof, add tiered seats, canvas roof, pop-up hatch, bean-bag rests, radio, cool box |
| [4x4 Overland SUV Off-Road Adventure Vehicle](https://www.fab.com/listings/0fa99b41-bcc8-4d1a-9aad-4dd302fd429b) | Jermesa Studio | **Free** | Same maker, not rigged, no Unreal format, no licence terms shown. Good for blocking out the Kifaru shape before buying anything |
| [Classic Safari Tour Vehicle 4x4 PBR Worn](https://www.renderhub.com/q-lee/classic-safari-tour-vehicle-4x4-pbr-worn) | Q-lee (RenderHub) | $135 | **Don't buy:** "Editorial Use Only", IP-restricted (it depicts a real vehicle). Not allowed in a game |
| Open-sided safari 4×4 models on TurboSquid/CGTrader | various | — | Pages couldn't be read; the ones named after a real maker (e.g. a well-known Japanese 4×4) are **out** under the no-real-brands rule |

Whatever the base is, the Kifaru LX must not copy a real maker's grille, badges or exact body shape (doc 09).

## 3. The camp (Ridge Camp, on the river)

No game-ready **safari tent** worth buying was found. The listings were either dome/expedition tents or a $2 low-poly
diorama we couldn't open. Recommendation: **build the tents in Blender.** A safari tent is a simple shape: a canvas box
on a raised wooden deck, a fly sheet and a veranda. Use bought props for the clutter:

| Listing | Seller | Price | Use |
|---|---|---|---|
| [Rolled Canvas Tent – Realistic PBR with LODs](https://forums.unrealengine.com/t/artrazzer-rolled-canvas-tent-realistic-pbr-model-with-lods/2877264) | ArTRazZeR | bundle of 8 camping props "from $9.99" | Rolled canvas, camp clutter; Unreal FBX with collision, LOD0–3. Licence not shown in the post: check on Fab |
| Poly Haven (CC0) | — | Free | Wood planks, canvas-like fabric, rope, metal: the tent and deck materials (licence verified in doc 03) |

No real camp's architecture or name is copied ("Ridge Camp" is our own name).

## 4. People

| Source | Price | Use | Check |
|---|---|---|---|
| **MetaHuman** (Epic) | Free | Shiv's guide, the tracker, guests, rangers, other guides | The licence page needs an Epic sign-in, so we couldn't read it here. Read the current MetaHuman licence yourself in the launcher / metahuman.com before shipping. Kenyan and Maasai faces made with care, no caricature (GDD 06 R7) |
| Clothing (shúkà, beadwork, guide and ranger uniforms) | Build | Marvelous Designer or Blender cloth | Maasai clothing and beadwork reviewed by a cultural consultant; no real authority's insignia |

## 5. Before paying for anything (the checklist)

1. **Licence:** open the licence on the listing, pick the right tier, confirm commercial games are covered. Not
   "editorial", not "personal/non-commercial".
2. **Species right for the Mara:** white-bearded wildebeest, plains (not Grévy's) zebra, black rhino, Nile croc.
3. **Animations we need** (doc 09 table): walk, run, idle, lie/rest, eat, drink, and swim for water animals.
4. **Engine version** matches yours (the Romandy pack needs UE 5.8+; the groom assets need the Groom plugin).
5. **LODs and tri counts:** LOD0 for Full (< 300 m); a low LOD baked to a vertex-animated mesh for Mid (< 2 km).
6. **Skeleton:** Rigify/FBX skeletons from one seller (KasitStudio) share retargeting work.
7. Buy the **smallest set first** (the ~$91 basket), import it, check it in the editor, then decide on upgrades.
